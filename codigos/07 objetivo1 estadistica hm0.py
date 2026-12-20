import pandas as pd
import numpy as np
from pathlib import Path


# ============================================================
# CONFIGURACIÓN
# ============================================================

BASE = Path(__file__).resolve().parent

ARCHIVO_MAESTRO = (
    BASE
    / "data"
    / "processed"
    / "valparaiso_maestro.parquet"
)

CARPETA_SALIDA = (
    BASE
    / "data"
    / "processed"
    / "objetivo1_hm0"
)

CARPETA_SALIDA.mkdir(
    parents=True,
    exist_ok=True
)


# ============================================================
# ORDEN DE LOS ESCENARIOS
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
print("OBJETIVO 1 - ESTADÍSTICA DESCRIPTIVA DE Hm0")
print("=" * 80)

if not ARCHIVO_MAESTRO.exists():

    raise FileNotFoundError(
        f"\nNo se encontró el archivo maestro:\n"
        f"{ARCHIVO_MAESTRO.resolve()}"
    )


print("\nArchivo utilizado:")
print(ARCHIVO_MAESTRO.resolve())

print("\nCarpeta de resultados:")
print(CARPETA_SALIDA.resolve())


# ============================================================
# 1. CARGAR SOLAMENTE LAS COLUMNAS NECESARIAS
# ============================================================

print("\n" + "=" * 80)
print("1. CARGANDO DATOS")
print("=" * 80)


columnas = [
    "fecha",
    "modelo",
    "escenario",
    "Hm0 [m]"
]


df = pd.read_parquet(
    ARCHIVO_MAESTRO,
    columns=columnas
)


print("\nDatos cargados correctamente.")

print(f"\nRegistros totales: {len(df):,}")

print("\nColumnas:")
print(df.columns.tolist())


# ============================================================
# 2. VALIDACIÓN BÁSICA
# ============================================================

print("\n" + "=" * 80)
print("2. VALIDACIÓN BÁSICA")
print("=" * 80)


df["fecha"] = pd.to_datetime(
    df["fecha"],
    errors="coerce"
)


print("\nModelos encontrados:")

modelos = sorted(
    df["modelo"]
    .dropna()
    .unique()
)

for modelo in modelos:
    print(f" - {modelo}")


print("\nEscenarios encontrados:")

for escenario in df["escenario"].dropna().unique():
    print(f" - {escenario}")


print("\nCantidad de modelos:")
print(len(modelos))


