"""
Router: Resposta IA — gera rascunho usando Claude + template Excel
"""
from fastapi import APIRouter, HTTPException, UploadFile, File
from anthropic import Anthropic
import openpyxl
import io
from config import config

router = APIRouter()
client_ai = Anthropic(api_key=config.ANTHROPIC_API_KEY)


# ─── Templates em memória (carregados do Excel) ────────────────────────────
_templates: dict[str, str] = {}


def carregar_templates_excel(caminho: str):
    """
    Lê planilha Excel com templates de resposta.
    Espera colunas: TipoManifestacao | Template
    """
    try:
        wb = openpyxl.load_workbook(caminho)
        ws = wb.active
        for row in ws.iter_rows(min_row=2, values_only=True):
            tipo, template = row[0], row[1]
            if tipo and template:
                _templates[str(tipo).strip().lower()] = str(template)
        return len(_templates)
    except Exception as e:
        raise RuntimeError(f"Erro ao carregar templates: {e}")


def _obter_template(tipo_manifestacao: str) -> str:
    """Busca template pelo tipo. Fallback para genérico."""
    chave = tipo_manifestacao.lower().strip()
    for k, v in _templates.items():
        if k in chave or chave in k:
            return v
    return _templates.get("generico", _templates.get("padrão", list(_templates.values())[0] if _templates else ""))


# ── Endpoints ──────────────────────────────────────────────────────────────

@router.post("/gerar-rascunho")
async def gerar_rascunho(body: dict):
    """
    Recebe dados da manifestação e retorna rascunho de resposta gerado por IA.

    Body esperado:
    {
        "tipo_manifestacao": "Reclamação",
        "texto_manifestacao": "...",
        "protocolo": "00123.456/2025",
        "orgao_origem": "Ministério X",
        "data_cadastro": "2025-04-01",
        "responsavel": "João Silva"
    }
    """
    tipo        = body.get("tipo_manifestacao", "")
    texto       = body.get("texto_manifestacao", "")
    protocolo   = body.get("protocolo", "")
    orgao       = body.get("orgao_origem", "")
    data        = body.get("data_cadastro", "")
    responsavel = body.get("responsavel", config.RESPONSAVEL_PADRAO)

    if not texto:
        raise HTTPException(400, "texto_manifestacao é obrigatório")

    template = _obter_template(tipo)

    prompt = f"""Você é um servidor público especializado em ouvidoria governamental.
Sua tarefa é gerar uma resposta formal, clara e objetiva para a manifestação abaixo,
adaptando o template fornecido com os dados específicos desta manifestação.

DADOS DA MANIFESTAÇÃO:
- Protocolo: {protocolo}
- Tipo: {tipo}
- Órgão de origem: {orgao}
- Data de cadastro: {data}
- Responsável: {responsavel}

TEXTO DA MANIFESTAÇÃO:
{texto}

TEMPLATE DE RESPOSTA (adapte mantendo a estrutura formal):
{template if template else "Não há template disponível. Gere uma resposta formal padrão de ouvidoria."}

INSTRUÇÕES:
1. Mantenha linguagem formal e respeitosa
2. Substitua todos os campos variáveis ([DATA], [PROTOCOLO], [ORGAO], etc.) pelos dados reais
3. A resposta deve ser objetiva e tratar especificamente o que foi solicitado
4. Não invente informações que não estejam na manifestação
5. Se o template não couber, use o contexto para criar resposta adequada ao tipo '{tipo}'
6. Retorne APENAS o texto da resposta, sem comentários ou explicações

RESPOSTA:"""

    try:
        message = client_ai.messages.create(
            model=config.CLAUDE_MODEL,
            max_tokens=1500,
            messages=[{"role": "user", "content": prompt}]
        )
        rascunho = message.content[0].text.strip()
        return {
            "rascunho": rascunho,
            "template_usado": tipo,
            "tokens_usados": message.usage.input_tokens + message.usage.output_tokens,
        }
    except Exception as e:
        raise HTTPException(500, f"Erro na IA: {e}")


@router.post("/carregar-templates")
async def upload_templates(arquivo: UploadFile = File(...)):
    """Faz upload do Excel com templates de resposta."""
    conteudo = await arquivo.read()
    wb = openpyxl.load_workbook(io.BytesIO(conteudo))
    ws = wb.active
    count = 0
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] and row[1]:
            _templates[str(row[0]).strip().lower()] = str(row[1])
            count += 1
    return {"mensagem": f"{count} templates carregados com sucesso", "tipos": list(_templates.keys())}


@router.get("/templates")
async def listar_templates():
    """Lista os tipos de template disponíveis."""
    return {"templates": list(_templates.keys()), "total": len(_templates)}
