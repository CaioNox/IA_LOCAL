"""
Router: IA — Classificação, Resumo e Geração de Rascunho de Resposta
Providers suportados: Gemini (principal), OpenAI (backup), Claude (legado)
"""
from fastapi import APIRouter, HTTPException, UploadFile, File
from models.schemas import (
    RespostaRascunhoRequest,
    ClassificacaoIARequest,
    ClassificacaoIAResponse,
    TipoManifestacao,
    PrioridadeEnum,
)
from services.ia_service import chamar_ia, _extrair_json
from config import config
import openpyxl
import io

router = APIRouter()

# ── Templates em memória ──────────────────────────────────────────────────────
_templates: dict[str, str] = {}


# ── Classificação inteligente ─────────────────────────────────────────────────

@router.post("/classificar", response_model=ClassificacaoIAResponse)
async def classificar_manifestacao(body: ClassificacaoIARequest):
    """
    Classifica uma manifestação automaticamente:
    tipo, prioridade, categoria, resumo e palavras-chave.
    """
    prompt = f"""Você é especialista em análise de manifestações de ouvidoria governamental da ANTAQ
(Agência Nacional de Transportes Aquaviários), que regula portos, navegação interior e aquaviária.

Analise a manifestação abaixo e responda APENAS com JSON válido (sem markdown, sem comentários):

TEXTO DA MANIFESTAÇÃO:
{body.texto}

Responda com este JSON exato:
{{
  "tipo": "<um de: Reclamação|Denúncia|Solicitação de Informação|Sugestão|Elogio|Outro>",
  "prioridade": "<um de: Crítica|Alta|Média|Baixa>",
  "categoria": "<categoria temática específica, ex: 'Tarifas Portuárias', 'Segurança da Navegação', 'Atendimento ao Usuário'>",
  "resumo": "<resumo objetivo em 1-2 frases>",
  "palavras_chave": ["<palavra1>", "<palavra2>", "<palavra3>"],
  "sentimento": "<positivo|negativo|neutro>",
  "confianca": <número de 0.0 a 1.0>
}}

Critérios de prioridade:
- Crítica: risco à vida, acidente, ilegalidade grave, prazo vencendo em < 3 dias
- Alta: impacto operacional significativo, reclamação recorrente, prazo vencendo em < 7 dias
- Média: demandas regulares sem urgência imediata
- Baixa: sugestões, elogios, solicitações informativas"""

    try:
        resposta = await chamar_ia(prompt, max_tokens=600)
        dados = _extrair_json(resposta)
        return ClassificacaoIAResponse(**dados)
    except Exception as e:
        raise HTTPException(500, f"Erro na classificação: {e}")


# ── Resumo automático ─────────────────────────────────────────────────────────

@router.post("/resumir")
async def resumir_manifestacao(body: dict):
    """Gera resumo executivo de uma manifestação."""
    texto = body.get("texto", "")
    if not texto:
        raise HTTPException(400, "Campo 'texto' é obrigatório")

    prompt = f"""Você é um servidor da ouvidoria da ANTAQ. Gere um resumo executivo claro e objetivo
da manifestação abaixo, em no máximo 3 frases. Foque nos pontos principais e na ação esperada.
NÃO inclua introduções, apenas o resumo direto.

MANIFESTAÇÃO:
{texto}

RESUMO:"""

    try:
        resumo = await chamar_ia(prompt, max_tokens=300)
        return {"resumo": resumo}
    except Exception as e:
        raise HTTPException(500, f"Erro ao resumir: {e}")


# ── Rascunho de resposta ──────────────────────────────────────────────────────

