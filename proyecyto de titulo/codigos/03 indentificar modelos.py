import pandas as pd
import re
from pathlib import Path


# ============================================================
# CONFIGURACIÓN
# ============================================================

# Cambia esta ruta solamente si tu archivo está en otro lugar.
RUTA_PKL = Path("datos_consolidados.pkl")


# ============================================================
# 1. COMPROBAR QUE EL ARCHIVO EXISTE
# ============================================================

if not RUTA_PKL.exists():
    raise FileNotFoundError(
        f"\nNo se encontró el archivo:\n{RUTA_PKL.resolve()}\n\n"
        "Revisa la variable RUTA_PKL al comienzo del código."
    )


# ============================================================
# 2. CARGAR EL DATASET
# ============================================================

print("=" * 80)
print("CARGANDO DATOS CONSOLIDADOS")
print("=" * 80)

print(f"\nArchivo: {RUTA_PKL.resolve()}")
print("\nCargando el archivo .pkl...")
print("Esto puede tardar porque el archivo es grande.\n")

df = pd.read_pickle(RUTA_PKL)

print("Archivo cargado correctamente.")

print("\nDimensiones:")
print(df.shape)

print(f"\nCantidad de registros: {len(df):,}")
print(f"Cantidad de columnas: {len(df.columns)}")


# ============================================================
# 3. EXTRAER EL MODELO DESDE EL NOMBRE DEL ARCHIVO
# ============================================================

def extraer_modelo(nombre_archivo):
    """
    Extrae el nombre del modelo climático desde Archivo_Origen.

    Ejemplo:
    CS_W0710S190__BULK_Access1.0_end_RCP85_.xlsx

    Resultado:
    Access1.0
    """

    if pd.isna(nombre_archivo):
        return None

    patron = r"__BULK_(.*?)_(?:historical|mid_RCP85|end_RCP85)_"

    resultado = re.search(patron, str(nombre_archivo))

    if resultado:
        return resultado.group(1)

    return "No identificado"


print("\n" + "=" * 80)
print("IDENTIFICANDO MODELOS")
print("=" * 80)

df["Modelo"] = df["Archivo_Origen"].apply(extraer_modelo)

print("\n--- MODELOS ENCONTRADOS ---")

conteo_modelos = df["Modelo"].value_counts()

print(conteo_modelos)

print("\nCantidad de modelos distintos:")
print(df["Modelo"].nunique())


# ============================================================
# 4. IDENTIFICAR MODELOS POR CARPETA
# ============================================================

print("\n" + "=" * 80)
print("MODELOS POR CARPETA")
print("=" * 80)

modelos_por_carpeta = (
    df.groupby("Carpeta_Origen")["Modelo"]
    .unique()
)

for carpeta, modelos in modelos_por_carpeta.items():

    print(f"\n{carpeta}")

    for modelo in modelos:
        print(f"   - {modelo}")


# ============================================================
# 5. CANTIDAD DE ARCHIVOS POR MODELO
# ============================================================

print("\n" + "=" * 80)
print("CANTIDAD DE ARCHIVOS POR MODELO")
print("=" * 80)

archivos_por_modelo = (
    df.groupby("Modelo")["Archivo_Origen"]
    .nunique()
    .sort_values(ascending=False)
)

print(archivos_por_modelo)


# ============================================================
# 6. IDENTIFICAR ESCENARIO CLIMÁTICO
# ============================================================

def extraer_escenario(nombre_archivo):
    """
    Identifica si el archivo corresponde a:
    - historical
    - mid_RCP85
    - end_RCP85
    """

    if pd.isna(nombre_archivo):
        return None

    nombre = str(nombre_archivo)

    if "_historical_" in nombre:
        return "historical"

    elif "_mid_RCP85_" in nombre:
        return "mid_RCP85"

    elif "_end_RCP85_" in nombre:
        return "end_RCP85"

    return "No identificado"


df["Escenario"] = df["Archivo_Origen"].apply(extraer_escenario)


print("\n" + "=" * 80)
print("ESCENARIOS CLIMÁTICOS")
print("=" * 80)

print("\nCantidad de registros por escenario:")

print(
    df["Escenario"]
    .value_counts()
)


print("\nCantidad de archivos por escenario:")

print(
    df.groupby("Escenario")["Archivo_Origen"]
    .nunique()
)


# ============================================================
# 7. EXTRAER COORDENADAS DESDE EL NOMBRE DEL ARCHIVO
# ============================================================

