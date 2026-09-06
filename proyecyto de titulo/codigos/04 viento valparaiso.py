import pandas as pd
from pathlib import Path


# ============================================================
# CONFIGURACIÓN
# ============================================================

CARPETA_VIENTO = Path("viento_offshore")

NOMBRE_ARCHIVO = "OCEAN_3hr_ACCE_RCP8_r1i1p1__1985-2100.csv"

ARCHIVO = CARPETA_VIENTO / NOMBRE_ARCHIVO


# Punto que queremos inspeccionar inicialmente

LONGITUD_OBJETIVO = -73.0
LATITUD_OBJETIVO = -33.0


# Tamaño de cada bloque leído desde el CSV

CHUNKSIZE = 500_000


# ============================================================
# 1. COMPROBAR QUE EL ARCHIVO EXISTE
# ============================================================

if not ARCHIVO.exists():

    raise FileNotFoundError(
        f"\nNo se encontró el archivo:\n{ARCHIVO.resolve()}\n\n"
        "Revisa las variables CARPETA_VIENTO y NOMBRE_ARCHIVO "
        "al comienzo del código."
    )


# ============================================================
# 2. COLUMNAS QUE NOS INTERESAN
# ============================================================

columnas = [
    "ModelScen",
    "Time",
    "TimeRange",
    "lon",
    "lat",
    "nodeNum",
    "windspeed",
    "winddir",
    "wavehmo",
    "waveTpeak",
    "wavePWD",
    "waveMWD",
    "waveTz",
    "waveTm10",
    "waveTm01"
]


# ============================================================
# 3. INFORMACIÓN INICIAL
# ============================================================

print("=" * 80)
print("EXTRACCIÓN DE DATOS DE VALPARAÍSO")
print("=" * 80)

print(f"\nArchivo:")
print(ARCHIVO.resolve())

print(
    f"\nBuscando coordenadas:"
    f"\nLongitud = {LONGITUD_OBJETIVO}"
    f"\nLatitud  = {LATITUD_OBJETIVO}"
)

print(
    f"\nEl archivo será leído en bloques de "
    f"{CHUNKSIZE:,} filas."
)


# ============================================================
# 4. LEER EL ARCHIVO POR BLOQUES
# ============================================================

fragmentos = []

numero_chunk = 0
filas_revisadas = 0
filas_encontradas = 0


for chunk in pd.read_csv(
    ARCHIVO,
    usecols=columnas,
    chunksize=CHUNKSIZE
):

    numero_chunk += 1

    filas_revisadas += len(chunk)

    # --------------------------------------------------------
    # Filtrar ubicación
    # --------------------------------------------------------

    filtro = chunk[
        (chunk["lon"] == LONGITUD_OBJETIVO) &
        (chunk["lat"] == LATITUD_OBJETIVO)
    ].copy()

    if not filtro.empty:

        fragmentos.append(filtro)

        filas_encontradas += len(filtro)


    print(
        f"Bloque {numero_chunk:>3} | "
        f"Filas revisadas: {filas_revisadas:,} | "
        f"Filas encontradas: {filas_encontradas:,}"
    )


# ============================================================
# 5. COMPROBAR SI SE ENCONTRARON DATOS
# ============================================================

print("\n" + "=" * 80)
print("RESULTADO DE LA BÚSQUEDA")
print("=" * 80)


if len(fragmentos) == 0:

    print(
        "\nNo se encontró ninguna fila para:"
        f"\nlon = {LONGITUD_OBJETIVO}"
        f"\nlat = {LATITUD_OBJETIVO}"
    )

    print(
        "\nEn ese caso no continúes con el análisis."
        "\nPásame esta salida para buscar el nodo correcto."
    )

    raise SystemExit


# ============================================================
# 6. UNIR LOS FRAGMENTOS
# ============================================================

df_valpo = pd.concat(
    fragmentos,
    ignore_index=True
)


print("\nDatos encontrados correctamente.")

print("\nDimensiones:")
print(df_valpo.shape)

print(f"\nCantidad de registros: {len(df_valpo):,}")


# ============================================================
# 7. CONVERTIR LA FECHA
# ============================================================

df_valpo["Time"] = pd.to_datetime(
    df_valpo["Time"],
    format="%d-%b-%Y %H:%M:%S",
    errors="coerce"
)


# ============================================================
# 8. COMPROBAR FECHAS QUE NO SE PUDIERON CONVERTIR
# ============================================================

fechas_invalidas = df_valpo["Time"].isna().sum()

print("\n" + "=" * 80)
print("COMPROBACIÓN DE FECHAS")
print("=" * 80)

print(f"\nFechas que no pudieron convertirse: {fechas_invalidas}")


# ============================================================
# 9. MOSTRAR LAS PRIMERAS FILAS
# ============================================================

print("\n" + "=" * 80)
print("PRIMERAS 10 FILAS")
print("=" * 80)

print(
    df_valpo.head(10)
    .to_string(index=False)
)


# ============================================================
# 10. MODELO CLIMÁTICO
# ============================================================

print("\n" + "=" * 80)
print("MODELO / ESCENARIO DEL ARCHIVO")
print("=" * 80)

print("\nValores de ModelScen:")

print(
    df_valpo["ModelScen"]
    .value_counts(dropna=False)
)


# ============================================================
# 11. FECHA INICIAL Y FINAL
# ============================================================

print("\n" + "=" * 80)
print("PERÍODO TEMPORAL")
print("=" * 80)

