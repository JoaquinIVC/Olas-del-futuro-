import pandas as pd
import numpy as np
from pathlib import Path


# ============================================================
# CONFIGURACIÓN
# ============================================================

BASE = Path(__file__).resolve().parent.parent


ARCHIVO_VIENTO = (
    BASE
    / "data"
    / "processed"
    / "valparaiso_viento.parquet"
)


CARPETA_SALIDA = (
    BASE
    / "data"
    / "processed"
    / "objetivo1_viento"
)


CARPETA_SALIDA.mkdir(
    parents=True,
    exist_ok=True
)


# ============================================================
# ORDEN DE ESCENARIOS
# ============================================================

ORDEN_ESCENARIOS = [
    "Historical",
    "Mid RCP8.5",
    "End RCP8.5"
]


# ============================================================
# COMPROBAR ARCHIVO
# ============================================================

print("=" * 80)
print("OBJETIVO 1 - ESTADÍSTICA DESCRIPTIVA DEL VIENTO")
print("=" * 80)


if not ARCHIVO_VIENTO.exists():

    raise FileNotFoundError(
        f"\nNo se encontró el archivo:\n"
        f"{ARCHIVO_VIENTO.resolve()}"
    )


print("\nArchivo utilizado:")
print(ARCHIVO_VIENTO.resolve())


print("\nCarpeta de resultados:")
print(CARPETA_SALIDA.resolve())


# ============================================================
# 1. CARGAR DATOS
# ============================================================

print("\n" + "=" * 80)
print("1. CARGANDO DATOS")
print("=" * 80)


columnas = [
    "fecha",
    "modelo",
    "escenario",
    "windspeed",
    "winddir"
]


df = pd.read_parquet(
    ARCHIVO_VIENTO,
    columns=columnas
)


print("\nDatos cargados correctamente.")


print(
    f"\nRegistros totales: "
    f"{len(df):,}"
)


print("\nColumnas:")

print(
    df.columns.tolist()
)


# ============================================================
# CONVERTIR FECHA
# ============================================================

df["fecha"] = pd.to_datetime(
    df["fecha"],
    errors="coerce"
)


# ============================================================
# MODELOS
# ============================================================

modelos = sorted(
    df["modelo"]
    .dropna()
    .unique()
)


print("\nModelos encontrados:")

for modelo in modelos:

    print(
        f" - {modelo}"
    )


print(
    f"\nCantidad de modelos: "
    f"{len(modelos)}"
)


print("\nEscenarios encontrados:")

for escenario in df[
    "escenario"
].dropna().unique():

    print(
        f" - {escenario}"
    )


# ============================================================
# 2. VALIDACIÓN BÁSICA
# ============================================================

print("\n" + "=" * 80)
print("2. VALIDACIÓN BÁSICA")
print("=" * 80)


print("\nValores faltantes windspeed:")

print(
    df["windspeed"]
    .isna()
    .sum()
)


print("\nValores faltantes winddir:")

print(
    df["winddir"]
    .isna()
    .sum()
)


print("\nFechas inválidas:")

print(
    df["fecha"]
    .isna()
    .sum()
)


# ============================================================
# COMPROBAR RANGO DE DIRECCIÓN
# ============================================================

print("\nRango de winddir:")

print(
    f"Mínimo = "
    f"{df['winddir'].min():.6f}"
)

print(
    f"Máximo = "
    f"{df['winddir'].max():.6f}"
)


fuera_rango = (
    (
        df["winddir"] < 0
    )
    |
    (
        df["winddir"] >= 360
    )
).sum()


print(
    "\nValores winddir fuera del rango "
    "[0, 360):"
)

print(
    fuera_rango
)


# ============================================================
# 3. CONTROL POR MODELO Y ESCENARIO
# ============================================================

print("\n" + "=" * 80)
print("3. CONTROL POR MODELO Y ESCENARIO")
print("=" * 80)


filas_control = []


