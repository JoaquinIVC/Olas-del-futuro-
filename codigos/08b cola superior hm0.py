import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from pathlib import Path
import re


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
    / "graficos_08b"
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
# UMBRALES DE Hm0 QUE QUEREMOS ANALIZAR
# ============================================================

# Estos NO definen todavía "marejada".
# Solamente son niveles de referencia para estudiar
# empíricamente la cola superior de Hm0.

UMBRALES = [
    3.0,
    3.5,
    4.0,
    4.5,
    5.0
]


# ============================================================
# PERCENTILES DE LA COLA SUPERIOR
# ============================================================

PERCENTILES_COLA = {
    "P90_m": 0.90,
    "P95_m": 0.95,
    "P99_m": 0.99,
    "P995_m": 0.995,
    "P999_m": 0.999
}


# ============================================================
# RESOLUCIÓN DE FIGURAS
# ============================================================

DPI = 300


# ============================================================
# FUNCIONES AUXILIARES
# ============================================================

def limpiar_nombre_archivo(texto):

    texto = str(texto)

    texto = re.sub(
        r"[^A-Za-z0-9_-]+",
        "_",
        texto
    )

    return texto.strip("_")


def calcular_excedencia_empirica(serie):

    """
    Calcula la curva empírica de excedencia.

    El eje X representa Hm0.

    El eje Y representa aproximadamente:

        P(Hm0 > x)

    Se utiliza una posición de trazado que evita obtener
    exactamente probabilidad cero en el valor máximo.

    Esto permite representar correctamente la cola
    en escala logarítmica.
    """

    x = (
        serie
        .dropna()
        .to_numpy()
    )

    x = np.sort(x)

    n = len(x)

    if n == 0:

        return (
            np.array([]),
            np.array([])
        )


    # Rango ascendente:
    # 1, 2, ..., n

    rango = np.arange(
        1,
        n + 1
    )


    # Probabilidad empírica de excedencia.
    #
    # El valor mínimo será 1/(n+1),
    # nunca cero.

    prob_excedencia = (
        n - rango + 1
    ) / (
        n + 1
    )


    return (
        x,
        prob_excedencia
    )


# ============================================================
# COMPROBAR ARCHIVO
# ============================================================

print("=" * 80)
print("OBJETIVO 1 - ANÁLISIS DE LA COLA SUPERIOR DE Hm0")
print("=" * 80)


if not ARCHIVO_MAESTRO.exists():

    raise FileNotFoundError(
        f"\nNo se encontró el archivo:\n"
        f"{ARCHIVO_MAESTRO.resolve()}"
    )


print("\nArchivo utilizado:")
print(ARCHIVO_MAESTRO.resolve())

print("\nCarpeta de salida:")
print(CARPETA_SALIDA.resolve())


print(
    "\nIMPORTANTE:"
    "\nEste análisis sigue siendo completamente empírico."
    "\nNo se está ajustando GEV, GPD ni ninguna otra distribución."
)


# ============================================================
# 1. CARGAR DATOS
# ============================================================

print("\n" + "=" * 80)
print("1. CARGANDO DATOS")
print("=" * 80)


df = pd.read_parquet(
    ARCHIVO_MAESTRO,
    columns=[
        "fecha",
        "modelo",
        "escenario",
        "Hm0 [m]"
    ]
)


print(
    f"\nRegistros originales: "
    f"{len(df):,}"
)


faltantes = (
    df["Hm0 [m]"]
    .isna()
    .sum()
)


print(
    f"Valores Hm0 faltantes: "
    f"{faltantes:,}"
)


# ============================================================
# ELIMINAR ÚNICAMENTE LOS NaN
# ============================================================

df = df.dropna(
    subset=["Hm0 [m]"]
).copy()


print(
    f"Registros utilizados: "
    f"{len(df):,}"
)


modelos = sorted(
    df["modelo"]
    .unique()
)


print("\nModelos:")

for modelo in modelos:

    print(
        f" - {modelo}"
    )


# ============================================================
# 2. CALCULAR PERCENTILES DE COLA POR MODELO Y ESCENARIO
# ============================================================

