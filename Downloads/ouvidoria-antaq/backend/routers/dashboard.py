"""
Router: Dashboard — KPIs e estatísticas para tomada de decisão
"""
from fastapi import APIRouter, Query
from typing import Optional
from datetime import date, datetime, timedelta
import json
from pathlib import Path
from config import config

router = APIRouter()

DADOS_DIR  = Path(config.DADOS_DIR)
LOG_FILE   = DADOS_DIR / "registro_tramitacoes.json"
KANBAN_FILE = DADOS_DIR / "kanban_estado.json"


def _registros() -> list:
    if LOG_FILE.exists():
        return json.loads(LOG_FILE.read_text("utf-8"))
    return []


def _estados_kanban() -> dict:
    if KANBAN_FILE.exists():
        return json.loads(KANBAN_FILE.read_text("utf-8")).get("estados", {})
    return {}


@router.get("/kpis")
async def kpis(
    data_inicio: Optional[str] = Query(None),
    data_fim:    Optional[str] = Query(None),
):
    """KPIs principais para os cards do dashboard."""
    todos = _registros()
    estados = _estados_kanban()
    hoje = date.today().isoformat()
    mes  = hoje[:7]

    # Filtro de período
    if data_inicio or data_fim:
        filtrados = []
        for r in todos:
            dr = r.get("data_recebimento", "")
            if data_inicio and dr < data_inicio:
                continue
            if data_fim and dr > data_fim:
                continue
            filtrados.append(r)
    else:
        filtrados = todos

    respondidas = [r for r in filtrados if r.get("data_resposta")]
    pendentes   = [r for r in filtrados if not r.get("data_resposta")]

    # SLA — manifestações que venceram
    vencidas = []
    em_alerta = []
    for r in pendentes:
        prazo = r.get("data_prazo", "")
        if prazo:
            if prazo < hoje:
                vencidas.append(r)
            elif prazo <= (date.today() + timedelta(days=5)).isoformat():
                em_alerta.append(r)

    # Tempo médio de resposta
    tempos = []
    for r in respondidas:
        dr = r.get("data_recebimento", "")
        dp = r.get("data_resposta", "")
        if dr and dp:
            try:
                d1 = datetime.fromisoformat(dr[:10])
                d2 = datetime.fromisoformat(dp[:10])
                tempos.append((d2 - d1).days)
            except Exception:
                pass
    tempo_medio = round(sum(tempos) / len(tempos), 1) if tempos else 0

    return {
        "total": len(filtrados),
        "total_hoje": sum(1 for r in todos if r.get("data_recebimento", "").startswith(hoje)),
        "total_mes": sum(1 for r in todos if r.get("data_recebimento", "").startswith(mes)),
        "respondidas": len(respondidas),
        "pendentes": len(pendentes),
        "vencidas": len(vencidas),
        "em_alerta": len(em_alerta),
        "taxa_resposta_pct": round(len(respondidas) / len(filtrados) * 100, 1) if filtrados else 0,
        "tempo_medio_resposta_dias": tempo_medio,
    }


@router.get("/por-tipo")
async def por_tipo():
    """Distribuição por tipo de manifestação."""
    todos = _registros()
    return _agrupar(todos, "tipo_manifestacao")


@router.get("/por-status")
async def por_status():
    """Distribuição por status (inclui Kanban)."""
    estados = _estados_kanban()
    contagem: dict[str, int] = {}
    for status in estados.values():
        contagem[status] = contagem.get(status, 0) + 1
    return contagem


@router.get("/por-prioridade")
async def por_prioridade():
    """Distribuição por prioridade."""
    todos = _registros()
    return _agrupar(todos, "prioridade")


@router.get("/tendencia")
async def tendencia(dias: int = Query(30, ge=7, le=365)):
    """Série temporal de manifestações recebidas nos últimos N dias."""
    todos = _registros()
    hoje  = date.today()
    serie: dict[str, int] = {}

    for i in range(dias - 1, -1, -1):
        d = (hoje - timedelta(days=i)).isoformat()
        serie[d] = 0

    for r in todos:
        dr = r.get("data_recebimento", "")[:10]
        if dr in serie:
            serie[dr] += 1

    return [{"data": k, "total": v} for k, v in serie.items()]


@router.get("/sla-resumo")
async def sla_resumo():
    """Resumo de SLA para o dashboard."""
    todos   = _registros()
    hoje    = date.today().isoformat()

    dentro  = 0
    vencido = 0
    sem_prazo = 0

    for r in todos:
        if r.get("data_resposta"):
            # já respondida — verificar se foi dentro do prazo
            prazo = r.get("data_prazo", "")
            resp  = r.get("data_resposta", "")
            if prazo and resp:
                if resp[:10] <= prazo:
                    dentro += 1
                else:
                    vencido += 1
            else:
                dentro += 1
        else:
            prazo = r.get("data_prazo", "")
            if not prazo:
                sem_prazo += 1
            elif prazo < hoje:
                vencido += 1
            else:
                dentro += 1

    total = dentro + vencido
    return {
        "dentro_prazo": dentro,
        "fora_prazo":   vencido,
        "sem_prazo":    sem_prazo,
        "percentual_dentro": round(dentro / total * 100, 1) if total else 0,
    }


@router.get("/top-assuntos")
async def top_assuntos(limite: int = 10):
    todos = _registros()
    return _agrupar(todos, "tipo_manifestacao", limite)


def _agrupar(registros: list, campo: str, limite: int = 10) -> list:
    cont: dict[str, int] = {}
    for r in registros:
        k = r.get(campo) or "Não informado"
        cont[k] = cont.get(k, 0) + 1
    ordenado = sorted(cont.items(), key=lambda x: x[1], reverse=True)[:limite]
    return [{"nome": k, "total": v} for k, v in ordenado]
