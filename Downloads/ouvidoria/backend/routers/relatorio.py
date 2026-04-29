"""
Router: Relatório — geração de planilhas diária/mensal e PDF
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from datetime import datetime, date
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import json
import os
from pathlib import Path
from config import config

router = APIRouter()

DADOS_DIR = Path(config.PLANILHA_DIR)
DADOS_DIR.mkdir(exist_ok=True)

LOG_FILE = DADOS_DIR / "registro_tramitacoes.json"


# ─── Registro de tramitações (banco de dados simples em JSON) ──────────────

def _carregar_registros() -> list:
    if LOG_FILE.exists():
        return json.loads(LOG_FILE.read_text(encoding="utf-8"))
    return []


def _salvar_registros(registros: list):
    LOG_FILE.write_text(json.dumps(registros, ensure_ascii=False, indent=2), encoding="utf-8")


def registrar_tramitacao(dados: dict):
    """Adiciona novo registro de tramitação."""
    registros = _carregar_registros()
    dados["id_registro"] = len(registros) + 1
    dados["registrado_em"] = datetime.now().isoformat()
    registros.append(dados)
    _salvar_registros(registros)
    return dados


# ─── Estilo Excel ──────────────────────────────────────────────────────────

AZUL_GOV    = "1C3F6E"
AZUL_CLARO  = "D6E4F0"
VERDE_OK    = "1E8449"
CINZA       = "F2F2F2"

def _estilo_cabecalho(cell, cor=AZUL_GOV):
    cell.font      = Font(bold=True, color="FFFFFF", size=10)
    cell.fill      = PatternFill("solid", fgColor=cor)
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    cell.border    = _borda()

def _borda():
    lado = Side(style="thin", color="CCCCCC")
    return Border(left=lado, right=lado, top=lado, bottom=lado)

def _estilo_dado(cell, cor_fundo=None):
    cell.alignment = Alignment(vertical="center", wrap_text=True)
    cell.border    = _borda()
    if cor_fundo:
        cell.fill = PatternFill("solid", fgColor=cor_fundo)


# ─── Geração de planilha ───────────────────────────────────────────────────

def _gerar_excel(registros: list, titulo: str, caminho: Path) -> Path:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Tramitações"

    # Cabeçalho principal
    ws.merge_cells("A1:K1")
    c = ws["A1"]
    c.value     = titulo
    c.font      = Font(bold=True, size=13, color="FFFFFF")
    c.fill      = PatternFill("solid", fgColor=AZUL_GOV)
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 28

    # Sub-cabeçalho com data de geração
    ws.merge_cells("A2:K2")
    c2 = ws["A2"]
    c2.value     = f"Gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M')}"
    c2.font      = Font(italic=True, size=9, color="555555")
    c2.alignment = Alignment(horizontal="right")
    ws.row_dimensions[2].height = 16

    # Colunas
    colunas = [
        ("Protocolo",           18),
        ("Tipo",                20),
        ("Órgão Origem",        25),
        ("Data Recebimento",    16),
        ("Prazo Resposta",      16),
        ("Data Resposta",       16),
        ("Responsável",         20),
        ("Situação",            15),
        ("Órgão Atual",         25),
        ("Nº SEI",              18),
        ("Obs.",                30),
    ]

    for col_idx, (nome, largura) in enumerate(colunas, 1):
        cell = ws.cell(row=3, column=col_idx, value=nome)
        _estilo_cabecalho(cell)
        ws.column_dimensions[get_column_letter(col_idx)].width = largura
    ws.row_dimensions[3].height = 22

    # Dados
    for row_idx, reg in enumerate(registros, 4):
        cor = CINZA if row_idx % 2 == 0 else None
        valores = [
            reg.get("protocolo"),
            reg.get("tipo_manifestacao"),
            reg.get("orgao_origem"),
            reg.get("data_recebimento"),
            reg.get("data_prazo"),
            reg.get("data_resposta"),
            reg.get("responsavel"),
            reg.get("situacao"),
            reg.get("orgao_atual"),
            reg.get("numero_sei"),
            reg.get("observacao"),
        ]
        for col_idx, valor in enumerate(valores, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=valor)
            _estilo_dado(cell, cor)
        ws.row_dimensions[row_idx].height = 18

    # Linha de totais
    linha_total = len(registros) + 4
    ws.merge_cells(f"A{linha_total}:J{linha_total}")
    ct = ws[f"A{linha_total}"]
    ct.value     = f"Total de registros: {len(registros)}"
    ct.font      = Font(bold=True, size=10)
    ct.fill      = PatternFill("solid", fgColor=AZUL_CLARO)
    ct.alignment = Alignment(horizontal="right", vertical="center")
    ws.row_dimensions[linha_total].height = 20

    ws.freeze_panes = "A4"
    ws.auto_filter.ref = f"A3:K{linha_total - 1}"

    wb.save(caminho)
    return caminho


# ── Endpoints ──────────────────────────────────────────────────────────────

@router.post("/registrar")
async def registrar(body: dict):
    """Registra uma tramitação no log interno."""
    registro = registrar_tramitacao(body)
    return {"sucesso": True, "registro": registro}


@router.get("/diario")
async def relatorio_diario(data: str = None):
    """Gera planilha Excel do dia."""
    hoje = data or date.today().isoformat()
    registros = [r for r in _carregar_registros() if r.get("data_recebimento", "").startswith(hoje[:10])]

    nome_arquivo = f"relatorio_diario_{hoje}.xlsx"
    caminho = DADOS_DIR / nome_arquivo
    _gerar_excel(registros, f"Relatório Diário de Manifestações — {hoje}", caminho)

    return FileResponse(
        path=str(caminho),
        filename=nome_arquivo,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )


@router.get("/mensal")
async def relatorio_mensal(ano: int = None, mes: int = None):
    """Gera planilha Excel do mês."""
    hoje = date.today()
    ano = ano or hoje.year
    mes = mes or hoje.month
    prefixo = f"{ano}-{str(mes).zfill(2)}"

    registros = [r for r in _carregar_registros() if r.get("data_recebimento", "").startswith(prefixo)]

    nome_arquivo = f"relatorio_mensal_{prefixo}.xlsx"
    caminho = DADOS_DIR / nome_arquivo
    mes_nome = ["Janeiro","Fevereiro","Março","Abril","Maio","Junho",
                "Julho","Agosto","Setembro","Outubro","Novembro","Dezembro"][mes - 1]
    _gerar_excel(registros, f"Relatório Mensal de Manifestações — {mes_nome}/{ano}", caminho)

    return FileResponse(
        path=str(caminho),
        filename=nome_arquivo,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )


@router.get("/dados")
async def listar_dados(limite: int = 100, pagina: int = 1):
    """Retorna registros para o dashboard."""
    todos = _carregar_registros()
    todos.reverse()
    inicio = (pagina - 1) * limite
    return {
        "total": len(todos),
        "pagina": pagina,
        "registros": todos[inicio:inicio + limite],
    }


@router.get("/resumo")
async def resumo():
    """Resumo estatístico para o dashboard."""
    todos = _carregar_registros()
    hoje = date.today().isoformat()
    mes_atual = hoje[:7]

    return {
        "total_geral": len(todos),
        "total_hoje": sum(1 for r in todos if r.get("data_recebimento", "").startswith(hoje)),
        "total_mes": sum(1 for r in todos if r.get("data_recebimento", "").startswith(mes_atual)),
        "respondidas": sum(1 for r in todos if r.get("data_resposta")),
        "pendentes": sum(1 for r in todos if not r.get("data_resposta")),
        "por_tipo": _agrupar(todos, "tipo_manifestacao"),
        "por_orgao": _agrupar(todos, "orgao_origem"),
    }


def _agrupar(registros: list, campo: str) -> dict:
    resultado = {}
    for r in registros:
        chave = r.get(campo, "Não informado") or "Não informado"
        resultado[chave] = resultado.get(chave, 0) + 1
    return dict(sorted(resultado.items(), key=lambda x: x[1], reverse=True)[:10])
