# 🧰 python-utils

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![Tests](https://img.shields.io/badge/tests-pytest-orange)
![Status](https://img.shields.io/badge/status-stable-brightgreen)

Colección de utilidades pequeñas y reutilizables en Python para el procesamiento de datos tabulares y texto. Nacieron de tareas repetitivas del día a día y se empaquetaron como un mini-paquete con API limpia, CLI y pruebas.

## ✨ Módulos

| Módulo | Qué hace |
|---|---|
| `numero_a_letras` | Convierte números a su representación en letras en español (con sufijo de moneda opcional). |
| `validador_placas` | Valida y clasifica placas vehiculares (formatos colombianos) de forma individual o por lote. |
| `normalizador_texto` | Normaliza texto a ASCII: quita tildes/diacríticos, `ñ→n`, guiones tipográficos. |
| `txt_a_excel` | Convierte archivos `.txt` a `.xlsx` detectando codificación, separador y estructura. |

## 📦 Instalación

```bash
git clone https://github.com/josecantillo/python-utils.git
cd python-utils
python -m venv .venv
.venv\Scripts\activate        # Windows  (Linux/Mac: source .venv/bin/activate)
pip install -r requirements.txt
pip install -e .              # instala el paquete en modo editable
```

## 🚀 Uso

### Como librería

```python
from python_utils import numero_a_letras, validar_placa, normalizar_texto

numero_a_letras(1_500_000, sufijo="PESOS")   # 'UN MILLÓN QUINIENTOS MIL PESOS'
validar_placa("ABC123").tipo.value            # 'Automóvil'
normalizar_texto("Canción Ñandú – 2024")      # 'Cancion Nandu - 2024'
```

### Como línea de comandos

```bash
# Número a letras
python -m python_utils.numero_a_letras 1500000 --sufijo PESOS

# Validar una placa o un archivo completo
python -m python_utils.validador_placas ABC123
python -m python_utils.validador_placas data/ejemplo/placas.xlsx --columna PLACA --salida resultado.xlsx

# Normalizar texto de un archivo
python -m python_utils.normalizador_texto --archivo entrada.txt --salida limpio.txt

# Convertir TXT a Excel
python -m python_utils.txt_a_excel examples/ejemplo_ventas.txt --salida ./salida
```

## 📊 Ejemplo de salida

`validador_placas` sobre el dataset de ejemplo:

```
  placa      tipo               valida
  ABC123     Automóvil          True
  XYZ45G     Motocicleta        True
  7HJ2K      Desconocido        False
```

## 🧪 Datos de ejemplo

Los datos en `data/ejemplo/` son **100 % sintéticos** (generados con semilla fija, sin ningún dato real). Para regenerarlos:

```bash
python examples/generar_placas_ejemplo.py --n 30
```

## ✅ Pruebas

```bash
pip install pytest
pytest -q
```

## 🗂️ Estructura

```
python-utils/
├── src/python_utils/
│   ├── numero_a_letras.py
│   ├── validador_placas.py
│   ├── normalizador_texto.py
│   └── txt_a_excel.py
├── examples/
│   ├── ejemplo_ventas.txt
│   └── generar_placas_ejemplo.py
├── tests/
│   └── test_python_utils.py
├── pyproject.toml
├── requirements.txt
└── LICENSE
```

## 📄 Licencia

[MIT](LICENSE) © 2026 José Cantillo
