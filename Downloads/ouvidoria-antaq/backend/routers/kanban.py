"""
Router: Kanban — gestão de status das manifestações (drag & drop)
"""
from fastapi import APIRouter, HTTPException
from typing import List, Optional
import json
from pathlib import Path
from datetime import datetime
from models.schemas import StatusKanban, KanbanMoveRequest
from config import config

router = APIRouter()

DADOS_DIR  = Path(config.DADOS_DIR)
DADOS_DIR.mkdir(exist_ok=True)
KANBAN_FILE = DADOS_DIR / "kanban_estado.json"


# ── Persistência ─────────────────────────────────────────────────────────────

def _carregar() -> dict:
    if KANBAN_FILE.exists():
        return json.loads(KANBAN_FILE.read_text("utf-8"))
    return {"movimentos": [], "estados": {}}


def _salvar(dados: dict):
    KANBAN_FILE.write_text(json.dumps(dados, ensure_ascii=False, indent=2), "utf-8")


# ── Endpoints ────────────────────────────────────────────────────────────────

@router.get("/colunas")
async def listar_colunas():
    """Retorna a definição das colunas do Kanban."""
    return {
        "colunas": [
            {
                "id": StatusKanban.RECEBIDA,
                "titulo": "📥 Recebida",
                "cor": "#1C3F6E",
                "limite_wip": None,
            },
            {
                "id": StatusKanban.EM_ANALISE,
                "titulo": "🔍 Em Análise",
                "cor": "#D4AC0D",
                "limite_wip": 20,
            },
            {
                "id": StatusKanban.EM_RESPOSTA,
                "titulo": "✍️ Em Resposta",
                "cor": "#2B5EA7",
                "limite_wip": 15,
            },
            {
                "id": StatusKanban.AGUARDANDO,
                "titulo": "⏳ Aguardando",
                "cor": "#C0600A",
                "limite_wip": None,
            },
            {
                "id": StatusKanban.RESPONDIDA,
                "titulo": "✅ Respondida",
                "cor": "#1E8449",
                "limite_wip": None,
            },
            {
                "id": StatusKanban.ENCERRADA,
                "titulo": "🔒 Encerrada",
                "cor": "#556070",
                "limite_wip": None,
            },
        ]
    }


@router.post("/mover")
async def mover_manifestacao(body: KanbanMoveRequest):
    """
    Move uma manifestação para outro status no Kanban.
    Registra histórico de movimentos.
    """
    dados = _carregar()

    movimento = {
        "manifestacao_id": body.manifestacao_id,
        "status_anterior": dados["estados"].get(str(body.manifestacao_id), StatusKanban.RECEBIDA),
        "novo_status": body.novo_status,
        "responsavel": body.responsavel,
        "observacao": body.observacao,
        "movido_em": datetime.now().isoformat(),
    }

    dados["estados"][str(body.manifestacao_id)] = body.novo_status
    dados["movimentos"].append(movimento)
    _salvar(dados)

    return {"sucesso": True, "movimento": movimento}


@router.get("/estado/{manifestacao_id}")
async def obter_estado(manifestacao_id: int):
    """Retorna o status Kanban atual de uma manifestação."""
    dados = _carregar()
    status = dados["estados"].get(str(manifestacao_id), StatusKanban.RECEBIDA)
    return {"manifestacao_id": manifestacao_id, "status": status}


@router.get("/historico/{manifestacao_id}")
async def historico_movimentos(manifestacao_id: int):
    """Retorna todos os movimentos de uma manifestação no Kanban."""
    dados = _carregar()
    historico = [
        m for m in dados["movimentos"]
        if m["manifestacao_id"] == manifestacao_id
    ]
    return {"manifestacao_id": manifestacao_id, "historico": historico}


@router.get("/estados/todos")
async def todos_estados():
    """Retorna mapa completo id → status para sincronizar com o frontend."""
    dados = _carregar()
    return {"estados": dados["estados"]}
