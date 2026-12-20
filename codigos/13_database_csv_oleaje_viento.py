import pandas as pd
from pathlib import Path

# Rutas
BASE = Path(__file__).resolve().parent.parent
ARCHIVO = BASE / "data" / "processed" / "valparaiso_maestro.parquet"
SALIDA = BASE / "data" / "processed" / "database_oleaje_viento_valparaiso.csv"

# Variables que queremos en la base final
OLEAJE = [
    "Hm0 [m]",
    "Tpeak [s]",
    "PWD [ N]",
    "MWD [ N]",
    "Tz [s]",
    "Tm10 [s]",
    "Tm01 [s]"
]

VIENTO = [
    "windspeed",
    "winddir"
]

# 1. Cargar base procesada
df = pd.read_parquet(ARCHIVO)

print("\nCREACIÓN DATABASE OLEAJE + VIENTO")
print(f"Registros originales: {len(df):,}")

# 2. Revisar qué variables están disponibles
print("\nColumnas disponibles:")
print(df.columns.tolist())

faltantes = [c for c in OLEAJE + VIENTO if c not in df.columns]

if faltantes:
    print("\nATENCIÓN: faltan estas columnas:")
    for c in faltantes:
        print("-", c)
    raise SystemExit("\nNo se creó el CSV. Hay que recuperar estas variables desde los archivos originales.")

# 3. Preparar tiempo
df["fecha"] = pd.to_datetime(df["fecha"])

df["Ano"] = df["fecha"].dt.year
df["Mes"] = df["fecha"].dt.month
df["Dia"] = df["fecha"].dt.day
df["Hora"] = df["fecha"].dt.hour
df["Minuto"] = df["fecha"].dt.minute
df["Segundo"] = df["fecha"].dt.second

# 4. Mantener solo registros con oleaje y viento temporalmente asociados
df = df.dropna(subset=OLEAJE + VIENTO).copy()

# 5. Agregar coordenadas del nodo estudiado
df["lon"] = -73.0
df["lat"] = -33.0

# 6. Orden final de columnas
COLUMNAS = [
    "fecha",
    "Ano",
    "Mes",
    "Dia",
    "Hora",
    "Minuto",
    "Segundo",
    "modelo",
    "escenario",
    "lon",
    "lat",
    *OLEAJE,
    *VIENTO
]

df = df[COLUMNAS]

# 7. Ordenar temporalmente
df = df.sort_values(
    ["modelo", "escenario", "fecha"]
).reset_index(drop=True)

# 8. Control de duplicados
duplicados = df.duplicated(
    subset=["fecha", "modelo", "escenario"]
).sum()

print(f"\nRegistros finales: {len(df):,}")
print(f"Duplicados temporales: {duplicados:,}")

print("\nModelos incluidos:")
print(df["modelo"].value_counts())

print("\nEscenarios incluidos:")
print(df["escenario"].value_counts())

print("\nValores faltantes:")
print(df.isna().sum())

# 9. Guardar CSV
df.to_csv(
    SALIDA,
    index=False,
    encoding="utf-8-sig"
)

print("\nCSV guardado en:")
print(SALIDA.resolve())
print("\nDATABASE FINALIZADA")