for modelo in modelos:

    for escenario in ORDEN_ESCENARIOS:

        grupo = df[
            (
                df["modelo"]
                ==
                modelo
            )
            &
            (
                df["escenario"]
                ==
                escenario
            )
        ].copy()


        if grupo.empty:

            continue


        n_total = len(
            grupo
        )


        n_windspeed = (
            grupo["windspeed"]
            .notna()
            .sum()
        )


        n_winddir = (
            grupo["winddir"]
            .notna()
            .sum()
        )


        faltantes_windspeed = (
            grupo["windspeed"]
            .isna()
            .sum()
        )


        faltantes_winddir = (
            grupo["winddir"]
            .isna()
            .sum()
        )


        fecha_inicial = (
            grupo["fecha"]
            .min()
        )


        fecha_final = (
            grupo["fecha"]
            .max()
        )


        cantidad_anos = (
            grupo["fecha"]
            .dt.year
            .nunique()
        )


        filas_control.append(
            {

                "Modelo":
                    modelo,

                "Escenario":
                    escenario,

                "N_total":
                    n_total,

                "N_windspeed":
                    n_windspeed,

                "N_winddir":
                    n_winddir,

                "Faltantes_windspeed":
                    faltantes_windspeed,

                "Faltantes_winddir":
                    faltantes_winddir,

                "Fecha_inicial":
                    fecha_inicial,

                "Fecha_final":
                    fecha_final,

                "Cantidad_anos":
                    cantidad_anos
            }
        )


tabla_control = pd.DataFrame(
    filas_control
)


print(
    tabla_control
    .to_string(index=False)
)


ARCHIVO_CONTROL = (
    CARPETA_SALIDA
    / "09_control_datos_viento.csv"
)


tabla_control.to_csv(
    ARCHIVO_CONTROL,
    index=False
)


# ============================================================
# 4. FUNCIÓN ESTADÍSTICA DE WINDSPEED
# ============================================================

def calcular_estadisticas_windspeed(serie):

    """
    Estadística descriptiva convencional
    para velocidad del viento.
    """

    x = (
        serie
        .dropna()
    )


    if len(x) == 0:

        return None


    media = (
        x.mean()
    )


    mediana = (
        x.median()
    )


    desviacion = (
        x.std(
            ddof=1
        )
    )


    varianza = (
        x.var(
            ddof=1
        )
    )


    minimo = (
        x.min()
    )


    maximo = (
        x.max()
    )


    p05 = (
        x.quantile(
            0.05
        )
    )


    p25 = (
        x.quantile(
            0.25
        )
    )


    p50 = (
        x.quantile(
            0.50
        )
    )


    p75 = (
        x.quantile(
            0.75
        )
    )


    p90 = (
        x.quantile(
            0.90
        )
    )


    p95 = (
        x.quantile(
            0.95
        )
    )


    p99 = (
        x.quantile(
            0.99
        )
    )


    iqr = (
        p75
        -
        p25
    )


    rango = (
        maximo
        -
        minimo
    )


    if media != 0:

        cv = (
            desviacion
            /
            media
            *
            100
        )

    else:

        cv = np.nan


    asimetria = (
        x.skew()
    )


    curtosis = (
        x.kurt()
    )


    return {

        "N":
            len(x),

        "Media":
            media,

        "Mediana":
            mediana,

        "Desv_est":
            desviacion,

        "Varianza":
            varianza,

        "Min":
            minimo,

        "P05":
            p05,

        "P25":
            p25,

        "P50":
            p50,

        "P75":
            p75,

        "P90":
            p90,

        "P95":
            p95,

        "P99":
            p99,

        "Max":
            maximo,

        "IQR":
            iqr,

        "Rango":
            rango,

        "CV_pct":
            cv,

        "Asimetria":
            asimetria,

        "Curtosis_exceso":
            curtosis
    }


# ============================================================
# 5. ESTADÍSTICA WINDSPEED POR MODELO Y ESCENARIO
# ============================================================

print("\n" + "=" * 80)
print("4. ESTADÍSTICA DE WINDSPEED POR MODELO Y ESCENARIO")
print("=" * 80)


filas_windspeed = []


for modelo in modelos:

    for escenario in ORDEN_ESCENARIOS:

        serie = df.loc[
            (
                df["modelo"]
                ==
                modelo
            )
            &
            (
                df["escenario"]
                ==
                escenario
            ),
            "windspeed"
        ]


        if serie.empty:

            continue


        estadisticas = (
            calcular_estadisticas_windspeed(
                serie
            )
        )


        if estadisticas is None:

            continue


        fila = {

            "Modelo":
                modelo,

            "Escenario":
                escenario
        }


        fila.update(
            estadisticas
        )


        filas_windspeed.append(
            fila
        )


tabla_windspeed = pd.DataFrame(
    filas_windspeed
)


tabla_windspeed["Escenario"] = pd.Categorical(
    tabla_windspeed["Escenario"],
    categories=ORDEN_ESCENARIOS,
    ordered=True
)


