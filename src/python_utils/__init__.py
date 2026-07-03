"""
python-utils — Colección de utilidades para procesamiento de datos y texto.

Módulos:
- numero_a_letras : convierte números a su representación en letras (español).
- validador_placas: valida y clasifica placas vehiculares (formatos colombianos).
- normalizador_texto: normaliza texto a ASCII (quita tildes/diacríticos).
- txt_a_excel     : convierte archivos .txt a .xlsx con detección de formato.
"""
from .numero_a_letras import numero_a_letras
from .validador_placas import validar_placa, TipoPlaca
from .normalizador_texto import normalizar_texto, detectar_no_ascii

__all__ = [
    "numero_a_letras",
    "validar_placa",
    "TipoPlaca",
    "normalizar_texto",
    "detectar_no_ascii",
]
__version__ = "1.0.0"
