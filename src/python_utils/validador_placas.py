"""
Valida y clasifica placas vehiculares según los formatos usados en Colombia.

Formatos soportados:
- Automóvil:            AAA123   (3 letras + 3 dígitos)
- Motocicleta:          AAA12B   (3 letras + 2 dígitos + letra opcional)
- Motocarro:            123AAA   (3 dígitos + 3 letras)
- Formato antiguo:      AB1C23   (2 letras + dígito + letra + 2 dígitos)

Uso como librería:
    >>> from python_utils import validar_placa
    >>> validar_placa("ABC123")
    ResultadoPlaca(placa='ABC123', tipo=<TipoPlaca.AUTOMOVIL>, valida=True)

Uso por línea de comandos (validación por lote desde un archivo):
    python -m python_utils.validador_placas entrada.xlsx --columna PLACA --salida salida.xlsx
"""
from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from enum import Enum


class TipoPlaca(str, Enum):
    AUTOMOVIL = "Automóvil"
    MOTOCICLETA = "Motocicleta"
    MOTOCARRO = "Motocarro"
    ANTIGUO = "Motocicleta (formato antiguo)"
    DESCONOCIDO = "Desconocido"


_PATRONES = [
    (re.compile(r"^[A-Z]{3}\d{3}$"), TipoPlaca.AUTOMOVIL),
    (re.compile(r"^[A-Z]{3}\d{2}[A-H]?$"), TipoPlaca.MOTOCICLETA),
    (re.compile(r"^\d{3}[A-Z]{3}$"), TipoPlaca.MOTOCARRO),
    (re.compile(r"^[A-Z]{2}\d[A-Z]\d{2}$"), TipoPlaca.ANTIGUO),
]


@dataclass
class ResultadoPlaca:
    placa: str
    tipo: TipoPlaca
    valida: bool


def validar_placa(placa) -> ResultadoPlaca:
    """Valida una placa y determina su tipo.

    La comparación es insensible a mayúsculas y espacios.
    """
    if not isinstance(placa, str):
        return ResultadoPlaca(placa=str(placa), tipo=TipoPlaca.DESCONOCIDO, valida=False)
    normal = placa.strip().upper().replace(" ", "").replace("-", "")
    for patron, tipo in _PATRONES:
        if patron.match(normal):
            return ResultadoPlaca(placa=normal, tipo=tipo, valida=True)
    return ResultadoPlaca(placa=normal, tipo=TipoPlaca.DESCONOCIDO, valida=False)


def validar_lote(ruta_entrada: str, columna: str = "PLACA", ruta_salida: str | None = None):
    """Valida todas las placas de una columna en un archivo Excel/CSV.

    Devuelve un DataFrame con columnas [placa, tipo, valida]. Si se indica
    ruta_salida, además lo guarda en Excel.
    """
    import pandas as pd  # import perezoso: solo si se usa el modo por lote

    if ruta_entrada.lower().endswith(".csv"):
        df = pd.read_csv(ruta_entrada)
    else:
        df = pd.read_excel(ruta_entrada)

    if columna not in df.columns:
        raise ValueError(f"El archivo no contiene la columna '{columna}'. "
                         f"Columnas disponibles: {list(df.columns)}")

    filas = [validar_placa(v) for v in df[columna]]
    salida = pd.DataFrame(
        {"placa": [r.placa for r in filas],
         "tipo": [r.tipo.value for r in filas],
         "valida": [r.valida for r in filas]}
    )
    if ruta_salida:
        salida.to_excel(ruta_salida, index=False)
        print(f"Resultado guardado en: {ruta_salida}")
    return salida


def _main() -> None:
    parser = argparse.ArgumentParser(description="Valida placas vehiculares.")
    parser.add_argument("entrada", help="Placa individual, o ruta a un .xlsx/.csv.")
    parser.add_argument("--columna", default="PLACA", help="Columna con placas (modo lote).")
    parser.add_argument("--salida", default=None, help="Ruta de salida .xlsx (modo lote).")
    args = parser.parse_args()

    if args.entrada.lower().endswith((".xlsx", ".xls", ".csv")):
        df = validar_lote(args.entrada, args.columna, args.salida)
        print(df.to_string(index=False))
    else:
        r = validar_placa(args.entrada)
        estado = "válida" if r.valida else "inválida"
        print(f"{r.placa}: {r.tipo.value} ({estado})")


if __name__ == "__main__":
    _main()
