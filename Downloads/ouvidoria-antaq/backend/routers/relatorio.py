"""
Router: Relatório — planilhas Excel diárias e mensais
"""
from fastapi import APIRouter
from fastapi.responses import FileResponse
from datetime import datetime, date
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import json
from pathlib import Path
from config import config

router = APIRouter()

DADOS_DIR = Path(config.DADOS_DIR)
DADOS_DIR.mkdir(exist_ok=True)
LOG_FILE  = DADOS_DIR / "registro_tramitacoes.json"

AZUL_GOV   = "1C3F6E"
AZUL_CLARO = "D6E4F0"
CINZA      = "F2F2F2"

def _lado(): return Side(style="thin", color="CCCCCC")
def _borda(): b = _lado(); return Border(left=b, right=b, top=b, bottom=b)

def _cabecalho(cell, cor=AZUL_GOV):
    cell.font      = Font(bold=True, color="FFFFFF", size=10)
    cell.fill      = PatternFill("solid", fgColor=cor)
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    cell.border    = _borda()

def _dado(cell, cor=None):
    cell.alignment = Alignment(vertical="center", wrap_text=True)
    cell.border    = _borda()
    if cor: cell.fill = PatternFill("solid", fgColor=cor)

def _registros():
    return json.loads(LOG_FILE.read_text("utf-8")) if LOG_FILE.exists() else []

def _gerar_excel(registros: list, titulo: str, caminho: Path) -> Path:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Manifestações"

    ws.merge_cells("A1:K1")
    c = ws["A1"]
    c.value     = titulo
    c.font      = Font(bold=True, size=13, color="FFFFFF")
    c.fill      = PatternFill("solid", fgColor=AZUL_GOV)
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 28

    ws.merge_cells("A2:K2")
    c2 = ws["A2"]
    c2.value     = f"Gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M')} | {config.ORGAO_NOME}"
    c2.font      = Font(italic=True, size=9, color="555555")
    c2.alignment = Alignment(horizontal="right")
    ws.row_dimensions[2].height = 16

    colunas = [
        ("Protocolo", 18), ("Tipo", 20), ("Órgão Origem", 25),
        ("Data Recebimento", 16), ("Prazo Resposta", 16), ("Data Resposta", 16),
        ("Responsável", 20), ("Situação", 15), ("Unidade Atual", 25),
        ("Nº SEI", 18), ("Observação", 30),
    ]
    for col, (nome, larg) in enumerate(colunas, 1):
        cell = ws.cell(row=3, column=col, value=nome)
        _cabecalho(cell)
        ws.column_dimensions[get_column_letter(col)].width = larg
    ws.row_dimensions[3].height = 22

    for row_idx, reg in enumerate(registros, 4):
        cor = CINZA if row_idx % 2 == 0 else None
        valores = [
            reg.get("protocolo"), reg.get("tipo_manifestacao"), reg.get("orgao_origem"),
            reg.get("data_recebimento"), reg.get("data_prazo"), reg.get("data_resposta"),
            reg.get("responsavel"), reg.get("situacao"), reg.get("orgao_atual"),
            reg.get("numero_sei"), reg.get("observacao"),
        ]
        for col, valor in enumerate(valores, 1):
            _dado(ws.cell(row=row_idx, column=col, value=valor), cor)
        ws.row_dimensions[row_idx].height = 18

    linha_total = len(registros) + 4
    ws.merge_cells(f"A{linha_total}:K{linha_total}")
    ct = ws[f"A{linha_total}"]
    ct.value     = f"Total de registros: {len(registros)}"
    ct.font      = Font(bold=True, size=10)
    ct.fill      = PatternFill("solid", fgColor=AZUL_CLARO)
    ct.alignment = Alignment(horizontal="right", vertical="center")
    ws.row_dimensions[linha_total].height = 20

    ws.freeze_panes = "A4"
    ws.auto_filter.ref = f"A3:K{max(linha_total - 1, 3)}"
    wb.save(caminho)
    return caminho


@router.post("/registrar")
async def registrar(body: dict):
    registros = _registros()
    body["id_registro"]   = len(registros) + 1
    body["registrado_em"] = datetime.now().isoformat()
    registros.append(body)
    LOG_FILE.write_text(json.dumps(registros, ensure_ascii=False, indent=2), "utf-8")
    return {"sucesso": True, "registro": body}


@router.get("/diario")
async def relatorio_diario(data: str = None):
    hoje = data or date.today().isoformat()
    regs = [r for r in _registros() if r.get("data_recebimento", "").startswith(hoje[:10])]
    nome = f"relatorio_diario_{hoje}.xlsx"
    path = DADOS_DIR / nome
    _gerar_excel(regs, f"Relatório Diário de Manifestações — {hoje}", path)
    return FileResponse(str(path), filename=nome,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


@router.get("/mensal")
async def relatorio_mensal(ano: int = None, mes: int = None):
    hoje = date.today()
    ano  = ano or hoje.year
    mes  = mes or hoje.month
    pref = f"{ano}-{str(mes).zfill(2)}"
    regs = [r for r in _registros() if r.get("data_recebimento", "").startswith(pref)]
    nome = f"relatorio_mensal_{pref}.xlsx"
    path = DADOS_DIR / nome
    mes_nome = ["Janeiro","Fevereiro","Março","Abril","Maio","Junho",
                "Julho","Agosto","Setembro","Outubro","Novembro","Dezembro"][mes - 1]
    _gerar_excel(regs, f"Relatório Mensal — {mes_nome}/{ano}", path)
    return FileResponse(str(path), filename=nome,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


@router.get("/dados")
async def listar_dados(limite: int = 100, pagina: int = 1):
    todos = list(reversed(_registros()))
    ini   = (pagina - 1) * limite
    return {"total": len(todos), "pagina": pagina, "registros": todos[ini:ini + limite]}


@router.get("/resumo")
async def resumo():
    todos   = _registros()
    hoje    = date.today().isoformat()
    mes_atual = hoje[:7]
    return {
        "total_geral":  len(todos),
        "total_hoje":   sum(1 for r in todos if r.get("data_recebimento","").startswith(hoje)),
        "total_mes":    sum(1 for r in todos if r.get("data_recebimento","").startswith(mes_atual)),
        "respondidas":  sum(1 for r in todos if r.get("data_resposta")),
        "pendentes":    sum(1 for r in todos if not r.get("data_resposta")),
    }