def extraer_ubicacion(nombre_archivo):
    """
    Extrae longitud y latitud a partir de códigos como:

    W0730S330

    W0730 -> 73.0° Oeste  -> -73.0
    S330  -> 33.0° Sur    -> -33.0

    Retorna:
    longitud, latitud
    """

    if pd.isna(nombre_archivo):
        return None, None

    patron = r"W(\d{4})S(\d{3})"

    resultado = re.search(patron, str(nombre_archivo))

    if not resultado:
        return None, None

    codigo_longitud = resultado.group(1)
    codigo_latitud = resultado.group(2)

    longitud = -float(codigo_longitud) / 10
    latitud = -float(codigo_latitud) / 10

    return longitud, latitud


# No necesitamos aplicar esto a los 20 millones de registros.
# Primero obtenemos solamente los archivos únicos.

archivos_unicos = (
    df["Archivo_Origen"]
    .dropna()
    .drop_duplicates()
    .reset_index(drop=True)
)


datos_ubicaciones = []

for archivo in archivos_unicos:

    lon, lat = extraer_ubicacion(archivo)

    datos_ubicaciones.append({
        "Archivo_Origen": archivo,
        "lon": lon,
        "lat": lat
    })


ubicaciones_archivos = pd.DataFrame(datos_ubicaciones)


# ============================================================
# 8. MOSTRAR TODAS LAS UBICACIONES DISPONIBLES
# ============================================================

ubicaciones = (
    ubicaciones_archivos[
        ["lon", "lat"]
    ]
    .dropna()
    .drop_duplicates()
    .sort_values(
        by=["lat", "lon"],
        ascending=[False, False]
    )
    .reset_index(drop=True)
)


print("\n" + "=" * 80)
print("UBICACIONES DISPONIBLES")
print("=" * 80)

print(ubicaciones.to_string(index=False))

print("\nCantidad total de ubicaciones distintas:")
print(len(ubicaciones))


# ============================================================
# 9. BUSCAR UBICACIONES CERCANAS A VALPARAÍSO
# ============================================================

# Por ahora usamos un rango relativamente amplio.
# Esto NO significa todavía que todos estos puntos se usarán
# en el análisis final.

ubicaciones_valparaiso = ubicaciones[
    (ubicaciones["lat"] >= -34.5) &
    (ubicaciones["lat"] <= -31.5) &
    (ubicaciones["lon"] >= -75.0) &
    (ubicaciones["lon"] <= -70.0)
].copy()


print("\n" + "=" * 80)
print("UBICACIONES CANDIDATAS PARA LA REGIÓN DE VALPARAÍSO")
print("=" * 80)

if len(ubicaciones_valparaiso) > 0:

    print(
        ubicaciones_valparaiso
        .to_string(index=False)
    )

else:

    print(
        "No se encontraron ubicaciones dentro "
        "del rango geográfico seleccionado."
    )


# ============================================================
# 10. BUSCAR ESPECÍFICAMENTE EL PUNTO -73, -33
# ============================================================

punto_73_33 = ubicaciones[
    (ubicaciones["lon"] == -73.0) &
    (ubicaciones["lat"] == -33.0)
]


print("\n" + "=" * 80)
print("COMPROBACIÓN DEL PUNTO lon=-73.0, lat=-33.0")
print("=" * 80)

if len(punto_73_33) > 0:

    print("\nEl punto (-73.0, -33.0) EXISTE en el dataset.")

else:

    print("\nEl punto (-73.0, -33.0) NO aparece en el dataset.")


# ============================================================
# 11. ARCHIVOS CORRESPONDIENTES AL PUNTO -73, -33
# ============================================================

archivos_valparaiso = ubicaciones_archivos[
    (ubicaciones_archivos["lon"] == -73.0) &
    (ubicaciones_archivos["lat"] == -33.0)
]


print("\n" + "=" * 80)
print("ARCHIVOS DEL PUNTO lon=-73.0, lat=-33.0")
print("=" * 80)

if len(archivos_valparaiso) > 0:

    for archivo in archivos_valparaiso["Archivo_Origen"]:
        print(archivo)

    print(
        "\nCantidad de archivos asociados al punto:",
        len(archivos_valparaiso)
    )

else:

    print("No existen archivos asociados exactamente a ese punto.")


# ============================================================
# 12. RESUMEN FINAL
# ============================================================

print("\n" + "=" * 80)
print("RESUMEN")
print("=" * 80)

print(f"Registros totales: {len(df):,}")
print(f"Archivos distintos: {df['Archivo_Origen'].nunique()}")
print(f"Modelos distintos: {df['Modelo'].nunique()}")
print(f"Escenarios distintos: {df['Escenario'].nunique()}")
print(f"Ubicaciones distintas: {len(ubicaciones)}")

print("\nModelos encontrados:")

for modelo in sorted(df["Modelo"].dropna().unique()):
    print(f" - {modelo}")

print("\nEscenarios encontrados:")

for escenario in df["Escenario"].dropna().unique():
    print(f" - {escenario}")


print("\n" + "=" * 80)
print("FIN DE LA INSPECCIÓN")
print("=" * 80)