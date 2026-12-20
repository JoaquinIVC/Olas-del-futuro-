import pandas as pd
import numpy as np
from pathlib import Path
import re
import gc


# ============================================================
# CONFIGURACIÓN
# ============================================================

RUTA_PKL = Path("datos_consolidados.pkl")

CARPETA_VIENTO = Path("viento_offshore")

LONGITUD = -73.0
LATITUD = -33.0

CODIGO_UBICACION = "W0730S330"

CHUNKSIZE = 500_000


# ============================================================
# 1. COMPROBAR ARCHIVOS
# ============================================================

if not RUTA_PKL.exists():

    raise FileNotFoundError(
        f"No se encontró el PKL:\n{RUTA_PKL.resolve()}"
    )


if not CARPETA_VIENTO.exists():

    raise FileNotFoundError(
        f"No se encontró la carpeta:\n{CARPETA_VIENTO.resolve()}"
    )


archivos_csv = sorted(
    CARPETA_VIENTO.glob("*.csv")
)


print("=" * 80)
print("COMPARACIÓN PKL vs CSV ORIGINALES")
print("=" * 80)

print(f"\nPKL:")
print(RUTA_PKL.resolve())

print(f"\nCarpeta CSV:")
print(CARPETA_VIENTO.resolve())

print(f"\nCSV encontrados: {len(archivos_csv)}")

for archivo in archivos_csv:
    print(f" - {archivo.name}")


# ============================================================
# 2. CARGAR PKL
# ============================================================

print("\n" + "=" * 80)
print("CARGANDO PKL")
print("=" * 80)

print("\nEsto puede tardar porque el archivo ocupa varios GB...")

df_completo = pd.read_pickle(RUTA_PKL)

print("\nPKL cargado.")

print("Registros totales:")
print(f"{len(df_completo):,}")


# ============================================================
# 3. FILTRAR SOLAMENTE VALPARAÍSO + HISTÓRICO
# ============================================================

print("\n" + "=" * 80)
print("FILTRANDO PKL")
print("=" * 80)

mascara = (
    df_completo["Archivo_Origen"]
    .str.contains(CODIGO_UBICACION, na=False)
    &
    df_completo["Archivo_Origen"]
    .str.contains("_historical_", na=False)
)


df_pkl = df_completo.loc[
    mascara,
    [
        "Ano",
        "Mes",
        "Dia",
        "Hora",
        "Minuto",
        "Segundo",
        "Hm0 [m]",
        "Tpeak [s]",
        "Archivo_Origen"
    ]
].copy()


print("\nRegistros conservados:")
print(f"{len(df_pkl):,}")


# ============================================================
# 4. LIBERAR EL DATAFRAME GIGANTE DE MEMORIA
# ============================================================

del df_completo

gc.collect()

print("\nDataset completo eliminado de memoria.")


# ============================================================
# 5. CREAR FECHA EN EL PKL
# ============================================================

df_pkl["Time"] = pd.to_datetime(
    {
        "year": df_pkl["Ano"],
        "month": df_pkl["Mes"],
        "day": df_pkl["Dia"],
        "hour": df_pkl["Hora"],
        "minute": df_pkl["Minuto"],
        "second": df_pkl["Segundo"]
    }
)


# ============================================================
# 6. EXTRAER MODELO DEL NOMBRE DEL ARCHIVO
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


df_pkl["Modelo_PKL"] = (
    df_pkl["Archivo_Origen"]
    .apply(extraer_modelo)
)


print("\nModelos encontrados en el PKL:")

for modelo in sorted(df_pkl["Modelo_PKL"].unique()):
    print(f" - {modelo}")


# ============================================================
# 7. DEJAR SOLAMENTE COLUMNAS NECESARIAS
# ============================================================

df_pkl = df_pkl[
    [
        "Time",
        "Modelo_PKL",
        "Hm0 [m]",
        "Tpeak [s]"
    ]
].copy()


# ============================================================
# 8. COMPROBAR REGISTROS POR MODELO
# ============================================================

print("\n" + "=" * 80)
print("REGISTROS HISTÓRICOS PKL POR MODELO")
print("=" * 80)

print(
    df_pkl["Modelo_PKL"]
    .value_counts()
)


# ============================================================
# 9. FUNCIÓN PARA EXTRAER VALPARAÍSO DESDE CADA CSV
# ============================================================

