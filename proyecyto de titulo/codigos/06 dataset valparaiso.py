import pandas as pd
import numpy as np
from pathlib import Path
import re
import gc
import sys


# ============================================================
# CONFIGURACIÓN GENERAL
# ============================================================

# Esta forma hace que las rutas se construyan a partir de la
# carpeta donde está guardado este archivo .py.
#
# Así evitamos varios de los problemas de rutas que tuvimos antes.

BASE = Path(__file__).resolve().parent


# Archivo consolidado de oleaje
RUTA_PKL = BASE / "datos_consolidados.pkl"


# Carpeta que contiene los 7 CSV originales
CARPETA_VIENTO = BASE / "viento_offshore"


# Carpeta donde guardaremos los resultados
CARPETA_SALIDA = BASE / "data" / "processed"


# Nodo correspondiente a Valparaíso
LONGITUD = -73.0
LATITUD = -33.0

CODIGO_UBICACION = "W0730S330"


# Tamaño de bloque utilizado para leer los CSV grandes
CHUNKSIZE = 500_000


# ============================================================
# CORRESPONDENCIA VALIDADA ENTRE MODELOS
# ============================================================

# Estas correspondencias fueron demostradas previamente
# comparando Hm0 y Tpeak entre el PKL y los CSV.

MAPEO_MODELOS = {

    "OCEAN_3hr_ACCE_RCP8_r1i1p1__1985-2100.csv":
        "Access1.0",

    "OCEAN_3hr_CMCC_RCP8_r1i1p1__1985-2100.csv":
        "CMCC-CM",

    "OCEAN_3hr_ECEA_RCP8_r1i1p1__1985-2100.csv":
        "EC-EARTH",

    "OCEAN_3hr_MIRO_RCP8_r1i1p1__1985-2100.csv":
        "MIROC5",

    "OCEAN_3hr_MRIC_RCP8_r1i1p1__1985-2100.csv":
        "MRI-CGCM3"
}


# Los archivos:
#
# CNRM_SSP5
# ECEB_SSP5
#
# NO se utilizan porque no tuvieron correspondencia exacta
# con ninguno de los seis modelos del PKL.


# ============================================================
# COMPROBAR SOPORTE PARQUET
# ============================================================

try:
    import pyarrow

except ImportError:

    print("\n" + "=" * 80)
    print("FALTA PYARROW")
    print("=" * 80)

    print(
        "\nPara guardar archivos .parquet necesitas instalar pyarrow."
    )

    print("\nEjecuta en la terminal:")

    print("\npython -m pip install pyarrow\n")

    print(
        "Después vuelve a ejecutar este archivo."
    )

    sys.exit()


# ============================================================
# COMPROBAR ARCHIVOS Y CARPETAS
# ============================================================

print("=" * 80)
print("CREACIÓN DEL DATASET DE VALPARAÍSO")
print("=" * 80)


if not RUTA_PKL.exists():

    raise FileNotFoundError(
        f"\nNo se encontró:\n{RUTA_PKL.resolve()}"
    )


if not CARPETA_VIENTO.exists():

    raise FileNotFoundError(
        f"\nNo se encontró la carpeta:\n"
        f"{CARPETA_VIENTO.resolve()}"
    )


CARPETA_SALIDA.mkdir(
    parents=True,
    exist_ok=True
)


print("\nArchivo PKL:")
print(RUTA_PKL.resolve())

print("\nCarpeta viento:")
print(CARPETA_VIENTO.resolve())

print("\nCarpeta de resultados:")
print(CARPETA_SALIDA.resolve())


# ============================================================
# PARTE A
# EXTRAER OLEAJE DE VALPARAÍSO DESDE EL PKL
# ============================================================

print("\n" + "=" * 80)
print("PARTE A - EXTRACCIÓN DE Hm0 Y OLEAJE")
print("=" * 80)

print("\nCargando datos_consolidados.pkl...")
print("Puede tardar debido al tamaño del archivo.\n")


df_completo = pd.read_pickle(RUTA_PKL)


print("PKL cargado correctamente.")

print("\nRegistros totales:")
print(f"{len(df_completo):,}")


# ============================================================
# FILTRAR ÚNICAMENTE EL NODO W0730S330
# ============================================================

