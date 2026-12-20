import pandas as pd
from pathlib import Path

# RUTAS
BASE = Path(__file__).resolve().parent.parent

ARCHIVO = (
    BASE
    / "data"
    / "processed"
    / "valparaiso_maestro.parquet"
)

SALIDA = (
    BASE
    / "data"
    / "processed"
    / "database_oleaje_viento_valparaiso_FINAL.csv"
)


# VARIABLES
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


# 1. CARGAR DATABASE MAESTRA
df = pd.read_parquet(ARCHIVO)

df["fecha"] = pd.to_datetime(df["fecha"])

print("\nCREACIÓN DATABASE FINAL OLEAJE + VIENTO")
print(f"Registros en maestro: {len(df):,}")


# 2. CONSERVAR SOLO REGISTROS CON VIENTO DISPONIBLE
df = df.dropna(
    subset=["windspeed", "winddir"]
).copy()


# 3. CREAR COLUMNAS TEMPORALES
df["Ano"] = df["fecha"].dt.year
df["Mes"] = df["fecha"].dt.month
df["Dia"] = df["fecha"].dt.day
df["Hora"] = df["fecha"].dt.hour
df["Minuto"] = df["fecha"].dt.minute
df["Segundo"] = df["fecha"].dt.second


# 4. ORDEN DE COLUMNAS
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


# 5. ORDENAR DATABASE
df = df.sort_values(
    ["modelo", "escenario", "fecha"]
).reset_index(drop=True)


# 6. CONTROLES
duplicados = df.duplicated(
    subset=["fecha", "modelo", "escenario"]
).sum()

print(f"\nRegistros finales: {len(df):,}")
print(f"Duplicados temporales: {duplicados:,}")

print("\nModelos:")
print(df["modelo"].value_counts())

print("\nEscenarios:")
print(df["escenario"].value_counts())

print("\nValores faltantes por variable:")
print(df.isna().sum())

# Mostrar específicamente filas con Hm0 faltante
faltantes_hm0 = df[df["Hm0 [m]"].isna()]

print("\nRegistros con Hm0 faltante:")
print(f"Total: {len(faltantes_hm0)}")

if len(faltantes_hm0) > 0:
    print(
        faltantes_hm0[
            ["fecha", "modelo", "escenario", "Hm0 [m]"]
        ].to_string(index=False)
    )


# 7. GUARDAR CSV
df.to_csv(
    SALIDA,
    index=False,
    encoding="utf-8-sig",
    na_rep=""
)

tamano_mb = SALIDA.stat().st_size / (1024 ** 2)

print("\nCSV FINAL GUARDADO EN:")
print(SALIDA.resolve())

print(f"\nTamaño: {tamano_mb:.2f} MB")

print("\nDATABASE FINALIZADA")