tabla_windspeed = (
    tabla_windspeed
    .sort_values(
        [
            "Modelo",
            "Escenario"
        ]
    )
    .reset_index(drop=True)
)


# ============================================================
# MOSTRAR RESUMEN
# ============================================================

columnas_terminal = [

    "Modelo",

    "Escenario",

    "N",

    "Media",

    "Mediana",

    "Desv_est",

    "P90",

    "P95",

    "P99",

    "Max"
]


print(
    tabla_windspeed[
        columnas_terminal
    ]
    .round(4)
    .to_string(index=False)
)


ARCHIVO_WINDSPEED = (
    CARPETA_SALIDA
    / "09_estadistica_windspeed_modelo_escenario.csv"
)


tabla_windspeed.to_csv(
    ARCHIVO_WINDSPEED,
    index=False
)


# ============================================================
# 6. SÍNTESIS MULTIMODELO DE WINDSPEED
# ============================================================

print("\n" + "=" * 80)
print("5. SÍNTESIS MULTIMODELO DE WINDSPEED")
print("=" * 80)


# Igual que hicimos con Hm0:
#
# NO mezclamos directamente todas las observaciones.
#
# Primero cada modelo produce sus estadísticas.
# Luego sintetizamos las estadísticas de los 5 modelos.
#
# De esta manera cada modelo tiene el mismo peso.


metricas_sintesis = [

    "Media",

    "Mediana",

    "Desv_est",

    "P90",

    "P95",

    "P99",

    "Max"
]


filas_sintesis = []


for escenario in ORDEN_ESCENARIOS:

    datos = tabla_windspeed[
        tabla_windspeed["Escenario"]
        ==
        escenario
    ]


    if datos.empty:

        continue


    fila = {

        "Escenario":
            escenario,

        "N_modelos":
            datos["Modelo"]
            .nunique()
    }


    for metrica in metricas_sintesis:

        valores = (
            datos[metrica]
            .dropna()
        )


        fila[
            f"{metrica}_Promedio_modelos"
        ] = (
            valores.mean()
        )


        fila[
            f"{metrica}_Mediana_modelos"
        ] = (
            valores.median()
        )


        fila[
            f"{metrica}_Desv_entre_modelos"
        ] = (
            valores.std(
                ddof=1
            )
        )


        fila[
            f"{metrica}_Min_modelos"
        ] = (
            valores.min()
        )


        fila[
            f"{metrica}_Max_modelos"
        ] = (
            valores.max()
        )


    filas_sintesis.append(
        fila
    )


tabla_sintesis = pd.DataFrame(
    filas_sintesis
)


columnas_sintesis_terminal = [

    "Escenario",

    "N_modelos",

    "Media_Promedio_modelos",

    "Mediana_Promedio_modelos",

    "P90_Promedio_modelos",

    "P95_Promedio_modelos",

    "P99_Promedio_modelos"
]


print(
    tabla_sintesis[
        columnas_sintesis_terminal
    ]
    .round(4)
    .to_string(index=False)
)


ARCHIVO_SINTESIS_WINDSPEED = (
    CARPETA_SALIDA
    / "09_sintesis_multimodelo_windspeed.csv"
)


tabla_sintesis.to_csv(
    ARCHIVO_SINTESIS_WINDSPEED,
    index=False
)


# ============================================================
# 7. CAMBIOS DE WINDSPEED RESPECTO DEL HISTÓRICO
# ============================================================

print("\n" + "=" * 80)
print("6. CAMBIOS DE WINDSPEED RESPECTO DEL HISTÓRICO")
print("=" * 80)


metricas_cambio = {

    "Media":
        "Media",

    "Mediana":
        "Mediana",

    "Desv_est":
        "Desv_est",

    "P90":
        "P90",

    "P95":
        "P95",

    "P99":
        "P99"
}


comparaciones = [

    (
        "Mid RCP8.5",
        "Mid vs Historical"
    ),

    (
        "End RCP8.5",
        "End vs Historical"
    )
]


filas_cambios = []


