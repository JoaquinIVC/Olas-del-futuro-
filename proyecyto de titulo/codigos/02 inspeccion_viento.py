import pandas as pd
from pathlib import Path

CARPETA_VIENTO = Path("viento_offshore")

archivos = list(CARPETA_VIENTO.glob("*.csv"))

print(f"Se encontraron {len(archivos)} archivos.\n")

for archivo in archivos:

    print("=" * 80)
    print("ARCHIVO:", archivo.name)

    muestra = pd.read_csv(archivo, nrows=5)

    print("\nColumnas:")
    print(muestra.columns.tolist())

    print("\nMuestra:")
    print(muestra)

    print("\nTipos:")
    print(muestra.dtypes)

    print()