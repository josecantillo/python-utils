"""
Convierte valores numéricos a su representación en letras (español).

Uso como librería:
    >>> from python_utils import numero_a_letras
    >>> numero_a_letras(1500)
    'MIL QUINIENTOS'
    >>> numero_a_letras(1500, sufijo="PESOS")
    'MIL QUINIENTOS PESOS'

Uso por línea de comandos:
    python -m python_utils.numero_a_letras 1500 --sufijo PESOS
"""
from __future__ import annotations

import argparse

from num2words import num2words


def numero_a_letras(valor, sufijo: str = "", idioma: str = "es"):
    """Devuelve el número escrito en letras (mayúsculas).

    Args:
        valor: número (int o float). Si es None o 0 se devuelve tal cual.
        sufijo: texto opcional a añadir al final (p. ej. "PESOS", "DÓLARES").
        idioma: código de idioma soportado por num2words (por defecto "es").

    Returns:
        str en mayúsculas, o el valor original si no se puede convertir.
    """
    if valor is None or valor == 0:
        return valor
    try:
        letras = num2words(valor, lang=idioma).replace("coma", "con")
        texto = letras.upper()
        return f"{texto} {sufijo}".strip() if sufijo else texto
    except (TypeError, OverflowError):
        return valor


def _main() -> None:
    parser = argparse.ArgumentParser(description="Convierte un número a letras.")
    parser.add_argument("valor", type=float, help="Número a convertir.")
    parser.add_argument("--sufijo", default="", help="Sufijo opcional (ej. PESOS).")
    parser.add_argument("--idioma", default="es", help="Idioma (por defecto es).")
    args = parser.parse_args()
    # Convertir a int si es entero exacto para evitar 'coma cero'
    valor = int(args.valor) if args.valor == int(args.valor) else args.valor
    print(numero_a_letras(valor, sufijo=args.sufijo, idioma=args.idioma))


if __name__ == "__main__":
    _main()