for modelo in modelos:

    datos_modelo = tabla_windspeed[
        tabla_windspeed["Modelo"]
        ==
        modelo
    ]


    historico = datos_modelo[
        datos_modelo["Escenario"]
        ==
        "Historical"
    ]


    if historico.empty:

        continue


    historico = (
        historico.iloc[0]
    )


    for escenario_futuro, nombre_comparacion in comparaciones:

        futuro = datos_modelo[
            datos_modelo["Escenario"]
            ==
            escenario_futuro
        ]


        if futuro.empty:

            continue


        futuro = (
            futuro.iloc[0]
        )


        fila = {

            "Modelo":
                modelo,

            "Comparacion":
                nombre_comparacion,

            "Escenario_futuro":
                escenario_futuro
        }


        for columna, nombre in metricas_cambio.items():

            valor_hist = (
                historico[columna]
            )


            valor_futuro = (
                futuro[columna]
            )


            diferencia = (
                valor_futuro
                -
                valor_hist
            )


            if valor_hist != 0:

                cambio_pct = (
                    diferencia
                    /
                    valor_hist
                    *
                    100
                )

            else:

                cambio_pct = (
                    np.nan
                )


            fila[
                f"Delta_{nombre}"
            ] = (
                diferencia
            )


            fila[
                f"Delta_{nombre}_pct"
            ] = (
                cambio_pct
            )


        filas_cambios.append(
            fila
        )


tabla_cambios = pd.DataFrame(
    filas_cambios
)


columnas_cambios_terminal = [

    "Modelo",

    "Comparacion",

    "Delta_Media_pct",

    "Delta_Mediana_pct",

    "Delta_P90_pct",

    "Delta_P95_pct",

    "Delta_P99_pct"
]


print(
    tabla_cambios[
        columnas_cambios_terminal
    ]
    .round(3)
    .to_string(index=False)
)


ARCHIVO_CAMBIOS_WINDSPEED = (
    CARPETA_SALIDA
    / "09_cambios_windspeed_por_modelo.csv"
)


tabla_cambios.to_csv(
    ARCHIVO_CAMBIOS_WINDSPEED,
    index=False
)


# ============================================================
# 8. SÍNTESIS MULTIMODELO DE LOS CAMBIOS
# ============================================================

print("\n" + "=" * 80)
print("7. SÍNTESIS MULTIMODELO DE CAMBIOS DE WINDSPEED")
print("=" * 80)


metricas_delta = [

    "Delta_Media_pct",

    "Delta_Mediana_pct",

    "Delta_Desv_est_pct",

    "Delta_P90_pct",

    "Delta_P95_pct",

    "Delta_P99_pct"
]


filas_sintesis_cambios = []


for comparacion in tabla_cambios[
    "Comparacion"
].unique():

    grupo = tabla_cambios[
        tabla_cambios["Comparacion"]
        ==
        comparacion
    ]


    fila = {

        "Comparacion":
            comparacion,

        "N_modelos":
            grupo["Modelo"]
            .nunique()
    }


    for metrica in metricas_delta:

        valores = (
            grupo[metrica]
            .dropna()
        )


        fila[
            f"{metrica}_Promedio"
        ] = (
            valores.mean()
        )


        fila[
            f"{metrica}_Mediana"
        ] = (
            valores.median()
        )


        fila[
            f"{metrica}_Desv"
        ] = (
            valores.std(
                ddof=1
            )
        )


        fila[
            f"{metrica}_Min"
        ] = (
            valores.min()
        )


        fila[
            f"{metrica}_Max"
        ] = (
            valores.max()
        )


    filas_sintesis_cambios.append(
        fila
    )


tabla_sintesis_cambios = pd.DataFrame(
    filas_sintesis_cambios
)


columnas_sintesis_cambios = [

    "Comparacion",

    "N_modelos",

    "Delta_Media_pct_Promedio",

    "Delta_Mediana_pct_Promedio",

    "Delta_P90_pct_Promedio",

    "Delta_P95_pct_Promedio",

    "Delta_P99_pct_Promedio"
]


print(
    tabla_sintesis_cambios[
        columnas_sintesis_cambios
    ]
    .round(3)
    .to_string(index=False)
)


ARCHIVO_SINTESIS_CAMBIOS = (
    CARPETA_SALIDA
    / "09_sintesis_cambios_windspeed.csv"
)


tabla_sintesis_cambios.to_csv(
    ARCHIVO_SINTESIS_CAMBIOS,
    index=False
)


# ============================================================
# 9. FUNCIONES DE ESTADÍSTICA CIRCULAR PARA WINDDIR
# ============================================================