print("\nFecha inicial:")
print(df_valpo["Time"].min())

print("\nFecha final:")
print(df_valpo["Time"].max())


# ============================================================
# 12. TIMERANGE
# ============================================================

print("\n" + "=" * 80)
print("TIME RANGE")
print("=" * 80)

print(
    df_valpo["TimeRange"]
    .value_counts(dropna=False)
)


# También queremos saber las fechas de cada TimeRange

print("\n--- PERÍODO DE CADA TIME RANGE ---")

resumen_timerange = (
    df_valpo
    .groupby("TimeRange")
    .agg(
        Fecha_inicial=("Time", "min"),
        Fecha_final=("Time", "max"),
        N=("Time", "size")
    )
)

print(resumen_timerange)


# ============================================================
# 13. NODE NUM
# ============================================================

print("\n" + "=" * 80)
print("NODE NUM")
print("=" * 80)

print("\nValores únicos:")

print(
    df_valpo["nodeNum"]
    .unique()
)

print("\nConteo por nodeNum:")

print(
    df_valpo["nodeNum"]
    .value_counts()
)


# ============================================================
# 14. COORDENADAS
# ============================================================

print("\n" + "=" * 80)
print("COORDENADAS")
print("=" * 80)

print("\nLongitudes encontradas:")
print(df_valpo["lon"].unique())

print("\nLatitudes encontradas:")
print(df_valpo["lat"].unique())


# ============================================================
# 15. VALORES FALTANTES
# ============================================================

print("\n" + "=" * 80)
print("VALORES FALTANTES")
print("=" * 80)

faltantes = df_valpo.isna().sum()

print(faltantes)


# ============================================================
# 16. ESTADÍSTICAS MUY BÁSICAS DE CONTROL
# ============================================================

# IMPORTANTE:
# Esto todavía NO corresponde al análisis estadístico
# definitivo del Objetivo 1.
#
# Solamente sirve para comprobar que las variables tienen
# valores razonables después de extraerlas.

print("\n" + "=" * 80)
print("CONTROL BÁSICO DE VARIABLES")
print("=" * 80)


variables_control = [
    "wavehmo",
    "windspeed",
    "winddir"
]


for variable in variables_control:

    print(f"\n--- {variable} ---")

    print(
        df_valpo[variable]
        .describe()
    )


# ============================================================
# 17. CANTIDAD DE DATOS POR AÑO
# ============================================================

df_valpo["Ano"] = df_valpo["Time"].dt.year


conteo_anual = (
    df_valpo
    .groupby("Ano")
    .size()
)


print("\n" + "=" * 80)
print("CANTIDAD DE REGISTROS POR AÑO")
print("=" * 80)

print(conteo_anual.to_string())


# ============================================================
# 18. REVISAR FRECUENCIA TEMPORAL
# ============================================================

df_ordenado = (
    df_valpo
    .sort_values("Time")
    .copy()
)


df_ordenado["diferencia_tiempo"] = (
    df_ordenado["Time"]
    .diff()
)


print("\n" + "=" * 80)
print("FRECUENCIA TEMPORAL")
print("=" * 80)

print("\nIntervalos temporales más frecuentes:")

print(
    df_ordenado["diferencia_tiempo"]
    .value_counts()
    .head(10)
)


# ============================================================
# 19. MOSTRAR ALGUNOS DATOS DE Hm0 Y VIENTO
# ============================================================

print("\n" + "=" * 80)
print("MUESTRA OLEAJE + VIENTO")
print("=" * 80)


columnas_muestra = [
    "Time",
    "TimeRange",
    "lon",
    "lat",
    "wavehmo",
    "windspeed",
    "winddir"
]


print(
    df_valpo[columnas_muestra]
    .head(20)
    .to_string(index=False)
)


# ============================================================
# 20. OPCIONAL: GUARDAR ESTA EXTRACCIÓN
# ============================================================

# Por ahora podemos guardar el punto como CSV pequeño
# para evitar leer nuevamente el archivo gigante mientras
# hacemos las siguientes comprobaciones.

CARPETA_SALIDA = Path("data/processed")

CARPETA_SALIDA.mkdir(
    parents=True,
    exist_ok=True
)


ARCHIVO_SALIDA = (
    CARPETA_SALIDA /
    "valparaiso_ACCE_RCP8_inspeccion.csv"
)


df_valpo.to_csv(
    ARCHIVO_SALIDA,
    index=False
)


print("\n" + "=" * 80)
print("ARCHIVO DE INSPECCIÓN GUARDADO")
print("=" * 80)

print(f"\nSe guardó en:")
print(ARCHIVO_SALIDA.resolve())


# ============================================================
# 21. RESUMEN FINAL
# ============================================================

print("\n" + "=" * 80)
print("RESUMEN FINAL")
print("=" * 80)

print(f"\nRegistros encontrados: {len(df_valpo):,}")

print(
    f"Período: "
    f"{df_valpo['Time'].min()} "
    f"hasta "
    f"{df_valpo['Time'].max()}"
)

print("\nTimeRange encontrados:")

for valor in df_valpo["TimeRange"].dropna().unique():
    print(f" - {valor}")

print("\nNodeNum encontrados:")

for valor in df_valpo["nodeNum"].dropna().unique():
    print(f" - {valor}")


print("\n" + "=" * 80)
print("FIN DE LA EXTRACCIÓN")
print("=" * 80)