def cargar_valparaiso_csv(ruta_csv):

    columnas = [
        "ModelScen",
        "Time",
        "TimeRange",
        "lon",
        "lat",
        "wavehmo",
        "waveTpeak"
    ]

    fragmentos = []

    filas_revisadas = 0
    filas_encontradas = 0

    print(f"\nLeyendo: {ruta_csv.name}")

    for chunk in pd.read_csv(
        ruta_csv,
        usecols=columnas,
        chunksize=CHUNKSIZE
    ):

        filas_revisadas += len(chunk)

        # Solamente:
        # ubicación Valparaíso
        # período histórico

        filtro = chunk[
            (chunk["lon"] == LONGITUD)
            &
            (chunk["lat"] == LATITUD)
            &
            (chunk["TimeRange"] == "his")
        ].copy()

        if not filtro.empty:

            fragmentos.append(filtro)

            filas_encontradas += len(filtro)


    print(
        f"   Filas revisadas: "
        f"{filas_revisadas:,}"
    )

    print(
        f"   Filas Valparaíso histórico: "
        f"{filas_encontradas:,}"
    )


    if len(fragmentos) == 0:
        return None


    resultado = pd.concat(
        fragmentos,
        ignore_index=True
    )


    resultado["Time"] = pd.to_datetime(
        resultado["Time"],
        format="%d-%b-%Y %H:%M:%S",
        errors="coerce"
    )


    return resultado


# ============================================================
# 10. COMPARAR CADA CSV CONTRA CADA MODELO DEL PKL
# ============================================================

resultados = []


modelos_pkl = sorted(
    df_pkl["Modelo_PKL"]
    .dropna()
    .unique()
)


print("\n" + "=" * 80)
print("INICIANDO COMPARACIONES")
print("=" * 80)


for ruta_csv in archivos_csv:

    df_csv = cargar_valparaiso_csv(
        ruta_csv
    )


    if df_csv is None:

        print(
            "   No se encontraron datos. "
            "Se omite."
        )

        continue


    modelos_csv = (
        df_csv["ModelScen"]
        .dropna()
        .unique()
    )


    if len(modelos_csv) > 0:
        nombre_modelo_csv = modelos_csv[0]
    else:
        nombre_modelo_csv = ruta_csv.stem


    print(
        f"   Modelo CSV detectado: "
        f"{nombre_modelo_csv}"
    )


    # --------------------------------------------------------
    # Comparar contra cada uno de los 6 modelos del PKL
    # --------------------------------------------------------

    for modelo_pkl in modelos_pkl:

        datos_pkl_modelo = df_pkl[
            df_pkl["Modelo_PKL"] == modelo_pkl
        ][
            [
                "Time",
                "Hm0 [m]",
                "Tpeak [s]"
            ]
        ].copy()


        comparacion = pd.merge(
            datos_pkl_modelo,
            df_csv[
                [
                    "Time",
                    "wavehmo",
                    "waveTpeak"
                ]
            ],
            on="Time",
            how="inner"
        )


        # ----------------------------------------------------
        # Hm0
        # ----------------------------------------------------

        hm0_validos = comparacion[
            [
                "Hm0 [m]",
                "wavehmo"
            ]
        ].dropna()


        if len(hm0_validos) > 0:

            diferencia_hm0 = (
                hm0_validos["Hm0 [m]"]
                -
                hm0_validos["wavehmo"]
            )


            mae_hm0 = (
                np.abs(diferencia_hm0)
                .mean()
            )


            max_hm0 = (
                np.abs(diferencia_hm0)
                .max()
            )


            rmse_hm0 = np.sqrt(
                np.mean(
                    diferencia_hm0 ** 2
                )
            )


        else:

            mae_hm0 = np.nan
            max_hm0 = np.nan
            rmse_hm0 = np.nan


        # ----------------------------------------------------
        # Tpeak
        # ----------------------------------------------------

        tpeak_validos = comparacion[
            [
                "Tpeak [s]",
                "waveTpeak"
            ]
        ].dropna()


        if len(tpeak_validos) > 0:

            diferencia_tpeak = (
                tpeak_validos["Tpeak [s]"]
                -
                tpeak_validos["waveTpeak"]
            )


            mae_tpeak = (
                np.abs(diferencia_tpeak)
                .mean()
            )


            max_tpeak = (
                np.abs(diferencia_tpeak)
                .max()
            )


        else:

            mae_tpeak = np.nan
            max_tpeak = np.nan


        # ----------------------------------------------------
        # Guardar resultado
        # ----------------------------------------------------

        resultados.append(
            {
                "Archivo_CSV": ruta_csv.name,

                "Modelo_CSV": nombre_modelo_csv,

                "Modelo_PKL": modelo_pkl,

                "N_comun": len(comparacion),

                "N_Hm0_validos": len(hm0_validos),

                "MAE_Hm0": mae_hm0,

                "RMSE_Hm0": rmse_hm0,

                "MAX_Hm0": max_hm0,

                "MAE_Tpeak": mae_tpeak,

                "MAX_Tpeak": max_tpeak
            }
        )


    del df_csv

    gc.collect()


