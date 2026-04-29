"""
Router: SEI — integração via Web Services SOAP v4.0
Documentação: SEI-WebServices-v4_0.pdf
"""
from fastapi import APIRouter, HTTPException
from zeep import Client
from zeep.exceptions import Fault
import functools
from config import config

router = APIRouter()

# ── Cliente SOAP (lazy init) ────────────────────────────────────────────────
_sei_client = None

def get_sei_client():
    global _sei_client
    if _sei_client is None:
        try:
            _sei_client = Client(config.SEI_WSDL)
        except Exception as e:
            raise HTTPException(503, f"SEI indisponível: {e}")
    return _sei_client


def _base():
    """Parâmetros obrigatórios em toda chamada SEI."""
    return {
        "SiglaSistema":      config.SEI_SIGLA_SISTEMA,
        "IdentificacaoServico": config.SEI_IDENTIFICACAO,
        "IdUnidade":         config.SEI_ID_UNIDADE,
    }


# ── Endpoints ──────────────────────────────────────────────────────────────

@router.get("/processo/{protocolo}")
async def consultar_processo(protocolo: str):
    """
    Retorna detalhes completos do processo SEI incluindo andamentos.
    Usa: consultarProcedimento
    """
    try:
        client = get_sei_client()
        result = client.service.consultarProcedimento(
            **_base(),
            ProtocoloProcedimento=protocolo,
            SinRetornarAssuntos="S",
            SinRetornarInteressados="S",
            SinRetornarObservacoes="S",
            SinRetornarAndamentoGeracao="S",
            SinRetornarAndamentoConclusao="S",
            SinRetornarUltimoAndamento="S",
            SinRetornarUnidadesProcedimentoAberto="S",
            SinRetornarProcedimentosRelacionados="N",
            SinRetornarProcedimentosAnexados="N",
        )
        return _serialize(result)
    except Fault as e:
        raise HTTPException(400, f"SEI erro: {e.message}")


@router.get("/processo/{protocolo}/andamentos")
async def listar_andamentos_processo(protocolo: str):
    """
    Lista todos os andamentos (tramitações) de um processo SEI.
    Usa: listarAndamentos — retorna cadeia completa de órgãos.
    """
    try:
        client = get_sei_client()
        result = client.service.listarAndamentos(
            **_base(),
            ProtocoloProcedimento=protocolo,
            SinRetornarAtributos="S",
            Andamentos=None,
            Tarefas=None,
            TarefasModulos=None,
        )
        andamentos = []
        for a in (result or []):
            andamentos.append({
                "id":        a.IdAndamento,
                "descricao": a.Descricao,
                "data_hora": str(a.DataHora),
                "unidade":   a.Unidade.Descricao if a.Unidade else None,
                "usuario":   a.Usuario.Nome if a.Usuario else None,
            })
        return {"protocolo": protocolo, "andamentos": andamentos}
    except Fault as e:
        raise HTTPException(400, f"SEI erro: {e.message}")


@router.post("/processo/{protocolo}/andamento")
async def registrar_andamento(protocolo: str, body: dict):
    """
    Lança andamento no processo SEI (registro de resposta enviada).
    Usa: lancarAndamento com tarefa 65 (atualização de andamento)
    """
    try:
        client = get_sei_client()
        result = client.service.lancarAndamento(
            **_base(),
            ProtocoloProcedimento=protocolo,
            IdTarefa="65",
            IdTarefaModulo=None,
            Atributos=[{
                "Nome":  "DESCRICAO",
                "Valor": body.get("descricao", "Manifestação respondida via sistema de ouvidoria."),
                "IdOrigem": None,
            }],
        )
        return {"sucesso": True, "andamento": _serialize(result)}
    except Fault as e:
        raise HTTPException(400, f"SEI erro: {e.message}")


@router.post("/processo/{protocolo}/enviar")
async def enviar_processo(protocolo: str, body: dict):
    """
    Envia processo para próxima unidade.
    Usa: enviarProcesso
    """
    try:
        client = get_sei_client()
        unidades_destino = [{"IdUnidade": uid} for uid in body.get("ids_unidades_destino", [])]
        result = client.service.enviarProcesso(
            **_base(),
            ProtocoloProcedimento=protocolo,
            UnidadesDestino=unidades_destino,
            SinManterAbertoUnidade=body.get("manter_aberto", "N"),
            SinRemoverAnotacao="N",
            SinEnviarEmailNotificacao=body.get("notificar_email", "N"),
            DataRetornoProgramado=None,
            DiasRetornoProgramado=None,
            SinDiasUteisRetornoProgramado="N",
            SinReabrir="N",
        )
        return {"sucesso": True}
    except Fault as e:
        raise HTTPException(400, f"SEI erro: {e.message}")


@router.get("/unidades")
async def listar_unidades():
    """Lista unidades disponíveis no SEI."""
    try:
        client = get_sei_client()
        result = client.service.listarUnidades(**_base(), IdTipoProcedimento=None, IdSerie=None)
        return [{"id": u.IdUnidade, "sigla": u.Sigla, "descricao": u.Descricao} for u in (result or [])]
    except Fault as e:
        raise HTTPException(400, f"SEI erro: {e.message}")


def _serialize(obj):
    """Converte objeto SOAP em dict serializável."""
    if obj is None:
        return None
    if hasattr(obj, "__dict__"):
        return {k: _serialize(v) for k, v in obj.__dict__.items() if not k.startswith("_")}
    if isinstance(obj, (list, tuple)):
        return [_serialize(i) for i in obj]
    return str(obj) if not isinstance(obj, (str, int, float, bool)) else obj
