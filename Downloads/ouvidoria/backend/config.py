"""
Configurações do sistema — edite este arquivo com suas credenciais
"""
import os
from dataclasses import dataclass

@dataclass
class Config:
    # ─── fala.br ───────────────────────────────────────────────
    FALABR_BASE_URL: str   = "https://falabr.cgu.gov.br/api"
    FALABR_TOKEN: str      = os.getenv("FALABR_TOKEN", "SEU_TOKEN_AQUI")

    # ─── SEI ───────────────────────────────────────────────────
    SEI_WSDL: str          = os.getenv("SEI_WSDL", "http://SEU_SERVIDOR_SEI/sei/controlador_ws.php?servico=sei")
    SEI_SIGLA_SISTEMA: str = os.getenv("SEI_SIGLA_SISTEMA", "OUVIDORIA")
    SEI_IDENTIFICACAO: str = os.getenv("SEI_IDENTIFICACAO", "SUA_CHAVE_ACESSO_SEI")
    SEI_ID_UNIDADE: str    = os.getenv("SEI_ID_UNIDADE",   "ID_DA_SUA_UNIDADE")

    # ─── Claude / Anthropic ────────────────────────────────────
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "SUA_CHAVE_ANTHROPIC")
    CLAUDE_MODEL: str      = "claude-sonnet-4-20250514"

    # ─── Planilhas ─────────────────────────────────────────────
    PLANILHA_DIR: str      = os.getenv("PLANILHA_DIR", "../dados")

    # ─── Responsável padrão ────────────────────────────────────
    RESPONSAVEL_PADRAO: str = "Equipe de Ouvidoria"
    ORGAO_NOME: str         = "Seu Órgão"


config = Config()
