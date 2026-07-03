"""
Convierte archivos .txt a .xlsx con detección automática de codificación,
separador y estructura (tabla, clave-valor o texto libre). Aplica estilos con
openpyxl y divide en varias hojas si excede el límite de filas de Excel.

Uso por línea de comandos:
    python -m python_utils.txt_a_excel ./carpeta_con_txts
    python -m python_utils.txt_a_excel archivo.txt --salida ./resultados
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

import chardet
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

EXCEL_MAX_ROWS = 1_048_575

HEADER_FILL = PatternFill("solid", start_color="2F5496", end_color="2F5496")
HEADER_FONT = Font(name="Arial", bold=True, color="FFFFFF", size=11)
DATA_FONT = Font(name="Arial", size=10)
ALT_FILL = PatternFill("solid", start_color="DCE6F1", end_color="DCE6F1")
NO_FILL = PatternFill()
THIN = Side(style="thin", color="B8CCE4")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
LEFT = Alignment(horizontal="left", vertical="center", wrap_text=True)
NOTE_FONT = Font(name="Arial", italic=True, color="595959", size=9)

_ILLEGAL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
_FORMULA = {"=", "+", "-", "@"}


def _clean(val):
    """Limpia caracteres ilegales para XML y evita fórmulas accidentales."""
    if not isinstance(val, str):
        return val
    val = _ILLEGAL.sub("", val).strip()
    if val and val[0] in _FORMULA:
        val = "'" + val
    return val


def detectar_encoding(path: Path) -> str:
    raw = path.read_bytes()
    enc = (chardet.detect(raw[:50_000]).get("encoding") or "utf-8").upper()
    if enc in ("ASCII", "UTF-8-SIG"):
        return "utf-8-sig"
    if "1252" in enc or enc == "WINDOWS-1252":
        return "cp1252"
    if "ISO-8859" in enc or "LATIN" in enc:
        return "latin-1"
    return enc.lower()


def detectar_separador(lineas: list[str]) -> str:
    """Elige el separador que produce columnas más consistentes."""
    candidatos = ["\t", ";", ",", "|"]
    muestra = [l for l in lineas if l.strip()][:30]
    if not muestra:
        return "\t"
    mejor_sep, mejor_score = "\t", -1
    for sep in candidatos:
        counts = [line.count(sep) for line in muestra]
        if max(counts) == 0:
            continue
        moda = Counter(counts).most_common(1)[0][0]
        consistencia = sum(1 for c in counts if c == moda) / len(counts)
        score = moda * consistencia
        if score > mejor_score and moda >= 1:
            mejor_score, mejor_sep = score, sep
    if mejor_score < 1:
        tokens = [len(l.split()) for l in muestra if l.strip()]
        if tokens:
            mc = Counter(tokens).most_common(1)[0][0]
            if mc >= 2 and sum(1 for c in tokens if c == mc) / len(tokens) >= 0.75:
                return " "
    return mejor_sep


def parsear_txt(path: Path) -> dict:
    """Lee el archivo y devuelve {"columns", "rows", "kind"}."""
    enc = detectar_encoding(path)
    text = path.read_text(encoding=enc, errors="replace")
    lineas = [l.rstrip("\r\n") for l in text.splitlines()]
    no_vacias = [l for l in lineas if l.strip()]
    if not no_vacias:
        return {"columns": ["Contenido"], "rows": [], "kind": "vacío"}

    sep = detectar_separador(no_vacias)
    tabla = [l.split() if sep == " " else l.split(sep) for l in no_vacias]

    if len(tabla) >= 2:
        first = tabla[0]
        es_encabezado = all(
            not re.match(r"^-?\d+(\.\d+)?$", c.strip()) for c in first if c.strip()
        )
        if es_encabezado:
            columns = [c.strip() or f"Col{i+1}" for i, c in enumerate(first)]
            rows = tabla[1:]
        else:
            columns = [f"Columna {i+1}" for i in range(len(first))]
            rows = tabla
        n = len(columns)
        rows = [r + [""] * (n - len(r)) if len(r) < n else r[:n] for r in rows]
        return {"columns": columns, "rows": rows, "kind": f"tabla (sep={sep!r})"}

    kv = []
    for l in no_vacias:
        m = re.match(r"^([^:=]{1,60})[:\=]\s*(.*)$", l)
        if m:
            kv.append([m.group(1).strip(), m.group(2).strip()])
    if len(kv) / max(len(no_vacias), 1) >= 0.5:
        return {"columns": ["Campo", "Valor"], "rows": kv, "kind": "clave-valor"}

    return {"columns": ["#", "Línea"],
            "rows": [[str(i + 1), l] for i, l in enumerate(no_vacias)],
            "kind": "texto libre"}


def _anchos(df: pd.DataFrame, muestra: int = 300) -> dict:
    anchos = {}
    for col in df.columns:
        mx = len(str(col))
        for val in df[col].iloc[:muestra].astype(str):
            mx = max(mx, len(val))
        anchos[col] = min(mx + 4, 60)
    return anchos


def _estilar(ws, n_cols, n_rows, anchos, kind, hoja, total_hojas, total_rows):
    for c in range(1, n_cols + 1):
        cell = ws.cell(row=1, column=c)
        cell.font, cell.fill = HEADER_FONT, HEADER_FILL
        cell.alignment, cell.border = CENTER, BORDER
    ws.row_dimensions[1].height = 22
    for c in range(1, n_cols + 1):
        for r in range(2, n_rows + 2):
            cell = ws.cell(row=r, column=c)
            cell.value = _clean(str(cell.value) if cell.value is not None else "")
            cell.font, cell.alignment, cell.border = DATA_FONT, LEFT, BORDER
            cell.fill = ALT_FILL if r % 2 == 0 else NO_FILL
    for i, col in enumerate(anchos, start=1):
        ws.column_dimensions[get_column_letter(i)].width = anchos[col]
    ws.freeze_panes = "A2"
    pag = f"  |  Hoja {hoja}/{total_hojas}" if total_hojas > 1 else ""
    nota = ws.cell(row=n_rows + 3, column=1,
                   value=f"Estructura: {kind}  |  {n_rows:,} filas  |  Total: {total_rows:,}{pag}")
    nota.font = NOTE_FONT
    if n_cols > 1:
        ws.merge_cells(start_row=n_rows + 3, start_column=1,
                       end_row=n_rows + 3, end_column=n_cols)


def crear_excel(data: dict, titulo: str, ruta_salida: Path) -> int:
    columns = [_clean(str(c)) for c in data["columns"]]
    rows = [[_clean(str(cell)) for cell in row] for row in data["rows"]]
    kind, total_rows, n_cols = data.get("kind", ""), len(rows), len(columns)

    chunks = [rows[i:i + EXCEL_MAX_ROWS] for i in range(0, max(total_rows, 1), EXCEL_MAX_ROWS)]
    total_hojas = len(chunks)

    nombres = []
    with pd.ExcelWriter(ruta_salida, engine="openpyxl") as writer:
        for num, chunk in enumerate(chunks, 1):
            df = pd.DataFrame(chunk, columns=columns)
            name = titulo[:31] if num == 1 else f"{titulo[:26]} ({num})"
            df.to_excel(writer, sheet_name=name, index=False)
            nombres.append((name, len(chunk)))

    wb = load_workbook(ruta_salida)
    anchos = _anchos(pd.DataFrame(rows[:300], columns=columns))
    for num, (name, chunk_len) in enumerate(nombres, 1):
        _estilar(wb[name], n_cols, chunk_len, anchos, kind, num, total_hojas, total_rows)
    wb.save(ruta_salida)
    return total_hojas


def convertir_carpeta(carpeta: Path, salida: Path | None = None) -> list[Path]:
    """Convierte todos los .txt de una carpeta (o un archivo suelto) a .xlsx."""
    if carpeta.is_file():
        archivos, base = [carpeta], carpeta.parent
    else:
        archivos, base = sorted(carpeta.glob("*.[tT][xX][tT]")), carpeta
    salida = salida or (base / "excel_output")
    salida.mkdir(parents=True, exist_ok=True)

    generados = []
    for txt in archivos:
        data = parsear_txt(txt)
        if not data["rows"]:
            print(f"  (saltado, vacío) {txt.name}")
            continue
        destino = salida / (txt.stem + ".xlsx")
        crear_excel(data, txt.stem, destino)
        generados.append(destino)
        print(f"  {txt.name} -> {destino.name}  ({len(data['rows']):,} filas, {data['kind']})")
    return generados


def _main() -> None:
    parser = argparse.ArgumentParser(description="Convierte archivos .txt a .xlsx.")
    parser.add_argument("ruta", help="Carpeta con .txt o un archivo .txt.")
    parser.add_argument("--salida", default=None, help="Carpeta de salida.")
    args = parser.parse_args()
    ruta = Path(args.ruta)
    if not ruta.exists():
        print(f"Ruta no encontrada: {ruta}", file=sys.stderr)
        sys.exit(1)
    generados = convertir_carpeta(ruta, Path(args.salida) if args.salida else None)
    print(f"\n{len(generados)} archivo(s) generado(s).")


if __name__ == "__main__":
    _main()
