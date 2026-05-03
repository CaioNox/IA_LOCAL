"""
Modelos de domínio — Ouvidoria ANTAQ
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class TipoManifestacao(str, Enum):
    RECLAMACAO   = "Reclamação"
    DENUNCIA     = "Denúncia"
    SOLICITACAO  = "Solicitação de Informação"
    SUGESTAO     = "Sugestão"
    ELOGIO       = "Elogio"
    OUTRO        = "Outro"


class PrioridadeEnum(str, Enum):
    CRITICA  = "Crítica"
    ALTA     = "Alta"
    MEDIA    = "Média"
    BAIXA    = "Baixa"


class StatusKanban(str, Enum):
    RECEBIDA    = "Recebida"
    EM_ANALISE  = "Em Análise"
    EM_RESPOSTA = "Em Resposta"
    AGUARDANDO  = "Aguardando Complementação"
    RESPONDIDA  = "Respondida"
    ENCERRADA   = "Encerrada"


class Manifestacao(BaseModel):
    id: int
    protocolo: str
    tipo: TipoManifestacao
    status: StatusKanban = StatusKanban.RECEBIDA
    prioridade: PrioridadeEnum = PrioridadeEnum.MEDIA
    assunto: str
    descricao: str
    orgao_origem: Optional[str] = None
    unidade_responsavel: Optional[str] = None
    data_cadastro: str
    data_prazo: Optional[str] = None
    data_resposta: Optional[str] = None
    numero_sei: Optional[str] = None
    categoria_ia: Optional[str] = None
    resumo_ia: Optional[str] = None
    municipio: Optional[str] = None
    uf: Optional[str] = None
    tags: List[str] = Field(default_factory=list)


class RespostaRascunhoRequest(BaseModel):
    tipo_manifestacao: str
    texto_manifestacao: str
    protocolo: str
    orgao_origem: Optional[str] = None
    data_cadastro: Optional[str] = None
    responsavel: Optional[str] = None
    contexto_adicional: Optional[str] = None


class ClassificacaoIARequest(BaseModel):
    texto: str
    protocolo: Optional[str] = None


class ClassificacaoIAResponse(BaseModel):
    tipo: TipoManifestacao
    prioridade: PrioridadeEnum
    categoria: str
    resumo: str
    palavras_chave: List[str]
    sentimento: str  # "positivo" | "negativo" | "neutro"
    confianca: float  # 0.0 a 1.0


class KanbanMoveRequest(BaseModel):
    manifestacao_id: int
    novo_status: StatusKanban
    observacao: Optional[str] = None
    responsavel: Optional[str] = None


class RegistroTramitacao(BaseModel):
    protocolo: str
    tipo_manifestacao: str
    orgao_origem: Optional[str] = None
    data_recebimento: str
    data_prazo: Optional[str] = None
    data_resposta: Optional[str] = None
    responsavel: Optional[str] = None
    situacao: Optional[str] = None
    orgao_atual: Optional[str] = None
    numero_sei: Optional[str] = None
    observacao: Optional[str] = None
