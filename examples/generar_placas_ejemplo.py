"""
Genera un dataset SINTÉTICO de placas (válidas e inválidas) para probar
`validador_placas`. No usa ningún dato real: todo es aleatorio.

    python examples/generar_placas_ejemplo.py           # crea data/ejemplo/placas.xlsx
    python examples/generar_placas_ejemplo.py --n 50
"""
import argparse
import random
import string
from pathlib import Path

import pandas as pd

random.seed(42)  # reproducible


def placa_automovil() -> str:
    return "".join(random.choices(string.ascii_uppercase, k=3)) + \
           "".join(random.choices(string.digits, k=3))


def placa_moto() -> str:
    base = "".join(random.choices(string.ascii_uppercase, k=3)) + \
           "".join(random.choices(string.digits, k=2))
    return base + (random.choice("ABCDEFGH") if random.random() < 0.5 else "")


def placa_invalida() -> str:
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=random.randint(4, 7)))


def main(n: int) -> None:
    generadores = [placa_automovil, placa_moto, placa_invalida]
    placas = [random.choice(generadores)() for _ in range(n)]
    df = pd.DataFrame({"PLACA": placas})

    destino = Path(__file__).parent.parent / "data" / "ejemplo"
    destino.mkdir(parents=True, exist_ok=True)
    ruta = destino / "placas.xlsx"
    df.to_excel(ruta, index=False)
    print(f"Generadas {n} placas sintéticas en: {ruta}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=30)
    main(p.parse_args().n)
