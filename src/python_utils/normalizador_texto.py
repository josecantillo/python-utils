"""
Normaliza texto a ASCII: quita tildes y diacríticos, convierte 'ñ' -> 'n',
y reemplaza guiones tipográficos. Útil para generar claves, nombres de archivo
o comparar cadenas sin importar acentos.

Uso como librería:
    >>> from python_utils import normalizar_texto
    >>> normalizar_texto("Canción de Añoranza – 2024")
    'Cancion de Anoranza - 2024'

Uso por línea de comandos:
    echo "árbol ñandú" | python -m python_utils.normalizador_texto
    python -m python_utils.normalizador_texto --archivo entrada.txt --salida limpio.txt
"""
from __future__ import annotations

import argparse
import sys
import unicodedata


def detectar_no_ascii(texto: str):
    """Devuelve una lista de (posición, carácter, codepoint, nombre_unicode)
    para cada carácter fuera del rango ASCII."""
    encontrados = []
    for i, c in enumerate(texto):
        if ord(c) > 127:
            nombre = unicodedata.name(c, "DESCONOCIDO")
            encontrados.append((i, c, ord(c), nombre))
    return encontrados


def normalizar_texto(texto: str) -> str:
    """Convierte el texto a ASCII puro conservando la legibilidad."""
    normalizado = unicodedata.normalize("NFD", texto)
    ascii_txt = "".join(c for c in normalizado if unicodedata.category(c) != "Mn")
    ascii_txt = ascii_txt.replace("ñ", "n").replace("Ñ", "N")
    ascii_txt = ascii_txt.replace("–", "-").replace("—", "-")
    return ascii_txt


def _main() -> None:
    parser = argparse.ArgumentParser(description="Normaliza texto a ASCII.")
    parser.add_argument("--archivo", help="Archivo de entrada (si se omite, lee de stdin).")
    parser.add_argument("--salida", help="Archivo de salida (si se omite, escribe a stdout).")
    parser.add_argument("--reporte", action="store_true",
                        help="Muestra los caracteres no-ASCII detectados.")
    args = parser.parse_args()

    if args.archivo:
        with open(args.archivo, encoding="utf-8") as f:
            texto = f.read()
    else:
        texto = sys.stdin.read()

    if args.reporte:
        for idx, char, code, name in detectar_no_ascii(texto):
            print(f"pos {idx}: '{char}' (U+{code:04X}, {name})", file=sys.stderr)

    limpio = normalizar_texto(texto)
    if args.salida:
        with open(args.salida, "w", encoding="utf-8") as f:
            f.write(limpio)
        print(f"Texto normalizado guardado en: {args.salida}", file=sys.stderr)
    else:
        sys.stdout.write(limpio)


if __name__ == "__main__":
    _main()