print("\nValores faltantes de Hm0:")
print(
    df["Hm0 [m]"]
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
# 3. CREAR TABLA DE CONTROL DE DATOS
# ============================================================

print("\n" + "=" * 80)
print("3. CONTROL POR MODELO Y ESCENARIO")
print("=" * 80)


filas_control = []


for modelo in modelos:

    for escenario in ORDEN_ESCENARIOS:

        grupo = df[
            (df["modelo"] == modelo)
            &
            (df["escenario"] == escenario)
        ].copy()


        if grupo.empty:
            continue


        n_total = len(grupo)

        n_validos = (
            grupo["Hm0 [m]"]
            .notna()
            .sum()
        )

        n_faltantes = (
            grupo["Hm0 [m]"]
            .isna()
            .sum()
        )

        porcentaje_faltantes = (
            n_faltantes
            / n_total
            * 100
        )


        fecha_inicial = (
            grupo["fecha"]
            .min()
        )

        fecha_final = (
            grupo["fecha"]
            .max()
        )


        anos = (
            grupo["fecha"]
            .dt.year
            .nunique()
        )


        filas_control.append(
            {
                "Modelo": modelo,
                "Escenario": escenario,

                "N_total": n_total,
                "N_validos_Hm0": n_validos,
                "N_faltantes_Hm0": n_faltantes,

                "Porcentaje_faltantes_Hm0":
                    porcentaje_faltantes,

                "Fecha_inicial": fecha_inicial,
                "Fecha_final": fecha_final,

                "Cantidad_anos": anos
            }
        )


tabla_control = pd.DataFrame(
    filas_control
)


print(
    tabla_control
    .to_string(index=False)
)


# ============================================================
# GUARDAR CONTROL
# ============================================================

ARCHIVO_CONTROL = (
    CARPETA_SALIDA
    / "07_control_datos_hm0.csv"
)


tabla_control.to_csv(
    ARCHIVO_CONTROL,
    index=False
)


# ============================================================
# 4. FUNCIÓN DE ESTADÍSTICA DESCRIPTIVA
# ============================================================

def calcular_estadisticas(serie):

    """
    Calcula las principales estadísticas descriptivas
    necesarias para caracterizar la distribución empírica
    de Hm0.
    """

    x = serie.dropna()


    if len(x) == 0:

        return None


    media = x.mean()

    mediana = x.median()

    desviacion = x.std(ddof=1)

    varianza = x.var(ddof=1)


    minimo = x.min()

    maximo = x.max()


    p05 = x.quantile(0.05)

    p25 = x.quantile(0.25)

    p50 = x.quantile(0.50)

    p75 = x.quantile(0.75)

    p90 = x.quantile(0.90)

    p95 = x.quantile(0.95)

    p99 = x.quantile(0.99)


    iqr = p75 - p25

    rango = maximo - minimo


    if media != 0:

        coef_variacion = (
            desviacion
            / media
            * 100
        )

    else:

        coef_variacion = np.nan


    asimetria = x.skew()

    curtosis = x.kurt()


    return {

        "N": len(x),

        "Media_m": media,

        "Mediana_m": mediana,

        "Desv_est_m": desviacion,

        "Varianza_m2": varianza,

        "Min_m": minimo,

        "P05_m": p05,

        "P25_m": p25,

        "P50_m": p50,

        "P75_m": p75,

        "P90_m": p90,

        "P95_m": p95,

        "P99_m": p99,

        "Max_m": maximo,

        "IQR_m": iqr,

        "Rango_m": rango,

        "CV_pct": coef_variacion,

        "Asimetria": asimetria,

        "Curtosis_exceso": curtosis
    }


# ============================================================
# 5. ESTADÍSTICA POR MODELO Y ESCENARIO
# ============================================================

print("\n" + "=" * 80)
print("4. ESTADÍSTICA DESCRIPTIVA POR MODELO Y ESCENARIO")
print("=" * 80)


resultados = []


for modelo in modelos:

    for escenario in ORDEN_ESCENARIOS:

        grupo = df[
            (df["modelo"] == modelo)
            &
            (df["escenario"] == escenario)
        ]


        if grupo.empty:
            continue


        estadisticas = calcular_estadisticas(
            grupo["Hm0 [m]"]
        )


        if estadisticas is None:
            continue


        fila = {
            "Modelo": modelo,
            "Escenario": escenario
        }


        fila.update(
            estadisticas
        )


        resultados.append(
            fila
        )


tabla_estadistica = pd.DataFrame(
    resultados
)


# ============================================================
# ORDENAR ESCENARIOS
# ============================================================

tabla_estadistica["Escenario"] = pd.Categorical(
    tabla_estadistica["Escenario"],
    categories=ORDEN_ESCENARIOS,
    ordered=True
)


tabla_estadistica = (
    tabla_estadistica
    .sort_values(
        [
            "Modelo",
            "Escenario"
        ]
    )
    .reset_index(drop=True)
)


# ============================================================
# MOSTRAR TABLA RESUMIDA
# ============================================================

columnas_terminal = [

    "Modelo",
    "Escenario",
    "N",

    "Media_m",
    "Mediana_m",

    "Desv_est_m",

    "P90_m",
    "P95_m",
    "P99_m",

    "Max_m"
]


print(
    tabla_estadistica[
        columnas_terminal
    ]
    .round(4)
    .to_string(index=False)
)


# ============================================================
# GUARDAR TABLA COMPLETA
# ============================================================

ARCHIVO_ESTADISTICA = (
    CARPETA_SALIDA
    / "07_estadistica_hm0_modelo_escenario.csv"
)


tabla_estadistica.to_csv(
    ARCHIVO_ESTADISTICA,
    index=False
)


# ============================================================
# 6. SÍNTESIS MULTIMODELO
# ============================================================

print("\n" + "=" * 80)
print("5. SÍNTESIS MULTIMODELO")
print("=" * 80)


# IMPORTANTE:
#
# Aquí NO juntamos todas las observaciones de los seis modelos.
#
# Primero cada modelo ya produjo una estadística.
# Ahora sintetizamos esas seis estimaciones.
#
# De esta manera cada modelo tiene el mismo peso.


metricas_sintesis = [

    "Media_m",
    "Mediana_m",

    "Desv_est_m",

    "P90_m",
    "P95_m",
    "P99_m",

    "Max_m"
]


filas_sintesis = []


for escenario in ORDEN_ESCENARIOS:

    datos_escenario = tabla_estadistica[
        tabla_estadistica["Escenario"]
        ==
        escenario
    ]


    if datos_escenario.empty:
        continue


    fila = {

        "Escenario": escenario,

        "N_modelos":
            datos_escenario["Modelo"]
            .nunique()
    }


    for metrica in metricas_sintesis:

        valores = (
            datos_escenario[metrica]
            .dropna()
        )


        fila[
            f"{metrica}_Promedio_modelos"
        ] = valores.mean()


        fila[
            f"{metrica}_Mediana_modelos"
        ] = valores.median()


        fila[
            f"{metrica}_Desv_entre_modelos"
        ] = valores.std(ddof=1)


        fila[
            f"{metrica}_Min_modelos"
        ] = valores.min()


        fila[
            f"{metrica}_Max_modelos"
        ] = valores.max()


    filas_sintesis.append(
        fila
    )


tabla_sintesis = pd.DataFrame(
    filas_sintesis
)


# ============================================================
# MOSTRAR SÍNTESIS PRINCIPAL
# ============================================================

columnas_sintesis_terminal = [

    "Escenario",
    "N_modelos",

    "Media_m_Promedio_modelos",

    "Mediana_m_Promedio_modelos",

    "P95_m_Promedio_modelos",

    "P99_m_Promedio_modelos",

    "Max_m_Promedio_modelos"
]


print(
    tabla_sintesis[
        columnas_sintesis_terminal
    ]
    .round(4)
    .to_string(index=False)
)


# ============================================================
# GUARDAR SÍNTESIS
# ============================================================

ARCHIVO_SINTESIS = (
    CARPETA_SALIDA
    / "07_sintesis_multimodelo_hm0.csv"
)


tabla_sintesis.to_csv(
    ARCHIVO_SINTESIS,
    index=False
)


# ============================================================
# 7. CAMBIOS ENTRE ESCENARIOS
# ============================================================

print("\n" + "=" * 80)
print("6. CAMBIOS RESPECTO DEL PERÍODO HISTÓRICO")
print("=" * 80)


# Elegimos las métricas que tienen mayor interés
# para interpretar cambios en la distribución de Hm0.


metricas_cambio = {

    "Media_m": "Media",

    "Mediana_m": "Mediana",

    "Desv_est_m": "Desv_est",

    "P90_m": "P90",

    "P95_m": "P95",

    "P99_m": "P99"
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

    datos_modelo = tabla_estadistica[
        tabla_estadistica["Modelo"]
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


    historico = historico.iloc[0]


    for escenario_futuro, nombre_comparacion in comparaciones:

        futuro = datos_modelo[
            datos_modelo["Escenario"]
            ==
            escenario_futuro
        ]


        if futuro.empty:
            continue


        futuro = futuro.iloc[0]


        fila = {

            "Modelo": modelo,

            "Comparacion":
                nombre_comparacion,

            "Escenario_futuro":
                escenario_futuro
        }


        for columna, nombre in metricas_cambio.items():

            valor_hist = historico[
                columna
            ]

            valor_futuro = futuro[
                columna
            ]


            cambio_absoluto = (
                valor_futuro
                -
                valor_hist
            )


            if valor_hist != 0:

                cambio_porcentual = (
                    cambio_absoluto
                    /
                    valor_hist
                    *
                    100
                )

            else:

                cambio_porcentual = np.nan


            fila[
                f"Delta_{nombre}_m"
            ] = cambio_absoluto


            fila[
                f"Delta_{nombre}_pct"
            ] = cambio_porcentual


        filas_cambios.append(
            fila
        )


tabla_cambios = pd.DataFrame(
    filas_cambios
)


# ============================================================
# MOSTRAR CAMBIOS PRINCIPALES
# ============================================================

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


# ============================================================
# GUARDAR CAMBIOS POR MODELO
# ============================================================

ARCHIVO_CAMBIOS = (
    CARPETA_SALIDA
    / "07_cambios_hm0_por_modelo.csv"
)


tabla_cambios.to_csv(
    ARCHIVO_CAMBIOS,
    index=False
)


# ============================================================
# 8. SÍNTESIS DE CAMBIOS ENTRE MODELOS
# ============================================================

print("\n" + "=" * 80)
print("7. SÍNTESIS MULTIMODELO DE LOS CAMBIOS")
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

        "Comparacion": comparacion,

        "N_modelos":
            grupo["Modelo"]
            .nunique()
    }


    for metrica in metricas_delta:

        valores = grupo[
            metrica
        ].dropna()


        fila[
            f"{metrica}_Promedio"
        ] = valores.mean()


        fila[
            f"{metrica}_Mediana"
        ] = valores.median()


        fila[
            f"{metrica}_Desv"
        ] = valores.std(ddof=1)


        fila[
            f"{metrica}_Min"
        ] = valores.min()


        fila[
            f"{metrica}_Max"
        ] = valores.max()


    filas_sintesis_cambios.append(
        fila
    )


tabla_sintesis_cambios = pd.DataFrame(
    filas_sintesis_cambios
)


# ============================================================
# MOSTRAR SÍNTESIS DE CAMBIOS
# ============================================================

columnas_sintesis_cambios_terminal = [

    "Comparacion",
    "N_modelos",

    "Delta_Media_pct_Promedio",

    "Delta_Mediana_pct_Promedio",

    "Delta_P95_pct_Promedio",

    "Delta_P99_pct_Promedio"
]


print(
    tabla_sintesis_cambios[
        columnas_sintesis_cambios_terminal
    ]
    .round(3)
    .to_string(index=False)
)


# ============================================================
# GUARDAR SÍNTESIS DE CAMBIOS
# ============================================================

ARCHIVO_SINTESIS_CAMBIOS = (
    CARPETA_SALIDA
    / "07_sintesis_cambios_hm0.csv"
)


tabla_sintesis_cambios.to_csv(
    ARCHIVO_SINTESIS_CAMBIOS,
    index=False
)


# ============================================================
# 9. MOSTRAR EXPLICACIÓN DE LAS MÉTRICAS
# ============================================================

print("\n" + "=" * 80)
print("8. SIGNIFICADO DE LAS PRINCIPALES MÉTRICAS")
print("=" * 80)


print(
    """
Media:
    Altura significativa promedio del oleaje.

Mediana:
    Valor que divide las observaciones en dos mitades.
    El 50 % de los datos se encuentra por debajo y
    el 50 % por encima.

Desviación estándar:
    Indica cuánto varía Hm0 alrededor de su media.

P90:
    El 90 % de los valores de Hm0 es menor o igual
    a este valor.

P95:
    El 95 % de los valores de Hm0 es menor o igual
    a este valor.
    Es especialmente útil para estudiar oleaje alto.

P99:
    El 99 % de los valores de Hm0 es menor o igual
    a este valor.
    Representa la zona superior de la distribución.

IQR:
    Diferencia entre P75 y P25.
    Mide la dispersión del 50 % central de los datos.

CV:
    Coeficiente de variación.
    Expresa la desviación estándar como porcentaje
    de la media.

Asimetría:
    Indica si la distribución se extiende más hacia
    valores altos o bajos.

Curtosis de exceso:
    Describe el peso de las colas respecto de una
    distribución normal.
"""
)


# ============================================================
# 10. ARCHIVOS GENERADOS
# ============================================================

print("\n" + "=" * 80)
print("9. ARCHIVOS GENERADOS")
print("=" * 80)


archivos_generados = [

    ARCHIVO_CONTROL,

    ARCHIVO_ESTADISTICA,

    ARCHIVO_SINTESIS,

    ARCHIVO_CAMBIOS,

    ARCHIVO_SINTESIS_CAMBIOS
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
# 11. RESUMEN FINAL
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
    f"{df['modelo'].nunique()}"
)


print(
    f"Escenarios analizados: "
    f"{df['escenario'].nunique()}"
)


print(
    f"Valores Hm0 faltantes: "
    f"{df['Hm0 [m]'].isna().sum()}"
)


print(
    "\nEl análisis descriptivo de Hm0 "
    "ha finalizado correctamente."
)


print(
    "\nSiguiente etapa:"
    "\n- interpretar estos resultados"
    "\n- identificar cambios relevantes"
    "\n- generar histogramas"
    "\n- generar ECDF"
    "\n- generar boxplots"
)


print("\n" + "=" * 80)
print("OBJETIVO 1 - ETAPA ESTADÍSTICA FINALIZADA")
print("=" * 80)