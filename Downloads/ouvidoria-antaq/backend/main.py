"""
Ouvidoria ANTAQ — Backend Principal
FastAPI + fala.br + SEI + IA (Gemini/OpenAI/Claude)
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from routers import manifestacoes, sei, resposta_ia, relatorio, kanban, dashboard, normativos

app = FastAPI(
    title="Ouvidoria ANTAQ",
    description="Sistema unificado de gestão de manifestações da ANTAQ",
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ─────────────────────────────────────────────────────────────────
app.include_router(manifestacoes.router, prefix="/api/manifestacoes", tags=["Manifestações"])
app.include_router(sei.router,           prefix="/api/sei",           tags=["SEI"])
app.include_router(resposta_ia.router,   prefix="/api/ia",            tags=["IA"])
app.include_router(relatorio.router,     prefix="/api/relatorio",     tags=["Relatório"])
app.include_router(kanban.router,        prefix="/api/kanban",        tags=["Kanban"])
app.include_router(dashboard.router,     prefix="/api/dashboard",     tags=["Dashboard"])
app.include_router(normativos.router,    prefix="/api/normativos",    tags=["Normativos"])


@app.get("/api/health")
async def health():
    return {"status": "ok", "sistema": "Ouvidoria ANTAQ v2.0"}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