# ============================================================
# 11. CREAR TABLA DE RESULTADOS
# ============================================================

resultados = pd.DataFrame(
    resultados
)


# Crear una métrica sencilla para ordenar coincidencias

resultados["Score"] = (
    resultados["MAE_Hm0"].fillna(np.inf)
    +
    resultados["MAE_Tpeak"].fillna(np.inf)
)


# ============================================================
# 12. MOSTRAR MEJOR COINCIDENCIA PARA CADA CSV
# ============================================================

print("\n" + "=" * 80)
print("MEJOR COINCIDENCIA PARA CADA CSV")
print("=" * 80)


mejores = (
    resultados
    .sort_values(
        [
            "Modelo_CSV",
            "Score"
        ]
    )
    .groupby(
        "Modelo_CSV",
        as_index=False
    )
    .first()
)


columnas_mostrar = [
    "Modelo_CSV",
    "Modelo_PKL",
    "N_comun",
    "MAE_Hm0",
    "MAX_Hm0",
    "MAE_Tpeak",
    "MAX_Tpeak",
    "Score"
]


print(
    mejores[columnas_mostrar]
    .to_string(index=False)
)


# ============================================================
# 13. DETERMINAR SI LA COINCIDENCIA ES PRÁCTICAMENTE EXACTA
# ============================================================

TOLERANCIA = 1e-6


mejores["Coincidencia_exacta"] = (
    (mejores["MAE_Hm0"] < TOLERANCIA)
    &
    (mejores["MAE_Tpeak"] < TOLERANCIA)
)


print("\n" + "=" * 80)
print("VALIDACIÓN DE COINCIDENCIAS")
print("=" * 80)


for _, fila in mejores.iterrows():

    print(
        f"\n{fila['Modelo_CSV']} "
        f"-> "
        f"{fila['Modelo_PKL']}"
    )

    print(
        f"MAE Hm0: "
        f"{fila['MAE_Hm0']:.12f}"
    )

    print(
        f"MAE Tpeak: "
        f"{fila['MAE_Tpeak']:.12f}"
    )

    if fila["Coincidencia_exacta"]:

        print(
            "RESULTADO: "
            "COINCIDENCIA PRÁCTICAMENTE EXACTA"
        )

    else:

        print(
            "RESULTADO: "
            "NO ES UNA COINCIDENCIA EXACTA"
        )


# ============================================================
# 14. MOSTRAR LAS 3 MEJORES OPCIONES POR CSV
# ============================================================

print("\n" + "=" * 80)
print("TRES MEJORES CANDIDATOS POR CSV")
print("=" * 80)


for modelo_csv in resultados["Modelo_CSV"].unique():

    print(
        f"\n--- {modelo_csv} ---"
    )


    ranking = (
        resultados[
            resultados["Modelo_CSV"]
            ==
            modelo_csv
        ]
        .sort_values("Score")
        .head(3)
    )


    print(
        ranking[
            [
                "Modelo_PKL",
                "MAE_Hm0",
                "MAE_Tpeak",
                "Score"
            ]
        ]
        .to_string(index=False)
    )


# ============================================================
# 15. GUARDAR RESULTADOS
# ============================================================

CARPETA_SALIDA = Path(
    "data/processed"
)

CARPETA_SALIDA.mkdir(
    parents=True,
    exist_ok=True
)


ARCHIVO_RESULTADOS = (
    CARPETA_SALIDA
    /
    "comparacion_modelos_pkl_csv.csv"
)


resultados.to_csv(
    ARCHIVO_RESULTADOS,
    index=False
)


print("\n" + "=" * 80)
print("RESULTADOS GUARDADOS")
print("=" * 80)

print(
    f"\n{ARCHIVO_RESULTADOS.resolve()}"
)


# ============================================================
# 16. FIN
# ============================================================

print("\n" + "=" * 80)
print("FIN DE LA COMPARACIÓN")
print("=" * 80)