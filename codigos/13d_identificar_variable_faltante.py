import pandas as pd
from pathlib import Path

# Rutas
BASE = Path(__file__).resolve().parent.parent
ARCHIVO = BASE / "data" / "processed" / "valparaiso_maestro.parquet"

# Cargar base original
df = pd.read_parquet(ARCHIVO)
df["fecha"] = pd.to_datetime(df["fecha"])

# Instantes detectados como faltantes
CASOS = [
    ("Access1.0", "Historical", "1995-09-22 15:00:00"),
    ("CMCC-CM", "Historical", "1993-08-24 03:00:00"),
    ("CMCC-CM", "Mid RCP8.5", "2030-08-21 21:00:00"),
    ("EC-EARTH", "Historical", "1985-06-30 06:00:00"),
    ("EC-EARTH", "Mid RCP8.5", "2042-08-29 15:00:00"),
    ("MIROC5", "Historical", "1990-07-11 18:00:00"),
    ("MIROC5", "Mid RCP8.5", "2043-05-03 06:00:00"),
    ("MRI-CGCM3", "Historical", "1989-10-03 12:00:00"),
    ("MRI-CGCM3", "Mid RCP8.5", "2031-08-02 06:00:00")
]

VARIABLES = [
    "Hm0 [m]",
    "Tpeak [s]",
    "PWD [ N]",
    "MWD [ N]",
    "Tz [s]",
    "Tm10 [s]",
    "Tm01 [s]",
    "windspeed",
    "winddir"
]

print("\nREVISIÓN DE LOS 9 REGISTROS FALTANTES")

for modelo, escenario, fecha in CASOS:

    fecha = pd.Timestamp(fecha)

    fila = df[
        (df["modelo"] == modelo) &
        (df["escenario"] == escenario) &
        (df["fecha"] == fecha)
    ]

    print(f"\n{modelo} - {escenario} - {fecha}")

    if fila.empty:
        print("La fila NO existe en valparaiso_maestro.parquet")
        continue

    print("La fila existe.")

    for variable in VARIABLES:
        valor = fila.iloc[0][variable]

        if pd.isna(valor):
            print(f"  {variable}: FALTANTE (NaN)")
        else:
            print(f"  {variable}: {valor}")

print("\nREVISIÓN FINALIZADA")