print("\n" + "=" * 80)
print("2. PERCENTILES DE LA COLA SUPERIOR")
print("=" * 80)


filas_percentiles = []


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
            "Hm0 [m]"
        ].dropna()


        if serie.empty:

            continue


        fila = {
            "Modelo": modelo,
            "Escenario": escenario,
            "N": len(serie)
        }


        for nombre, q in PERCENTILES_COLA.items():

            fila[nombre] = (
                serie.quantile(q)
            )


        filas_percentiles.append(
            fila
        )


tabla_percentiles = pd.DataFrame(
    filas_percentiles
)


tabla_percentiles["Escenario"] = pd.Categorical(
    tabla_percentiles["Escenario"],
    categories=ORDEN_ESCENARIOS,
    ordered=True
)


tabla_percentiles = (
    tabla_percentiles
    .sort_values(
        [
            "Modelo",
            "Escenario"
        ]
    )
    .reset_index(drop=True)
)


print(
    tabla_percentiles
    .round(4)
    .to_string(index=False)
)


ARCHIVO_PERCENTILES = (
    CARPETA_SALIDA
    / "08b_percentiles_cola_hm0.csv"
)


tabla_percentiles.to_csv(
    ARCHIVO_PERCENTILES,
    index=False
)


# ============================================================
# 3. DEFINIR ZONA DE COLA PARA LOS GRÁFICOS
# ============================================================

print("\n" + "=" * 80)
print("3. DEFINIENDO ZONA DE COLA")
print("=" * 80)


# Para que todos los gráficos tengan la misma escala,
# utilizamos:
#
# límite inferior = menor P90 encontrado
# límite superior = mayor P99.9 encontrado


LIMITE_COLA_INFERIOR = (
    tabla_percentiles["P90_m"]
    .min()
)


LIMITE_COLA_SUPERIOR = (
    tabla_percentiles["P999_m"]
    .max()
)


# Agregar un pequeño margen visual

LIMITE_COLA_INFERIOR = (
    np.floor(
        LIMITE_COLA_INFERIOR
        * 10
    )
    /
    10
)


LIMITE_COLA_SUPERIOR = (
    np.ceil(
        LIMITE_COLA_SUPERIOR
        * 10
    )
    /
    10
)


print(
    f"\nZona de cola utilizada:"
    f"\n{LIMITE_COLA_INFERIOR:.2f} m"
    f" a "
    f"{LIMITE_COLA_SUPERIOR:.2f} m"
)


# ============================================================
# 4. CURVAS DE EXCEDENCIA POR MODELO
# ============================================================

print("\n" + "=" * 80)
print("4. CURVAS DE EXCEDENCIA POR MODELO")
print("=" * 80)


fig, axes = plt.subplots(
    2,
    3,
    figsize=(16, 10),
    sharex=True,
    sharey=True
)


axes = axes.flatten()


for i, modelo in enumerate(modelos):

    ax = axes[i]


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
            "Hm0 [m]"
        ]


        if serie.empty:

            continue


        x, prob = calcular_excedencia_empirica(
            serie
        )


        ax.plot(
            x,
            prob,
            linewidth=1.5,
            label=escenario
        )


    ax.set_title(
        modelo
    )


    ax.set_xlabel(
        "Hm0 [m]"
    )


    ax.set_ylabel(
        "Probabilidad de excedencia"
    )


    ax.set_xlim(
        LIMITE_COLA_INFERIOR,
        LIMITE_COLA_SUPERIOR
    )


    # Escala logarítmica:
    # permite observar mucho mejor probabilidades pequeñas.

    ax.set_yscale(
        "log"
    )


    ax.set_ylim(
        0.0005,
        0.15
    )


    ax.grid(
        alpha=0.25
    )


    ax.yaxis.set_major_formatter(
        PercentFormatter(
            xmax=1.0
        )
    )


# ============================================================
# LEYENDA GENERAL
# ============================================================

handles, labels = (
    axes[0]
    .get_legend_handles_labels()
)


