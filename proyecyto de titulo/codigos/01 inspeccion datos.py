import pandas as pd

RUTA_PKL = "datos_consolidados.pkl"

print("Cargando datos...")
df = pd.read_pickle(RUTA_PKL)

print("\n--- DIMENSIONES ---")
print(df.shape)

print("\n--- COLUMNAS ---")
print(df.columns.tolist())

print("\n--- TIPOS DE DATOS ---")
print(df.dtypes)

print("\n--- PRIMERAS FILAS ---")
print(df.head())

print("\n--- ÚLTIMAS FILAS ---")
print(df.tail())

print("\n--- VALORES FALTANTES ---")
print(df.isna().sum())

print("\n--- USO APROXIMADO DE MEMORIA ---")
memoria_gb = df.memory_usage(deep=True).sum() / 1024**3
print(f"{memoria_gb:.2f} GB")

print("\n--- ARCHIVOS DE ORIGEN ---")

if "Archivo_Origen" in df.columns:
    archivos = df["Archivo_Origen"].dropna().unique()

    print("Cantidad de archivos distintos:", len(archivos))

    for archivo in archivos[:50]:
        print(archivo)

if "Carpeta_Origen" in df.columns:
    print("\n--- CARPETAS DE ORIGEN ---")
    print(df["Carpeta_Origen"].value_counts())