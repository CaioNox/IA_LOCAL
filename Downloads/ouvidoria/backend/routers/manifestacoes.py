"""
Router: Manifestações — integração com API fala.br
"""
from fastapi import APIRouter, HTTPException, Query
from typing import Optional
import httpx
from config import config

router = APIRouter()

HEADERS = {
    "Authorization": f"Bearer {config.FALABR_TOKEN}",
    "Content-Type": "application/json",
    "Accept": "application/json",
}


async def _get(path: str, params: dict = None):
    url = f"{config.FALABR_BASE_URL}/{path}"
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.get(url, headers=HEADERS, params=params)
    if r.status_code != 200:
        raise HTTPException(status_code=r.status_code, detail=r.text)
    return r.json()


async def _post(path: str, body: dict):
    url = f"{config.FALABR_BASE_URL}/{path}"
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.post(url, headers=HEADERS, json=body)
    if r.status_code not in (200, 201):
        raise HTTPException(status_code=r.status_code, detail=r.text)
    return r.json()


# ── Endpoints ──────────────────────────────────────────────────────────────

@router.get("/")
async def listar_manifestacoes(
    situacao: Optional[int]  = Query(None, description="Id da situação"),
    data_inicio: Optional[str] = Query(None),
    data_fim: Optional[str]    = Query(None),
    pagina: int = Query(1),
    por_pagina: int = Query(20),
):
    """Lista manifestações da ouvidoria com filtros."""
    params = {
        "PosInicioPagina": (pagina - 1) * por_pagina,
        "MaxResultados": por_pagina,
    }
    if situacao:
        params["IdSituacaoManifestacao"] = situacao
    if data_inicio:
        params["DataCadastroInicio"] = data_inicio
    if data_fim:
        params["DataCadastroFim"] = data_fim

    return await _get("manifestacoes", params)


@router.get("/{id}")
async def detalhar_manifestacao(id: int):
    """Retorna todos os detalhes de uma manifestação."""
    return await _get(f"manifestacoes/{id}")


@router.get("/{id}/tramitacoes")
async def tramitacoes_manifestacao(id: int):
    """Busca andamentos/encaminhamentos de uma manifestação (cadeia completa)."""
    dados = await _get(f"manifestacoes/{id}")
    # A manifestação já traz encaminhamentos; retornamos estruturado
    return {
        "id": id,
        "protocolo": dados.get("numProtocolo"),
        "tipo": dados.get("tipoProcedimento", {}).get("nome"),
        "orgao_origem": dados.get("ouvidoria", {}).get("nome"),
        "data_cadastro": dados.get("dataCadastro"),
        "data_prazo": dados.get("dataPrazoResposta"),
        "situacao": dados.get("situacaoManifestacao", {}).get("descricao"),
        "encaminhamentos": dados.get("encaminhamentos", []),
        "historico_respostas": dados.get("respostas", []),
    }


@router.post("/{id}/responder")
async def responder_manifestacao(id: int, body: dict):
    """
    Publica resposta na manifestação.
    Body esperado: { texto, tipo_resposta_id, demanda_resolvida }
    """
    payload = {
        "texto": body.get("texto"),
        "idTipoResposta": body.get("tipo_resposta_id", 1),
        "indDemandaResolvida": body.get("demanda_resolvida", True),
    }
    return await _post(f"manifestacoes/{id}/respostas", payload)


@router.get("/situacoes/lista")
async def listar_situacoes():
    return await _get("situacoes-manifestacao")


@router.get("/tipos/lista")
async def listar_tipos():
    return await _get("tipos-manifestacao")