fig.legend(
    handles,
    labels,
    loc="upper center",
    ncol=3,
    bbox_to_anchor=(
        0.5,
        0.96
    )
)


fig.suptitle(
    "Probabilidad empírica de excedencia de Hm0 por modelo",
    fontsize=15
)


fig.tight_layout(
    rect=[
        0,
        0,
        1,
        0.92
    ]
)


ARCHIVO_EXCEDENCIA_MODELOS = (
    CARPETA_SALIDA
    / "08b_excedencia_hm0_por_modelo.png"
)


fig.savefig(
    ARCHIVO_EXCEDENCIA_MODELOS,
    dpi=DPI,
    bbox_inches="tight"
)


plt.close(fig)


print("\nFigura guardada:")
print(ARCHIVO_EXCEDENCIA_MODELOS.resolve())


# ============================================================
# 5. ZOOM P90 - P99.9 POR MODELO
# ============================================================

print("\n" + "=" * 80)
print("5. ZOOM DE LA COLA P90 - P99.9")
print("=" * 80)


fig, axes = plt.subplots(
    2,
    3,
    figsize=(16, 10),
    sharex=True,
    sharey=True
)


axes = axes.flatten()


for i, modelo in enumerate(modelos):

    ax = axes[i]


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
            "Hm0 [m]"
        ]


        if serie.empty:

            continue


        x, prob = calcular_excedencia_empirica(
            serie
        )


        ax.plot(
            x,
            prob,
            linewidth=1.5,
            label=escenario
        )


    ax.set_title(
        modelo
    )


    ax.set_xlabel(
        "Hm0 [m]"
    )


    ax.set_ylabel(
        "Probabilidad de excedencia"
    )


    ax.set_xlim(
        LIMITE_COLA_INFERIOR,
        LIMITE_COLA_SUPERIOR
    )


    ax.set_yscale(
        "log"
    )


    # 10 % hasta 0.1 %
    #
    # aproximadamente entre P90 y P99.9

    ax.set_ylim(
        0.001,
        0.10
    )


    ax.grid(
        alpha=0.25
    )


    ax.yaxis.set_major_formatter(
        PercentFormatter(
            xmax=1.0
        )
    )


handles, labels = (
    axes[0]
    .get_legend_handles_labels()
)


fig.legend(
    handles,
    labels,
    loc="upper center",
    ncol=3,
    bbox_to_anchor=(
        0.5,
        0.96
    )
)


fig.suptitle(
    "Cola superior de Hm0: P90 a P99.9",
    fontsize=15
)


fig.tight_layout(
    rect=[
        0,
        0,
        1,
        0.92
    ]
)


ARCHIVO_ZOOM_COLA = (
    CARPETA_SALIDA
    / "08b_zoom_cola_hm0_por_modelo.png"
)


fig.savefig(
    ARCHIVO_ZOOM_COLA,
    dpi=DPI,
    bbox_inches="tight"
)


plt.close(fig)


print("\nFigura guardada:")
print(ARCHIVO_ZOOM_COLA.resolve())


# ============================================================
# 6. CURVAS DE EXCEDENCIA MULTIMODELO POR ESCENARIO
# ============================================================

print("\n" + "=" * 80)
print("6. EXCEDENCIA MULTIMODELO POR ESCENARIO")
print("=" * 80)


archivos_multimodelo = []


