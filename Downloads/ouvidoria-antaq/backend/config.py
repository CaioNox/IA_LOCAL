"""
Configurações do sistema — edite o .env com suas credenciais
"""
import os
from dataclasses import dataclass, field
from dotenv import load_dotenv

# Carregar .env ANTES de qualquer coisa
load_dotenv()


@dataclass
class Config:
    # ─── fala.br ───────────────────────────────────────────────────────────
    FALABR_BASE_URL: str    = "https://falabr.cgu.gov.br/api"
    FALABR_TOKEN: str       = os.getenv("FALABR_TOKEN", "sem key")

    # ─── SEI ───────────────────────────────────────────────────────────────
    SEI_WSDL: str           = os.getenv("SEI_WSDL", "")
    SEI_SIGLA_SISTEMA: str  = os.getenv("SEI_SIGLA_SISTEMA", "OUVIDORIA")
    SEI_IDENTIFICACAO: str  = os.getenv("SEI_IDENTIFICACAO", "")
    SEI_ID_UNIDADE: str     = os.getenv("SEI_ID_UNIDADE", "")

    # ─── IA — Gemini (principal) ────────────────────────────────────────────
    GEMINI_API_KEY: str     = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str       = "gemini-1.5-pro"

    # ─── IA — OpenAI (backup) ──────────────────────────────────────────────
    OPENAI_API_KEY: str     = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str       = "gpt-4o-mini"

    # ─── IA — Anthropic (legado/opcional) ──────────────────────────────────
    ANTHROPIC_API_KEY: str  = os.getenv("ANTHROPIC_API_KEY", "")
    CLAUDE_MODEL: str       = "claude-sonnet-4-20250514"

    # ─── Provider ativo ────────────────────────────────────────────────────
    # Opções: "gemini" | "openai" | "claude"
    IA_PROVIDER: str        = os.getenv("IA_PROVIDER", "gemini")

    # ─── Dados locais ──────────────────────────────────────────────────────
    DADOS_DIR: str          = os.getenv("DADOS_DIR", "./dados")

    # ─── Organização ───────────────────────────────────────────────────────
    ORGAO_NOME: str         = "ANTAQ — Agência Nacional de Transportes Aquaviários"
    RESPONSAVEL_PADRAO: str = "Equipe de Ouvidoria ANTAQ"


config = Config()