print("\nFiltrando nodo de Valparaíso...")

mascara_valpo = (
    df_completo["Archivo_Origen"]
    .str.contains(
        CODIGO_UBICACION,
        na=False
    )
)


columnas_oleaje = [
    "Ano",
    "Mes",
    "Dia",
    "Hora",
    "Minuto",
    "Segundo",
    "Hm0 [m]",
    "Tpeak [s]",
    "PWD [ N]",
    "MWD [ N]",
    "Tz [s]",
    "Tm10 [s]",
    "Tm01 [s]",
    "Carpeta_Origen",
    "Archivo_Origen"
]


df_hm0 = df_completo.loc[
    mascara_valpo,
    columnas_oleaje
].copy()


print("\nRegistros conservados:")
print(f"{len(df_hm0):,}")


# ============================================================
# LIBERAR EL DATAFRAME GRANDE
# ============================================================

del df_completo

gc.collect()


print("\nDataset original liberado de memoria.")


# ============================================================
# CREAR FECHA
# ============================================================

print("\nCreando variable temporal...")


df_hm0["fecha"] = pd.to_datetime(
    {
        "year": df_hm0["Ano"],
        "month": df_hm0["Mes"],
        "day": df_hm0["Dia"],
        "hour": df_hm0["Hora"],
        "minute": df_hm0["Minuto"],
        "second": df_hm0["Segundo"]
    },
    errors="coerce"
)


# ============================================================
# EXTRAER MODELO
# ============================================================

def extraer_modelo(nombre):

    patron = (
        r"__BULK_(.*?)_"
        r"(?:historical|mid_RCP85|end_RCP85)_"
    )

    resultado = re.search(
        patron,
        str(nombre)
    )

    if resultado:
        return resultado.group(1)

    return "No identificado"


df_hm0["modelo"] = (
    df_hm0["Archivo_Origen"]
    .apply(extraer_modelo)
)


# ============================================================
# EXTRAER ESCENARIO
# ============================================================

def extraer_escenario(nombre):

    nombre = str(nombre)

    if "_historical_" in nombre:
        return "Historical"

    elif "_mid_RCP85_" in nombre:
        return "Mid RCP8.5"

    elif "_end_RCP85_" in nombre:
        return "End RCP8.5"

    return "No identificado"


df_hm0["escenario"] = (
    df_hm0["Archivo_Origen"]
    .apply(extraer_escenario)
)


# ============================================================
# AGREGAR COORDENADAS
# ============================================================

df_hm0["lon"] = LONGITUD
df_hm0["lat"] = LATITUD


# ============================================================
# REORDENAR COLUMNAS
# ============================================================

df_hm0 = df_hm0[
    [
        "fecha",
        "modelo",
        "escenario",
        "lon",
        "lat",

        "Hm0 [m]",
        "Tpeak [s]",
        "PWD [ N]",
        "MWD [ N]",
        "Tz [s]",
        "Tm10 [s]",
        "Tm01 [s]",

        "Archivo_Origen"
    ]
].copy()


# ============================================================
# VALIDACIONES DE Hm0
# ============================================================

print("\n" + "-" * 80)
print("VALIDACIÓN DEL DATASET DE Hm0")
print("-" * 80)


print("\nModelos:")

print(
    df_hm0["modelo"]
    .value_counts()
)


print("\nEscenarios:")

print(
    df_hm0["escenario"]
    .value_counts()
)


print("\nModelo × escenario:")

print(
    df_hm0
    .groupby(
        ["modelo", "escenario"]
    )
    .size()
)


print("\nValores faltantes Hm0:")

print(
    df_hm0["Hm0 [m]"]
    .isna()
    .sum()
)


print("\nFechas inválidas:")

print(
    df_hm0["fecha"]
    .isna()
    .sum()
)


# ============================================================
# BUSCAR DUPLICADOS
# ============================================================

duplicados_hm0 = (
    df_hm0
    .duplicated(
        subset=[
            "fecha",
            "modelo",
            "escenario"
        ]
    )
    .sum()
)


print("\nDuplicados fecha-modelo-escenario:")

print(duplicados_hm0)


if duplicados_hm0 > 0:

    print(
        "\nADVERTENCIA: "
        "se encontraron registros duplicados."
    )