for escenario in ORDEN_ESCENARIOS:

    fig = plt.figure(
        figsize=(10, 7)
    )


    ax = plt.gca()


    for modelo in modelos:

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
            "Hm0 [m]"
        ]


        if serie.empty:

            continue


        x, prob = calcular_excedencia_empirica(
            serie
        )


        ax.plot(
            x,
            prob,
            linewidth=1.5,
            label=modelo
        )


    ax.set_xlabel(
        "Hm0 [m]"
    )


    ax.set_ylabel(
        "Probabilidad de excedencia"
    )


    ax.set_xlim(
        LIMITE_COLA_INFERIOR,
        LIMITE_COLA_SUPERIOR
    )


    ax.set_yscale(
        "log"
    )


    ax.set_ylim(
        0.001,
        0.10
    )


    ax.grid(
        alpha=0.25
    )


    ax.yaxis.set_major_formatter(
        PercentFormatter(
            xmax=1.0
        )
    )


    ax.legend(
        title="Modelo"
    )


    ax.set_title(
        f"Cola superior multimodelo de Hm0 - {escenario}"
    )


    plt.tight_layout()


    nombre_seguro = limpiar_nombre_archivo(
        escenario
    )


    archivo = (
        CARPETA_SALIDA
        /
        f"08b_excedencia_multimodelo_{nombre_seguro}.png"
    )


    fig.savefig(
        archivo,
        dpi=DPI,
        bbox_inches="tight"
    )


    plt.close(fig)


    archivos_multimodelo.append(
        archivo
    )


    print(
        f"\n{escenario}:"
    )

    print(
        archivo.resolve()
    )


# ============================================================
# 7. PROBABILIDAD DE SUPERAR UMBRALES
# ============================================================

print("\n" + "=" * 80)
print("7. PROBABILIDAD EMPÍRICA DE SUPERAR UMBRALES")
print("=" * 80)


filas_excedencias = []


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
            "Hm0 [m]"
        ].dropna()


        if serie.empty:

            continue


        n_total = len(
            serie
        )


        for umbral in UMBRALES:

            n_supera = (
                serie
                .gt(umbral)
                .sum()
            )


            probabilidad = (
                n_supera
                /
                n_total
            )


            porcentaje = (
                probabilidad
                *
                100
            )


            filas_excedencias.append(
                {

                    "Modelo":
                        modelo,

                    "Escenario":
                        escenario,

                    "Umbral_Hm0_m":
                        umbral,

                    "N":
                        n_total,

                    "N_supera":
                        n_supera,

                    "Probabilidad_excedencia":
                        probabilidad,

                    "Porcentaje_excedencia":
                        porcentaje
                }
            )


tabla_excedencias = pd.DataFrame(
    filas_excedencias
)


tabla_excedencias["Escenario"] = pd.Categorical(
    tabla_excedencias["Escenario"],
    categories=ORDEN_ESCENARIOS,
    ordered=True
)


tabla_excedencias = (
    tabla_excedencias
    .sort_values(
        [
            "Modelo",
            "Escenario",
            "Umbral_Hm0_m"
        ]
    )
    .reset_index(drop=True)
)


ARCHIVO_EXCEDENCIAS = (
    CARPETA_SALIDA
    / "08b_excedencias_umbral_hm0.csv"
)


tabla_excedencias.to_csv(
    ARCHIVO_EXCEDENCIAS,
    index=False
)


# ============================================================
# MOSTRAR TABLA RESUMIDA EN TERMINAL
# ============================================================

print(
    "\nPorcentaje de observaciones "
    "que supera cada umbral:"
)


tabla_terminal = (
    tabla_excedencias[
        [
            "Modelo",
            "Escenario",
            "Umbral_Hm0_m",
            "Porcentaje_excedencia"
        ]
    ]
)


print(
    tabla_terminal
    .round(4)
    .to_string(index=False)
)


# ============================================================
# 8. SÍNTESIS MULTIMODELO DE EXCEDENCIAS
# ============================================================

print("\n" + "=" * 80)
print("8. SÍNTESIS MULTIMODELO DE EXCEDENCIAS")
print("=" * 80)


# MUY IMPORTANTE:
#
# No juntamos todas las observaciones.
#
# Primero se calcula la probabilidad para cada modelo.
# Después se promedian las seis probabilidades.
#
# De esta manera cada modelo tiene el mismo peso.


sintesis_excedencias = (
    tabla_excedencias
    .groupby(
        [
            "Escenario",
            "Umbral_Hm0_m"
        ],
        observed=True
    )[
        "Porcentaje_excedencia"
    ]
    .agg(
        [
            "mean",
            "median",
            "std",
            "min",
            "max"
        ]
    )
    .reset_index()
)


