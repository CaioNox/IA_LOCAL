"""
Router: Normativos — busca de normas e regulamentos ANTAQ
"""
from fastapi import APIRouter, Query
from typing import Optional
import json
from pathlib import Path
from config import config

router = APIRouter()

DADOS_DIR = Path(config.DADOS_DIR)
NORMATIVOS_FILE = DADOS_DIR / "normativos.json"


def _normativos() -> list:
    if NORMATIVOS_FILE.exists():
        return json.loads(NORMATIVOS_FILE.read_text("utf-8"))
    return []


@router.get("/")
async def listar_normativos(
    busca:     Optional[str] = Query(None),
    categoria: Optional[str] = Query(None),
    pagina:    int = Query(1, ge=1),
    por_pagina: int = Query(20, ge=1, le=100),
):
    """Lista normativos da ANTAQ com filtros."""
    todos = _normativos()

    if busca:
        busca_lower = busca.lower()
        todos = [n for n in todos if busca_lower in n.get("titulo", "").lower()
                 or busca_lower in n.get("ementa", "").lower()]
    if categoria:
        todos = [n for n in todos if n.get("categoria", "").lower() == categoria.lower()]

    ini = (pagina - 1) * por_pagina
    return {
        "total": len(todos),
        "pagina": pagina,
        "normativos": todos[ini:ini + por_pagina],
    }


@router.get("/categorias")
async def listar_categorias():
    todos = _normativos()
    cats  = sorted(set(n.get("categoria", "") for n in todos if n.get("categoria")))
    return {"categorias": cats}
