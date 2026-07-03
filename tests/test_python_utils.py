"""Pruebas unitarias del paquete python_utils."""
from python_utils import (
    detectar_no_ascii,
    normalizar_texto,
    numero_a_letras,
    validar_placa,
)
from python_utils.validador_placas import TipoPlaca


# ---------- numero_a_letras ----------
def test_numero_entero():
    assert numero_a_letras(1500) == "MIL QUINIENTOS"


def test_numero_con_sufijo():
    assert numero_a_letras(1500, sufijo="PESOS") == "MIL QUINIENTOS PESOS"


def test_numero_cero_se_conserva():
    assert numero_a_letras(0) == 0


def test_numero_none_se_conserva():
    assert numero_a_letras(None) is None


# ---------- validar_placa ----------
def test_placa_automovil():
    r = validar_placa("ABC123")
    assert r.valida and r.tipo == TipoPlaca.AUTOMOVIL


def test_placa_motocarro():
    assert validar_placa("123ABC").tipo == TipoPlaca.MOTOCARRO


def test_placa_normaliza_minusculas_y_espacios():
    r = validar_placa(" abc123 ")
    assert r.valida and r.placa == "ABC123"


def test_placa_invalida():
    assert not validar_placa("XX-999-YY").valida


# ---------- normalizar_texto ----------
def test_normaliza_tildes_y_enie():
    assert normalizar_texto("Canción Ñandú") == "Cancion Nandu"


def test_normaliza_guion_tipografico():
    assert normalizar_texto("2024–2025") == "2024-2025"


def test_detectar_no_ascii():
    encontrados = detectar_no_ascii("aá")
    assert len(encontrados) == 1 and encontrados[0][1] == "á"