# ============================================================
# GUARDAR Hm0 EN PARQUET
# ============================================================

ARCHIVO_HM0 = (
    CARPETA_SALIDA
    / "valparaiso_hm0.parquet"
)


print("\nGuardando:")
print(ARCHIVO_HM0.resolve())


df_hm0.to_parquet(
    ARCHIVO_HM0,
    engine="pyarrow",
    compression="snappy",
    index=False
)


print("\nArchivo Hm0 guardado correctamente.")


# ============================================================
# PARTE B
# EXTRAER VIENTO DESDE LOS 5 CSV VALIDADOS
# ============================================================

print("\n" + "=" * 80)
print("PARTE B - EXTRACCIÓN DEL VIENTO")
print("=" * 80)


columnas_csv = [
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


fragmentos_viento = []


# ============================================================
# FUNCIÓN PARA TRADUCIR ESCENARIO DEL CSV
# ============================================================

MAPEO_ESCENARIO_CSV = {
    "his": "Historical",
    "mid": "Mid RCP8.5",
    "end": "End RCP8.5"
}


# ============================================================
# RECORRER LOS CINCO MODELOS VALIDADOS
# ============================================================

for nombre_archivo, modelo_pkl in MAPEO_MODELOS.items():

    ruta_csv = (
        CARPETA_VIENTO
        / nombre_archivo
    )


    print("\n" + "-" * 80)

    print(f"Modelo: {modelo_pkl}")

    print(f"CSV: {nombre_archivo}")


    if not ruta_csv.exists():

        print(
            "\nADVERTENCIA:"
            "\nEl archivo no existe y será omitido."
        )

        continue


    fragmentos_modelo = []

    filas_revisadas = 0
    filas_valpo = 0


    # ========================================================
    # LEER CSV POR BLOQUES
    # ========================================================

    for chunk in pd.read_csv(
        ruta_csv,
        usecols=columnas_csv,
        chunksize=CHUNKSIZE
    ):

        filas_revisadas += len(chunk)


        filtro = chunk[
            (chunk["lon"] == LONGITUD)
            &
            (chunk["lat"] == LATITUD)
        ].copy()


        if not filtro.empty:

            fragmentos_modelo.append(
                filtro
            )

            filas_valpo += len(filtro)


    print(
        f"Filas revisadas: "
        f"{filas_revisadas:,}"
    )

    print(
        f"Filas Valparaíso: "
        f"{filas_valpo:,}"
    )


    if len(fragmentos_modelo) == 0:

        print(
            "No se encontraron datos "
            "para este modelo."
        )

        continue


    # ========================================================
    # UNIR FRAGMENTOS DE ESTE MODELO
    # ========================================================

    df_modelo = pd.concat(
        fragmentos_modelo,
        ignore_index=True
    )


    # ========================================================
    # CONVERTIR FECHA
    # ========================================================

    df_modelo["fecha"] = pd.to_datetime(
        df_modelo["Time"],
        format="%d-%b-%Y %H:%M:%S",
        errors="coerce"
    )


    # ========================================================
    # MODELO Y ESCENARIO
    # ========================================================

    df_modelo["modelo"] = modelo_pkl


    df_modelo["escenario"] = (
        df_modelo["TimeRange"]
        .map(MAPEO_ESCENARIO_CSV)
    )


    # ========================================================
    # GUARDAR NOMBRE DEL MODELO ORIGINAL
    # ========================================================

    df_modelo["modelo_csv"] = (
        df_modelo["ModelScen"]
    )


    # ========================================================
    # SELECCIONAR COLUMNAS
    # ========================================================

    df_modelo = df_modelo[
        [
            "fecha",
            "modelo",
            "modelo_csv",
            "escenario",

            "lon",
            "lat",
            "nodeNum",

            "windspeed",
            "winddir",

            # Se conservan estas variables exclusivamente
            # para validación con los datos del PKL.
            "wavehmo",
            "waveTpeak"
        ]
    ].copy()


    fragmentos_viento.append(
        df_modelo
    )


    del df_modelo
    del fragmentos_modelo

    gc.collect()


# ============================================================
# UNIR TODOS LOS MODELOS DE VIENTO
# ============================================================

print("\n" + "=" * 80)
print("UNIENDO MODELOS DE VIENTO")
print("=" * 80)


if len(fragmentos_viento) == 0:

    raise RuntimeError(
        "No se pudo extraer ningún dato de viento."
    )


df_viento = pd.concat(
    fragmentos_viento,
    ignore_index=True
)


del fragmentos_viento

gc.collect()


print("\nRegistros de viento obtenidos:")

print(
    f"{len(df_viento):,}"
)


# ============================================================
# VALIDAR DATASET DE VIENTO
# ============================================================

print("\nModelos de viento:")

print(
    df_viento["modelo"]
    .value_counts()
)


print("\nEscenarios:")

print(
    df_viento["escenario"]
    .value_counts()
)


print("\nModelo × escenario:")

print(
    df_viento
    .groupby(
        ["modelo", "escenario"]
    )
    .size()
)


print("\nValores faltantes windspeed:")

print(
    df_viento["windspeed"]
    .isna()
    .sum()
)


print("\nValores faltantes winddir:")

print(
    df_viento["winddir"]
    .isna()
    .sum()
)


duplicados_viento = (
    df_viento
    .duplicated(
        subset=[
            "fecha",
            "modelo",
            "escenario"
        ]
    )
    .sum()
)


print(
    "\nDuplicados "
    "fecha-modelo-escenario:"
)

print(duplicados_viento)


# ============================================================
# GUARDAR VIENTO
# ============================================================

ARCHIVO_VIENTO = (
    CARPETA_SALIDA
    / "valparaiso_viento.parquet"
)


print("\nGuardando:")
print(ARCHIVO_VIENTO.resolve())


df_viento.to_parquet(
    ARCHIVO_VIENTO,
    engine="pyarrow",
    compression="snappy",
    index=False
)


print("\nArchivo de viento guardado correctamente.")


# ============================================================
# PARTE C
# VALIDAR QUE Hm0 DEL CSV Y DEL PKL SIGUEN COINCIDIENDO
# ============================================================

print("\n" + "=" * 80)
print("PARTE C - VALIDACIÓN Hm0 PKL vs CSV")
print("=" * 80)


hm0_validacion = df_hm0[
    [
        "fecha",
        "modelo",
        "escenario",
        "Hm0 [m]"
    ]
].copy()


viento_validacion = df_viento[
    [
        "fecha",
        "modelo",
        "escenario",
        "wavehmo"
    ]
].copy()


comparacion = pd.merge(
    hm0_validacion,
    viento_validacion,
    on=[
        "fecha",
        "modelo",
        "escenario"
    ],
    how="inner"
)


comparacion["diferencia"] = (
    comparacion["Hm0 [m]"]
    -
    comparacion["wavehmo"]
)


# ============================================================
# RESUMEN DE VALIDACIÓN POR MODELO Y ESCENARIO
# ============================================================

def calcular_validacion(grupo):

    datos = grupo[
        [
            "Hm0 [m]",
            "wavehmo"
        ]
    ].dropna()


    if len(datos) == 0:

        return pd.Series(
            {
                "N": 0,
                "MAE": np.nan,
                "RMSE": np.nan,
                "Diferencia_maxima": np.nan
            }
        )


    diferencia = (
        datos["Hm0 [m]"]
        -
        datos["wavehmo"]
    )


    return pd.Series(
        {
            "N": len(datos),

            "MAE":
                np.abs(diferencia).mean(),

            "RMSE":
                np.sqrt(
                    np.mean(
                        diferencia ** 2
                    )
                ),

            "Diferencia_maxima":
                np.abs(diferencia).max()
        }
    )


validacion = (
    comparacion
    .groupby(
        [
            "modelo",
            "escenario"
        ],
        observed=True
    )
    .apply(
        calcular_validacion,
        include_groups=False
    )
    .reset_index()
)


print("\nValidación completa:")

print(
    validacion
    .to_string(index=False)
)


# ============================================================
# GUARDAR VALIDACIÓN
# ============================================================

ARCHIVO_VALIDACION = (
    CARPETA_SALIDA
    / "validacion_hm0_viento.csv"
)


validacion.to_csv(
    ARCHIVO_VALIDACION,
    index=False
)


print("\nValidación guardada en:")

print(
    ARCHIVO_VALIDACION.resolve()
)


del comparacion
del hm0_validacion
del viento_validacion

gc.collect()


# ============================================================
# PARTE D
# CREAR EL DATASET MAESTRO
# ============================================================

print("\n" + "=" * 80)
print("PARTE D - CREACIÓN DEL DATASET MAESTRO")
print("=" * 80)


# Del dataset de viento necesitamos solamente las variables
# meteorológicas para la unión definitiva.

columnas_viento_maestro = df_viento[
    [
        "fecha",
        "modelo",
        "escenario",
        "windspeed",
        "winddir",
        "nodeNum",
        "modelo_csv"
    ]
].copy()


# ============================================================
# LEFT JOIN
# ============================================================

# Usamos LEFT JOIN para conservar TODOS los modelos de Hm0.
#
# Esto significa que HadGEM2-ES seguirá presente aunque
# no tenga viento disponible.

df_maestro = pd.merge(
    df_hm0,
    columnas_viento_maestro,
    on=[
        "fecha",
        "modelo",
        "escenario"
    ],
    how="left",
    validate="one_to_one"
)


# ============================================================
# INDICADOR DE DISPONIBILIDAD DE VIENTO
# ============================================================

df_maestro["Viento_disponible"] = (
    df_maestro["windspeed"]
    .notna()
)


# ============================================================
# REORDENAR COLUMNAS DEL DATASET FINAL
# ============================================================

df_maestro = df_maestro[
    [
        "fecha",

        "modelo",
        "escenario",

        "lon",
        "lat",

        "Hm0 [m]",
        "Tpeak [s]",
        "PWD [ N]",
        "MWD [ N]",
        "Tz [s]",
        "Tm10 [s]",
        "Tm01 [s]",

        "windspeed",
        "winddir",

        "Viento_disponible",

        "nodeNum",
        "modelo_csv",

        "Archivo_Origen"
    ]
].copy()


# ============================================================
# ORDENAR DATASET
# ============================================================

df_maestro = (
    df_maestro
    .sort_values(
        [
            "modelo",
            "escenario",
            "fecha"
        ]
    )
    .reset_index(drop=True)
)


# ============================================================
# VALIDACIONES DEL DATASET MAESTRO
# ============================================================

print("\nRegistros del dataset maestro:")

print(
    f"{len(df_maestro):,}"
)


print("\nModelos:")

print(
    df_maestro["modelo"]
    .value_counts()
)


print("\nEscenarios:")

print(
    df_maestro["escenario"]
    .value_counts()
)


print("\nDisponibilidad de viento:")

print(
    df_maestro["Viento_disponible"]
    .value_counts()
)


print("\nDisponibilidad de viento por modelo:")

disponibilidad_modelos = (
    df_maestro
    .groupby("modelo")
    .agg(
        N=("fecha", "size"),

        N_Hm0=(
            "Hm0 [m]",
            "count"
        ),

        N_viento=(
            "windspeed",
            "count"
        ),

        Fecha_inicial=(
            "fecha",
            "min"
        ),

        Fecha_final=(
            "fecha",
            "max"
        )
    )
)


print(
    disponibilidad_modelos
    .to_string()
)


# ============================================================
# VALORES FALTANTES DEL MAESTRO
# ============================================================

print("\n" + "-" * 80)
print("VALORES FALTANTES")
print("-" * 80)


print(
    df_maestro[
        [
            "Hm0 [m]",
            "windspeed",
            "winddir"
        ]
    ]
    .isna()
    .sum()
)


# ============================================================
# DUPLICADOS
# ============================================================

duplicados_maestro = (
    df_maestro
    .duplicated(
        subset=[
            "fecha",
            "modelo",
            "escenario"
        ]
    )
    .sum()
)


print(
    "\nDuplicados "
    "fecha-modelo-escenario:"
)

print(
    duplicados_maestro
)


# ============================================================
# GUARDAR DATASET MAESTRO
# ============================================================

ARCHIVO_MAESTRO = (
    CARPETA_SALIDA
    / "valparaiso_maestro.parquet"
)


print("\nGuardando archivo maestro:")

print(
    ARCHIVO_MAESTRO.resolve()
)


df_maestro.to_parquet(
    ARCHIVO_MAESTRO,
    engine="pyarrow",
    compression="snappy",
    index=False
)


print(
    "\nDataset maestro guardado correctamente."
)


# ============================================================
# PARTE E
# CREAR RESUMEN DEL DATASET
# ============================================================

print("\n" + "=" * 80)
print("PARTE E - RESUMEN DEL DATASET")
print("=" * 80)


resumen = (
    df_maestro
    .groupby(
        [
            "modelo",
            "escenario"
        ],
        observed=True
    )
    .agg(

        N=(
            "fecha",
            "size"
        ),

        Fecha_inicial=(
            "fecha",
            "min"
        ),

        Fecha_final=(
            "fecha",
            "max"
        ),

        N_Hm0=(
            "Hm0 [m]",
            "count"
        ),

        Hm0_faltantes=(
            "Hm0 [m]",
            lambda x: x.isna().sum()
        ),

        N_viento=(
            "windspeed",
            "count"
        ),

        Viento_faltantes=(
            "windspeed",
            lambda x: x.isna().sum()
        )

    )
    .reset_index()
)


print(
    resumen
    .to_string(index=False)
)


ARCHIVO_RESUMEN = (
    CARPETA_SALIDA
    / "resumen_dataset_maestro.csv"
)


resumen.to_csv(
    ARCHIVO_RESUMEN,
    index=False
)


# ============================================================
# MOSTRAR MUESTRA FINAL
# ============================================================

print("\n" + "=" * 80)
print("MUESTRA DEL DATASET FINAL")
print("=" * 80)


print(
    df_maestro[
        [
            "fecha",
            "modelo",
            "escenario",
            "Hm0 [m]",
            "windspeed",
            "winddir",
            "Viento_disponible"
        ]
    ]
    .head(20)
    .to_string(index=False)
)


# ============================================================
# TAMAÑO DE ARCHIVOS
# ============================================================

print("\n" + "=" * 80)
print("ARCHIVOS GENERADOS")
print("=" * 80)


archivos_generados = [
    ARCHIVO_HM0,
    ARCHIVO_VIENTO,
    ARCHIVO_MAESTRO,
    ARCHIVO_VALIDACION,
    ARCHIVO_RESUMEN
]


for archivo in archivos_generados:

    if archivo.exists():

        tamano_mb = (
            archivo.stat().st_size
            / 1024**2
        )

        print(
            f"\n{archivo.name}"
            f"\n   Tamaño: {tamano_mb:.2f} MB"
            f"\n   Ruta: {archivo.resolve()}"
        )


# ============================================================
# RESUMEN FINAL
# ============================================================

print("\n" + "=" * 80)
print("RESUMEN FINAL")
print("=" * 80)


print(
    f"\nNodo analizado:"
    f"\nlon = {LONGITUD}"
    f"\nlat = {LATITUD}"
)


print(
    f"\nRegistros Hm0: "
    f"{len(df_hm0):,}"
)


print(
    f"Registros viento: "
    f"{len(df_viento):,}"
)


print(
    f"Registros dataset maestro: "
    f"{len(df_maestro):,}"
)


print(
    "\nModelos con Hm0:"
)

for modelo in sorted(
    df_maestro["modelo"]
    .dropna()
    .unique()
):

    print(
        f" - {modelo}"
    )


print(
    "\nModelos con viento:"
)

modelos_con_viento = (
    df_maestro.loc[
        df_maestro[
            "Viento_disponible"
        ],
        "modelo"
    ]
    .drop_duplicates()
    .sort_values()
)


for modelo in modelos_con_viento:

    print(
        f" - {modelo}"
    )


print(
    "\nModelos SIN viento:"
)


modelos_sin_viento = (
    df_maestro
    .groupby("modelo")[
        "Viento_disponible"
    ]
    .any()
)


modelos_sin_viento = (
    modelos_sin_viento[
        ~modelos_sin_viento
    ]
    .index
)


for modelo in modelos_sin_viento:

    print(
        f" - {modelo}"
    )


print("\n" + "=" * 80)
print("PROCESAMIENTO FINALIZADO CORRECTAMENTE")
print("=" * 80)