def estadistica_circular(grados):

    """
    Calcula estadísticas circulares para una serie
    de direcciones expresadas en grados.

    No utiliza media aritmética convencional.

    Devuelve:

    - dirección media circular
    - longitud resultante media R
    - desviación estándar circular

    R toma valores entre 0 y 1:

    R cercano a 1:
        direcciones muy concentradas.

    R cercano a 0:
        direcciones muy dispersas o multimodales.
    """

    x = (
        grados
        .dropna()
        .to_numpy(
            dtype=float
        )
    )


    if len(x) == 0:

        return None


    # Normalizar direcciones al intervalo [0, 360)

    x = (
        x
        %
        360
    )


    # Convertir a radianes

    theta = np.deg2rad(
        x
    )


    # Componentes promedio

    C = (
        np.cos(theta)
        .mean()
    )


    S = (
        np.sin(theta)
        .mean()
    )


    # Longitud resultante media

    R = np.sqrt(
        C**2
        +
        S**2
    )


    # Dirección media circular

    angulo_medio = (
        np.arctan2(
            S,
            C
        )
    )


    direccion_media = (
        np.rad2deg(
            angulo_medio
        )
        %
        360
    )


    # Desviación estándar circular
    #
    # sqrt(-2 ln R)
    #
    # La fórmula se calcula en radianes
    # y luego se convierte a grados.

    if R > 0:

        desv_circular_rad = np.sqrt(
            -2
            *
            np.log(R)
        )


        desv_circular_deg = np.rad2deg(
            desv_circular_rad
        )

    else:

        desv_circular_deg = np.nan


    return {

        "N":
            len(x),

        "Direccion_media_circular_deg":
            direccion_media,

        "R_resultante":
            R,

        "Desv_circular_deg":
            desv_circular_deg,

        "Componente_cos_media":
            C,

        "Componente_sin_media":
            S
    }


# ============================================================
# 10. ESTADÍSTICA CIRCULAR POR MODELO Y ESCENARIO
# ============================================================

print("\n" + "=" * 80)
print("8. ESTADÍSTICA CIRCULAR DE WINDDIR")
print("=" * 80)


filas_direccion = []


for modelo in modelos:

    for escenario in ORDEN_ESCENARIOS:

        serie = df.loc[
            (
                df["modelo"]
                ==
                modelo
            )
            &
            (
                df["escenario"]
                ==
                escenario
            ),
            "winddir"
        ]


        if serie.empty:

            continue


        resultado = (
            estadistica_circular(
                serie
            )
        )


        if resultado is None:

            continue


        fila = {

            "Modelo":
                modelo,

            "Escenario":
                escenario
        }


        fila.update(
            resultado
        )


        filas_direccion.append(
            fila
        )


tabla_direccion = pd.DataFrame(
    filas_direccion
)


tabla_direccion["Escenario"] = pd.Categorical(
    tabla_direccion["Escenario"],
    categories=ORDEN_ESCENARIOS,
    ordered=True
)


tabla_direccion = (
    tabla_direccion
    .sort_values(
        [
            "Modelo",
            "Escenario"
        ]
    )
    .reset_index(drop=True)
)


print(
    tabla_direccion[
        [
            "Modelo",
            "Escenario",
            "N",
            "Direccion_media_circular_deg",
            "R_resultante",
            "Desv_circular_deg"
        ]
    ]
    .round(4)
    .to_string(index=False)
)


ARCHIVO_DIRECCION = (
    CARPETA_SALIDA
    / "09_estadistica_circular_winddir.csv"
)


tabla_direccion.to_csv(
    ARCHIVO_DIRECCION,
    index=False
)


# ============================================================
# 11. SÍNTESIS DE DIRECCIÓN ENTRE MODELOS
# ============================================================

print("\n" + "=" * 80)
print("9. SÍNTESIS MULTIMODELO DE WINDDIR")
print("=" * 80)


filas_sintesis_direccion = []


for escenario in ORDEN_ESCENARIOS:

    datos = tabla_direccion[
        tabla_direccion["Escenario"]
        ==
        escenario
    ]


    if datos.empty:

        continue


    # --------------------------------------------------------
    # Cada modelo tiene el mismo peso.
    #
    # Convertimos la dirección media de cada modelo
    # a un vector unitario.
    # --------------------------------------------------------

    theta_modelos = np.deg2rad(
        datos[
            "Direccion_media_circular_deg"
        ]
        .to_numpy()
    )


    C_modelos = (
        np.cos(
            theta_modelos
        )
        .mean()
    )


    S_modelos = (
        np.sin(
            theta_modelos
        )
        .mean()
    )


    R_entre_modelos = np.sqrt(
        C_modelos**2
        +
        S_modelos**2
    )


    direccion_media_modelos = (
        np.rad2deg(
            np.arctan2(
                S_modelos,
                C_modelos
            )
        )
        %
        360
    )


    filas_sintesis_direccion.append(
        {

            "Escenario":
                escenario,

            "N_modelos":
                datos[
                    "Modelo"
                ]
                .nunique(),

            "Direccion_media_circular_modelos_deg":
                direccion_media_modelos,

            "R_direccion_entre_modelos":
                R_entre_modelos,

            "R_interno_promedio":
                datos[
                    "R_resultante"
                ]
                .mean(),

            "Desv_circular_promedio_deg":
                datos[
                    "Desv_circular_deg"
                ]
                .mean(),

            "Direccion_media_min_modelos_deg":
                datos[
                    "Direccion_media_circular_deg"
                ]
                .min(),

            "Direccion_media_max_modelos_deg":
                datos[
                    "Direccion_media_circular_deg"
                ]
                .max()
        }
    )