@router.post("/rascunho")
async def gerar_rascunho(body: RespostaRascunhoRequest):
    """
    Gera rascunho de resposta formal para a manifestação.
    Usa template do tipo correspondente se disponível.
    """
    template = _obter_template(body.tipo_manifestacao)

    prompt = f"""Você é um servidor público especializado em ouvidoria governamental da ANTAQ.
Gere uma resposta formal, clara e objetiva para a manifestação abaixo.

DADOS DA MANIFESTAÇÃO:
- Protocolo: {body.protocolo}
- Tipo: {body.tipo_manifestacao}
- Órgão de origem: {body.orgao_origem or 'Não informado'}
- Data de cadastro: {body.data_cadastro or 'Não informado'}
- Responsável: {body.responsavel or config.RESPONSAVEL_PADRAO}

TEXTO DA MANIFESTAÇÃO:
{body.texto_manifestacao}

{f"TEMPLATE DE REFERÊNCIA:\\n{template}" if template else ""}

{f"CONTEXTO ADICIONAL:\\n{body.contexto_adicional}" if body.contexto_adicional else ""}

INSTRUÇÕES:
1. Use linguagem formal, respeitosa e clara (Língua Portuguesa padrão)
2. Referencie o número de protocolo na abertura
3. Trate especificamente o que foi solicitado — não seja genérico
4. Se for reclamação/denúncia: informe que a situação será apurada e dê prazo estimado
5. Feche com os dados do responsável e a assinatura da ANTAQ
6. NÃO invente informações que não constam na manifestação
7. Retorne APENAS o texto da resposta, sem explicações

RESPOSTA:"""

    try:
        rascunho = await chamar_ia(prompt, max_tokens=1200)
        return {
            "rascunho": rascunho,
            "template_base": body.tipo_manifestacao if template else None,
            "provider": config.IA_PROVIDER,
        }
    except Exception as e:
        raise HTTPException(500, f"Erro ao gerar rascunho: {e}")


# ── Sugestão de encaminhamento ────────────────────────────────────────────────

@router.post("/sugerir-encaminhamento")
async def sugerir_encaminhamento(body: dict):
    """Sugere para qual unidade da ANTAQ encaminhar a manifestação."""
    texto = body.get("texto", "")
    tipo  = body.get("tipo", "")

    prompt = f"""Você conhece a estrutura da ANTAQ (Agência Nacional de Transportes Aquaviários).
Com base na manifestação abaixo, sugira a unidade mais adequada para tratar o caso.

TIPO: {tipo}
MANIFESTAÇÃO: {texto}

Responda APENAS com JSON:
{{
  "unidade_sugerida": "<nome da unidade>",
  "sigla": "<sigla>",
  "justificativa": "<motivo em 1 frase>",
  "urgente": <true|false>
}}"""

    try:
        resposta = await chamar_ia(prompt, max_tokens=300)
        dados = _extrair_json(resposta)
        return dados
    except Exception as e:
        raise HTTPException(500, f"Erro ao sugerir encaminhamento: {e}")


# ── Templates ─────────────────────────────────────────────────────────────────

def _obter_template(tipo: str) -> str:
    chave = tipo.lower().strip()
    for k, v in _templates.items():
        if k in chave or chave in k:
            return v
    return ""


@router.post("/templates/upload")
async def upload_templates(arquivo: UploadFile = File(...)):
    """Upload de planilha Excel com templates de resposta (cols: TipoManifestacao | Template)."""
    conteudo = await arquivo.read()
    wb = openpyxl.load_workbook(io.BytesIO(conteudo))
    ws = wb.active
    count = 0
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] and row[1]:
            _templates[str(row[0]).strip().lower()] = str(row[1])
            count += 1
    return {"mensagem": f"{count} templates carregados", "tipos": list(_templates.keys())}


@router.get("/templates")
async def listar_templates():
    return {"templates": list(_templates.keys()), "total": len(_templates)}


@router.get("/provider")
async def provider_ativo():
    return {
        "provider": config.IA_PROVIDER,
        "gemini_configurado": bool(config.GEMINI_API_KEY),
        "openai_configurado": bool(config.OPENAI_API_KEY),
        "claude_configurado": bool(config.ANTHROPIC_API_KEY),
    }
