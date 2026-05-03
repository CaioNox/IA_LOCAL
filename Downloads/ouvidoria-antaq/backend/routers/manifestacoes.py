"""
Router: Manifestações — integração com API fala.br + estado local
"""
from fastapi import APIRouter, HTTPException, Query
from typing import Optional
import httpx
import json
from pathlib import Path
from datetime import datetime
from config import config

router = APIRouter()

DADOS_DIR  = Path(config.DADOS_DIR)
DADOS_DIR.mkdir(exist_ok=True)
LOG_FILE   = DADOS_DIR / "registro_tramitacoes.json"
KANBAN_FILE = DADOS_DIR / "kanban_estado.json"

# Validar token
if not config.FALABR_TOKEN or config.FALABR_TOKEN == "":
    import logging
    logger = logging.getLogger(__name__)
    logger.warning("⚠️  FALABR_TOKEN não configurado! Configure no arquivo .env")

HEADERS = {
    "Authorization": f"Bearer {config.FALABR_TOKEN}",
    "Content-Type": "application/json",
    "Accept": "application/json",
}


async def _get(path: str, params: dict = None):
    if not config.FALABR_TOKEN or config.FALABR_TOKEN == "":
        raise HTTPException(
            status_code=500,
            detail="Token fala.br não configurado. Configure FALABR_TOKEN no arquivo .env"
        )
    url = f"{config.FALABR_BASE_URL}/{path}"
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.get(url, headers=HEADERS, params=params)
        if r.status_code != 200:
            raise HTTPException(status_code=r.status_code, detail=r.text)
        return r.json()
    except Exception as e:
        if isinstance(e, HTTPException):
            raise
        raise HTTPException(status_code=500, detail=f"Erro ao conectar fala.br: {str(e)}")


async def _post(path: str, body: dict):
    if not config.FALABR_TOKEN or config.FALABR_TOKEN == "":
        raise HTTPException(
            status_code=500,
            detail="Token fala.br não configurado. Configure FALABR_TOKEN no arquivo .env"
        )
    url = f"{config.FALABR_BASE_URL}/{path}"
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.post(url, headers=HEADERS, json=body)
        if r.status_code not in (200, 201):
            raise HTTPException(status_code=r.status_code, detail=r.text)
        return r.json()
    except Exception as e:
        if isinstance(e, HTTPException):
            raise
        raise HTTPException(status_code=500, detail=f"Erro ao conectar fala.br: {str(e)}")


def _estados_kanban() -> dict:
    if KANBAN_FILE.exists():
        return json.loads(KANBAN_FILE.read_text("utf-8")).get("estados", {})
    return {}


@router.get("/")
async def listar_manifestacoes(
    situacao:    Optional[int] = Query(None),
    tipo:        Optional[str] = Query(None),
    prioridade:  Optional[str] = Query(None),
    status:      Optional[str] = Query(None),
    data_inicio: Optional[str] = Query(None),
    data_fim:    Optional[str] = Query(None),
    busca:       Optional[str] = Query(None),
    pagina:      int = Query(1, ge=1),
    por_pagina:  int = Query(20, ge=1, le=100),
):
    params = {
        "PosInicioPagina": (pagina - 1) * por_pagina,
        "MaxResultados":   por_pagina,
    }
    if situacao:    params["IdSituacaoManifestacao"] = situacao
    if data_inicio: params["DataCadastroInicio"]     = data_inicio
    if data_fim:    params["DataCadastroFim"]         = data_fim
    if busca:       params["NumProtocolo"]            = busca

    resultado = await _get("manifestacoes", params)

    # API retorna array direto
    estados = _estados_kanban()
    lista = resultado if isinstance(resultado, list) else resultado.get("resultado", [])
    for m in lista:
        m["status_kanban"] = estados.get(str(m.get("IdManifestacao", "")), "Recebida")

    return resultado


@router.get("/situacoes")
async def listar_situacoes():
    return await _get("situacoes-manifestacao")


@router.get("/tipos")
async def listar_tipos():
    return await _get("tipos-manifestacao")


@router.get("/{id}")
async def detalhar_manifestacao(id: str):
    """Detalha uma manifestação. Aceita ID numérico ou protocolo."""
    try:
        # Tentar converter para int se for numérico
        id_num = int(id) if id.isdigit() else id
    except (ValueError, AttributeError):
        id_num = id

    dados = await _get(f"manifestacoes/{id_num}")
    estados = _estados_kanban()
    dados["status_kanban"] = estados.get(str(id_num), "Recebida")
    return dados


@router.get("/{id}/tramitacoes")
async def tramitacoes_manifestacao(id: int):
    dados = await _get(f"manifestacoes/{id}")
    historico = dados.get("Historico", [])

    encaminhamentos = []
    for h in historico:
        acao = h.get("HistoricoAcao", {})
        enc  = h.get("Encaminhamento")
        encaminhamentos.append({
            "dataHora":    acao.get("DataHoraAcao"),
            "responsavel": acao.get("Responsavel"),
            "acao":        acao.get("DescTipoAcaoManifestacao"),
            "unidadeDestino": {
                "nome": enc["OuvidoriaDestino"]["NomOuvidoria"] if enc else None
            } if enc else None,
            "observacao": acao.get("InformacoesAdicionais"),
        })

    return {
        "id":           id,
        "protocolo":    dados.get("NumerosProtocolo", [None])[0],
        "tipo":         dados.get("TipoManifestacao", {}).get("DescTipoManifestacao"),
        "orgao_origem": dados.get("OuvidoriaDestino", {}).get("NomOuvidoria"),
        "data_cadastro": dados.get("DataCadastro"),
        "data_prazo":   dados.get("PrazoAtendimento"),
        "situacao":     dados.get("Situacao", {}).get("DescSituacaoManifestacao"),
        "encaminhamentos": encaminhamentos,
        "historico_respostas": [
            h.get("Resposta") for h in historico if h.get("Resposta")
        ],
    }


@router.post("/{id}/responder")
async def responder_manifestacao(id: str, body: dict):
    """Envia resposta para uma manifestação. Aceita ID numérico ou protocolo."""
    try:
        id_num = int(id) if id.isdigit() else id
    except (ValueError, AttributeError):
        id_num = id

    payload = {
        "texto":                body.get("texto"),
        "idTipoResposta":       body.get("tipo_resposta_id", 1),
        "indDemandaResolvida":  body.get("demanda_resolvida", True),
    }
    resultado = await _post(f"manifestacoes/{id_num}/respostas", payload)

    # Registrar tramitação local
    _registrar_local({
        "protocolo":         body.get("protocolo", str(id_num)),
        "tipo_manifestacao": body.get("tipo_manifestacao", ""),
        "orgao_origem":      body.get("orgao_origem", ""),
        "data_recebimento":  body.get("data_recebimento", ""),
        "data_prazo":        body.get("data_prazo", ""),
        "data_resposta":     datetime.now().strftime("%Y-%m-%d"),
        "responsavel":       body.get("responsavel", config.RESPONSAVEL_PADRAO),
        "situacao":          "Respondida",
        "numero_sei":        body.get("numero_sei", ""),
    })
    return resultado


def _registrar_local(dados: dict):
    registros = json.loads(LOG_FILE.read_text("utf-8")) if LOG_FILE.exists() else []
    dados["id_registro"]  = len(registros) + 1
    dados["registrado_em"] = datetime.now().isoformat()
    registros.append(dados)
    LOG_FILE.write_text(json.dumps(registros, ensure_ascii=False, indent=2), "utf-8")
