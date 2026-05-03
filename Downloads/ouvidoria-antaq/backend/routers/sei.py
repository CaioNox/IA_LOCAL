"""
Router: SEI — integração SOAP v4.0
"""
from fastapi import APIRouter, HTTPException
from config import config

router = APIRouter()

_sei_client = None

def _get_client():
    global _sei_client
    if _sei_client is None:
        try:
            from zeep import Client
            _sei_client = Client(config.SEI_WSDL)
        except Exception as e:
            raise HTTPException(503, f"SEI indisponível: {e}")
    return _sei_client

def _base():
    return {
        "SiglaSistema":         config.SEI_SIGLA_SISTEMA,
        "IdentificacaoServico": config.SEI_IDENTIFICACAO,
        "IdUnidade":            config.SEI_ID_UNIDADE,
    }

def _serialize(obj):
    if obj is None: return None
    if hasattr(obj, "__dict__"):
        return {k: _serialize(v) for k, v in obj.__dict__.items() if not k.startswith("_")}
    if isinstance(obj, (list, tuple)):
        return [_serialize(i) for i in obj]
    return str(obj) if not isinstance(obj, (str, int, float, bool)) else obj


@router.get("/processo/{protocolo}")
async def consultar_processo(protocolo: str):
    try:
        from zeep.exceptions import Fault
        c = _get_client()
        r = c.service.consultarProcedimento(
            **_base(),
            ProtocoloProcedimento=protocolo,
            SinRetornarAssuntos="S", SinRetornarInteressados="S",
            SinRetornarObservacoes="S", SinRetornarAndamentoGeracao="S",
            SinRetornarAndamentoConclusao="S", SinRetornarUltimoAndamento="S",
            SinRetornarUnidadesProcedimentoAberto="S",
            SinRetornarProcedimentosRelacionados="N",
            SinRetornarProcedimentosAnexados="N",
        )
        return _serialize(r)
    except Exception as e:
        raise HTTPException(400, str(e))


@router.get("/processo/{protocolo}/andamentos")
async def listar_andamentos(protocolo: str):
    try:
        c = _get_client()
        result = c.service.listarAndamentos(
            **_base(), ProtocoloProcedimento=protocolo,
            SinRetornarAtributos="S", Andamentos=None, Tarefas=None, TarefasModulos=None,
        )
        andamentos = [{
            "id":        a.IdAndamento,
            "descricao": a.Descricao,
            "data_hora": str(a.DataHora),
            "unidade":   a.Unidade.Descricao if a.Unidade else None,
            "usuario":   a.Usuario.Nome if a.Usuario else None,
        } for a in (result or [])]
        return {"protocolo": protocolo, "andamentos": andamentos}
    except Exception as e:
        raise HTTPException(400, str(e))


@router.post("/processo/{protocolo}/andamento")
async def registrar_andamento(protocolo: str, body: dict):
    try:
        c = _get_client()
        c.service.lancarAndamento(
            **_base(), ProtocoloProcedimento=protocolo,
            IdTarefa="65", IdTarefaModulo=None,
            Atributos=[{"Nome": "DESCRICAO", "Valor": body.get("descricao", "Manifestação respondida."), "IdOrigem": None}],
        )
        return {"sucesso": True}
    except Exception as e:
        raise HTTPException(400, str(e))


@router.get("/unidades")
async def listar_unidades():
    try:
        c = _get_client()
        result = c.service.listarUnidades(**_base(), IdTipoProcedimento=None, IdSerie=None)
        return [{"id": u.IdUnidade, "sigla": u.Sigla, "descricao": u.Descricao} for u in (result or [])]
    except Exception as e:
        raise HTTPException(400, str(e))