tabla_sintesis_direccion = pd.DataFrame(
    filas_sintesis_direccion
)


print(
    tabla_sintesis_direccion
    .round(4)
    .to_string(index=False)
)


ARCHIVO_SINTESIS_DIRECCION = (
    CARPETA_SALIDA
    / "09_sintesis_multimodelo_winddir.csv"
)


tabla_sintesis_direccion.to_csv(
    ARCHIVO_SINTESIS_DIRECCION,
    index=False
)


# ============================================================
# 12. EXPLICACIÓN DE R
# ============================================================

print("\n" + "=" * 80)
print("10. INTERPRETACIÓN DE LA DIRECCIÓN")
print("=" * 80)


print(
    """
La dirección del viento es una variable circular.

Por eso NO se calculó:

- media aritmética convencional
- mediana convencional
- percentiles convencionales

para winddir.

Se utilizó la dirección media circular.


R_resultante:

    R cercano a 1
        indica que las direcciones se concentran
        fuertemente alrededor de una dirección.

    R intermedio
        indica dispersión moderada.

    R cercano a 0
        indica una distribución direccional muy
        dispersa o potencialmente multimodal.

IMPORTANTE:

Una dirección media circular por sí sola no describe
completamente la distribución del viento.

Por eso la siguiente etapa deberá incluir
gráficos direccionales, especialmente una
rosa de los vientos.
"""
)


# ============================================================
# 13. ARCHIVOS GENERADOS
# ============================================================

print("\n" + "=" * 80)
print("11. ARCHIVOS GENERADOS")
print("=" * 80)


archivos_generados = [

    ARCHIVO_CONTROL,

    ARCHIVO_WINDSPEED,

    ARCHIVO_SINTESIS_WINDSPEED,

    ARCHIVO_CAMBIOS_WINDSPEED,

    ARCHIVO_SINTESIS_CAMBIOS,

    ARCHIVO_DIRECCION,

    ARCHIVO_SINTESIS_DIRECCION
]


for archivo in archivos_generados:

    if archivo.exists():

        tamano_kb = (
            archivo.stat().st_size
            /
            1024
        )


        print(
            f"\n{archivo.name}"
            f"\n   Tamaño: {tamano_kb:.2f} KB"
            f"\n   Ruta: {archivo.resolve()}"
        )


# ============================================================
# 14. RESUMEN FINAL
# ============================================================

print("\n" + "=" * 80)
print("RESUMEN FINAL")
print("=" * 80)


print(
    f"\nRegistros analizados: "
    f"{len(df):,}"
)


print(
    f"Modelos analizados: "
    f"{len(modelos)}"
)


print(
    f"Escenarios analizados: "
    f"{df['escenario'].nunique()}"
)


print(
    f"Valores windspeed faltantes: "
    f"{df['windspeed'].isna().sum()}"
)


print(
    f"Valores winddir faltantes: "
    f"{df['winddir'].isna().sum()}"
)


print(
    "\nSe completó:"
    "\n- estadística descriptiva de windspeed"
    "\n- síntesis multimodelo de windspeed"
    "\n- cambios Mid y End respecto del histórico"
    "\n- estadística circular de winddir"
    "\n- síntesis direccional entre modelos"
)


print(
    "\nSiguiente etapa:"
    "\n- interpretar resultados de windspeed"
    "\n- interpretar estadística circular"
    "\n- generar histogramas y ECDF de windspeed"
    "\n- generar gráficos de percentiles"
    "\n- generar rosas de los vientos"
)


print("\n" + "=" * 80)
print("OBJETIVO 1 - ESTADÍSTICA DEL VIENTO FINALIZADA")
print("=" * 80)