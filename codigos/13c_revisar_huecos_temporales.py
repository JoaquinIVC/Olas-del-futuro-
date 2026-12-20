import pandas as pd
from pathlib import Path

# Rutas
BASE = Path(__file__).resolve().parent.parent
ARCHIVO = BASE / "data" / "processed" / "database_oleaje_viento_valparaiso.csv"

# Cargar
df = pd.read_csv(ARCHIVO, parse_dates=["fecha"])

periodos = {
    "Historical": ("1985-01-01 00:00:00", "2004-12-31 21:00:00"),
    "Mid RCP8.5": ("2026-01-01 00:00:00", "2045-12-31 21:00:00"),
    "End RCP8.5": ("2081-01-01 00:00:00", "2100-12-31 21:00:00")
}

modelos = sorted(df["modelo"].unique())

print("\nREVISIÓN DE HUECOS TEMPORALES")

for modelo in modelos:
    for escenario, (inicio, fin) in periodos.items():

        esperado = pd.date_range(
            start=inicio,
            end=fin,
            freq="3h"
        )

        fechas = df.loc[
            (df["modelo"] == modelo) &
            (df["escenario"] == escenario),
            "fecha"
        ]

        faltantes = esperado.difference(fechas)

        print(f"\n{modelo} - {escenario}")
        print(f"Esperados: {len(esperado):,}")
        print(f"Existentes: {len(fechas):,}")
        print(f"Faltantes: {len(faltantes)}")

        if len(faltantes) > 0:
            for fecha in faltantes:
                print("  ->", fecha)

print("\nREVISIÓN FINALIZADA")