sintesis_excedencias = (
    sintesis_excedencias
    .rename(
        columns={
            "mean":
                "Promedio_modelos_pct",

            "median":
                "Mediana_modelos_pct",

            "std":
                "Desv_entre_modelos_pct",

            "min":
                "Min_modelos_pct",

            "max":
                "Max_modelos_pct"
        }
    )
)


print(
    sintesis_excedencias
    .round(4)
    .to_string(index=False)
)


ARCHIVO_SINTESIS_EXCEDENCIAS = (
    CARPETA_SALIDA
    / "08b_sintesis_excedencias_multimodelo.csv"
)


sintesis_excedencias.to_csv(
    ARCHIVO_SINTESIS_EXCEDENCIAS,
    index=False
)


# ============================================================
# 9. GRÁFICO MULTIMODELO DE SUPERACIÓN DE UMBRALES
# ============================================================

print("\n" + "=" * 80)
print("9. GRÁFICO DE SUPERACIÓN DE UMBRALES")
print("=" * 80)


fig = plt.figure(
    figsize=(10, 7)
)


ax = plt.gca()


for escenario in ORDEN_ESCENARIOS:

    datos = sintesis_excedencias[
        sintesis_excedencias["Escenario"]
        ==
        escenario
    ].sort_values(
        "Umbral_Hm0_m"
    )


    ax.plot(
        datos["Umbral_Hm0_m"],
        datos["Promedio_modelos_pct"],
        marker="o",
        linewidth=1.8,
        label=escenario
    )


ax.set_xlabel(
    "Umbral de Hm0 [m]"
)


ax.set_ylabel(
    "Observaciones que superan el umbral [%]"
)


ax.set_title(
    "Probabilidad empírica multimodelo de excedencia de Hm0"
)


ax.grid(
    alpha=0.25
)


ax.legend(
    title="Escenario"
)


plt.tight_layout()


ARCHIVO_GRAFICO_UMBRALES = (
    CARPETA_SALIDA
    / "08b_excedencia_umbral_multimodelo.png"
)


fig.savefig(
    ARCHIVO_GRAFICO_UMBRALES,
    dpi=DPI,
    bbox_inches="tight"
)


plt.close(fig)


print("\nFigura guardada:")
print(ARCHIVO_GRAFICO_UMBRALES.resolve())


# ============================================================
# 10. CAMBIOS FUTUROS EN EXCEDENCIA RESPECTO DEL HISTÓRICO
# ============================================================

print("\n" + "=" * 80)
print("10. CAMBIO EN EXCEDENCIAS RESPECTO DEL HISTÓRICO")
print("=" * 80)


filas_cambio_excedencia = []


for modelo in modelos:

    for umbral in UMBRALES:

        datos = tabla_excedencias[
            (
                tabla_excedencias["Modelo"]
                ==
                modelo
            )
            &
            (
                tabla_excedencias["Umbral_Hm0_m"]
                ==
                umbral
            )
        ]


        historico = datos[
            datos["Escenario"]
            ==
            "Historical"
        ]


        if historico.empty:

            continue


        prob_hist = (
            historico.iloc[0]
            ["Porcentaje_excedencia"]
        )


        for escenario_futuro in [
            "Mid RCP8.5",
            "End RCP8.5"
        ]:

            futuro = datos[
                datos["Escenario"]
                ==
                escenario_futuro
            ]


            if futuro.empty:

                continue


            prob_futuro = (
                futuro.iloc[0]
                ["Porcentaje_excedencia"]
            )


            diferencia_puntos = (
                prob_futuro
                -
                prob_hist
            )


            if prob_hist != 0:

                cambio_relativo = (
                    diferencia_puntos
                    /
                    prob_hist
                    *
                    100
                )

            else:

                cambio_relativo = np.nan


            filas_cambio_excedencia.append(
                {

                    "Modelo":
                        modelo,

                    "Escenario_futuro":
                        escenario_futuro,

                    "Umbral_Hm0_m":
                        umbral,

                    "Historical_pct":
                        prob_hist,

                    "Futuro_pct":
                        prob_futuro,

                    "Diferencia_puntos_porcentuales":
                        diferencia_puntos,

                    "Cambio_relativo_pct":
                        cambio_relativo
                }
            )


