"""
Sistema de Ouvidoria - Backend Principal
FastAPI + integração fala.br + SEI + Claude IA
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from pathlib import Path

from routers import manifestacoes, sei, relatorio, resposta

app = FastAPI(
    title="Sistema de Ouvidoria",
    description="Automação de manifestações fala.br + SEI",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rotas da API
app.include_router(manifestacoes.router, prefix="/api/manifestacoes", tags=["Manifestações"])
app.include_router(sei.router,           prefix="/api/sei",           tags=["SEI"])
app.include_router(resposta.router,      prefix="/api/resposta",      tags=["Resposta IA"])
app.include_router(relatorio.router, prefix="/api/relatorio", tags=["Relatório"])

# Caminhos do projeto
BASE = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE / "frontend"
STATIC_DIR = FRONTEND_DIR / "static"
TEMPLATES_DIR = FRONTEND_DIR / "templates"
INDEX_TEMPLATE = TEMPLATES_DIR / "index.html"

# Frontend estático
# O diretório static é opcional: só será montado se existir.
if STATIC_DIR.exists() and STATIC_DIR.is_dir():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# O diretório templates é necessário para renderizar a página inicial.
if not TEMPLATES_DIR.exists() or not TEMPLATES_DIR.is_dir():
    raise RuntimeError(
        f"Diretório de templates não encontrado: '{TEMPLATES_DIR}'. "
        "Crie a pasta 'frontend/templates' na raiz do projeto."
    )

templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


@app.get("/")
async def index(request: Request):
    if not INDEX_TEMPLATE.exists():
        raise HTTPException(
            status_code=500,
            detail=(
                f"Template inicial não encontrado: '{INDEX_TEMPLATE}'. "
                "Crie o arquivo 'frontend/templates/index.html'."
            )
        )

    return templates.TemplateResponse("index.html", {"request": request})


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
