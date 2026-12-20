import pandas as pd
from pathlib import Path

# Rutas
BASE = Path(__file__).resolve().parent.parent
ARCHIVO = BASE / "data" / "processed" / "database_oleaje_viento_valparaiso.csv"

# 1. Cargar CSV
df = pd.read_csv(ARCHIVO, parse_dates=["fecha"])

print("\nREVISIÓN DATABASE OLEAJE + VIENTO")
print(f"Archivo: {ARCHIVO.name}")
print(f"Registros: {len(df):,}")
print(f"Columnas: {len(df.columns)}")

# 2. Mostrar columnas
print("\nColumnas:")
for c in df.columns:
    print("-", c)

# 3. Primeras filas
print("\nPrimeras 10 filas:")
print(df.head(10).to_string(index=False))

# 4. Últimas filas
print("\nÚltimas 10 filas:")
print(df.tail(10).to_string(index=False))

# 5. Rango temporal general
print("\nRango temporal general:")
print("Inicio:", df["fecha"].min())
print("Fin:", df["fecha"].max())

# 6. Rango temporal por modelo y escenario
print("\nRango temporal por modelo y escenario:")
rangos = (
    df.groupby(["modelo", "escenario"])["fecha"]
      .agg(["min", "max", "count"])
      .reset_index()
)

print(rangos.to_string(index=False))

# 7. Revisar duplicados y faltantes
duplicados = df.duplicated(
    subset=["fecha", "modelo", "escenario"]
).sum()

faltantes = df.isna().sum().sum()

print(f"\nDuplicados temporales: {duplicados:,}")
print(f"Valores faltantes totales: {faltantes:,}")

# 8. Tamaño del archivo
tamano_mb = ARCHIVO.stat().st_size / (1024 ** 2)

print(f"\nTamaño del CSV: {tamano_mb:.2f} MB")

print("\nREVISIÓN FINALIZADA")