tabla_cambio_excedencia = pd.DataFrame(
    filas_cambio_excedencia
)


ARCHIVO_CAMBIOS_EXCEDENCIA = (
    CARPETA_SALIDA
    / "08b_cambios_excedencia_por_modelo.csv"
)


tabla_cambio_excedencia.to_csv(
    ARCHIVO_CAMBIOS_EXCEDENCIA,
    index=False
)


# ============================================================
# 11. RESUMEN ESPECIAL PARA Hm0 > 4 m
# ============================================================

print("\n" + "=" * 80)
print("11. RESUMEN ESPECIAL: Hm0 > 4 m")
print("=" * 80)


resumen_4m = sintesis_excedencias[
    sintesis_excedencias["Umbral_Hm0_m"]
    ==
    4.0
]


print(
    resumen_4m
    .round(4)
    .to_string(index=False)
)


# ============================================================
# 12. RESUMEN ESPECIAL PARA Hm0 > 4.5 m
# ============================================================

print("\n" + "=" * 80)
print("12. RESUMEN ESPECIAL: Hm0 > 4.5 m")
print("=" * 80)


resumen_45m = sintesis_excedencias[
    sintesis_excedencias["Umbral_Hm0_m"]
    ==
    4.5
]


print(
    resumen_45m
    .round(4)
    .to_string(index=False)
)


# ============================================================
# 13. RESUMEN ESPECIAL PARA Hm0 > 5 m
# ============================================================

print("\n" + "=" * 80)
print("13. RESUMEN ESPECIAL: Hm0 > 5 m")
print("=" * 80)


resumen_5m = sintesis_excedencias[
    sintesis_excedencias["Umbral_Hm0_m"]
    ==
    5.0
]


print(
    resumen_5m
    .round(4)
    .to_string(index=False)
)


# ============================================================
# 14. ARCHIVOS GENERADOS
# ============================================================

print("\n" + "=" * 80)
print("14. ARCHIVOS GENERADOS")
print("=" * 80)


archivos_generados = [

    ARCHIVO_PERCENTILES,

    ARCHIVO_EXCEDENCIA_MODELOS,

    ARCHIVO_ZOOM_COLA,

    *archivos_multimodelo,

    ARCHIVO_EXCEDENCIAS,

    ARCHIVO_SINTESIS_EXCEDENCIAS,

    ARCHIVO_GRAFICO_UMBRALES,

    ARCHIVO_CAMBIOS_EXCEDENCIA
]


for archivo in archivos_generados:

    if archivo.exists():

        tamano_mb = (
            archivo.stat().st_size
            /
            1024**2
        )


        print(
            f"\n{archivo.name}"
            f"\n   Tamaño: {tamano_mb:.3f} MB"
            f"\n   Ruta: {archivo.resolve()}"
        )


# ============================================================
# 15. RESUMEN FINAL
# ============================================================

print("\n" + "=" * 80)
print("RESUMEN FINAL")
print("=" * 80)


print(
    f"\nRegistros utilizados: "
    f"{len(df):,}"
)


print(
    f"Modelos: "
    f"{len(modelos)}"
)


print(
    f"Escenarios: "
    f"{df['escenario'].nunique()}"
)


print(
    "\nUmbrales estudiados:"
)


for umbral in UMBRALES:

    print(
        f" - Hm0 > {umbral:.1f} m"
    )


print(
    "\nPercentiles de cola estudiados:"
    "\n - P90"
    "\n - P95"
    "\n - P99"
    "\n - P99.5"
    "\n - P99.9"
)


print(
    "\nEste análisis continúa siendo empírico."
    "\nNo se han calculado períodos de retorno."
)


print(
    "\nSiguiente paso:"
    "\n- interpretar la cola superior"
    "\n- seleccionar figuras finales de Hm0"
    "\n- cerrar la caracterización de Hm0"
    "\n- comenzar análisis de viento"
)


print("\n" + "=" * 80)
print("OBJETIVO 1 - COLA SUPERIOR DE Hm0 FINALIZADA")
print("=" * 80)