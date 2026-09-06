import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path


# ============================================================
# CONFIGURACIÓN
# ============================================================

# El archivo .py está dentro de:
#
# proyecto/codigos/
#
# Por eso necesitamos subir un nivel para llegar
# a la carpeta principal del proyecto.

BASE = Path(__file__).resolve().parent.parent


ARCHIVO_VIENTO = (
    BASE
    / "data"
    / "processed"
    / "valparaiso_viento.parquet"
)


ARCHIVO_ESTADISTICA = (
    BASE
    / "data"
    / "processed"
    / "objetivo1_viento"
    / "09_estadistica_windspeed_modelo_escenario.csv"
)


CARPETA_SALIDA = (
    BASE
    / "data"
    / "processed"
    / "objetivo1_viento"
    / "graficos_10"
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
# CONFIGURACIÓN DE GRÁFICOS
# ============================================================

DPI = 300

ANCHO_BIN_WINDSPEED = 0.5


# ============================================================
# SECTORES DIRECCIONALES
# ============================================================

# Para las rosas utilizaremos 16 sectores:
#
# N, NNE, NE, ENE, ...
#
# Cada sector tiene 22.5 grados.

SECTORES_16 = [
    "N",
    "NNE",
    "NE",
    "ENE",
    "E",
    "ESE",
    "SE",
    "SSE",
    "S",
    "SSW",
    "SW",
    "WSW",
    "W",
    "WNW",
    "NW",
    "NNW"
]


CENTROS_16_GRADOS = np.arange(
    0,
    360,
    22.5
)


CENTROS_16_RAD = np.deg2rad(
    CENTROS_16_GRADOS
)


ANCHO_SECTOR_RAD = np.deg2rad(
    22.5
)


# ============================================================
# SECTORES DE 8 DIRECCIONES PARA TABLAS
# ============================================================

SECTORES_8 = [
    "N",
    "NE",
    "E",
    "SE",
    "S",
    "SW",
    "W",
    "NW"
]


# ============================================================
# INTERVALOS DE WINDSPEED PARA ROSA DE VIENTO
# ============================================================

# IMPORTANTE:
#
# Estos intervalos se utilizan únicamente para visualizar
# conjuntamente dirección y magnitud.
#
# No asignamos aquí una unidad porque la columna original
# se denomina simplemente "windspeed".

BINS_VELOCIDAD = [
    0,
    4,
    8,
    12,
    16,
    np.inf
]


ETIQUETAS_VELOCIDAD = [
    "0–4",
    "4–8",
    "8–12",
    "12–16",
    ">16"
]


# ============================================================
# FUNCIONES AUXILIARES
# ============================================================

def calcular_ecdf(serie):

    """
    Calcula la función de distribución
    empírica acumulada.
    """

    x = (
        serie
        .dropna()
        .to_numpy()
    )

    x = np.sort(
        x
    )

    n = len(
        x
    )

    if n == 0:

        return (
            np.array([]),
            np.array([])
        )


    y = (
        np.arange(
            1,
            n + 1
        )
        /
        n
    )


    return (
        x,
        y
    )


# ============================================================
# FUNCIÓN PARA ASIGNAR SECTOR DE 16 DIRECCIONES
# ============================================================

def sector_16(grados):

    """
    Convierte una dirección en grados a uno
    de 16 sectores direccionales.

    0° se etiqueta como N.
    90° como E.
    180° como S.
    270° como W.

    Esto describe solamente la orientación angular
    registrada en winddir.

    La interpretación meteorológica de si la dirección
    significa "desde donde viene" o "hacia donde va"
    deberá confirmarse posteriormente con la documentación
    de la fuente.
    """

    grados = (
        np.asarray(
            grados,
            dtype=float
        )
        %
        360
    )


    indices = np.floor(
        (
            grados
            +
            11.25
        )
        %
        360
        /
        22.5
    ).astype(int)


    return np.array(
        SECTORES_16
    )[indices]


# ============================================================
# FUNCIÓN PARA ASIGNAR SECTOR DE 8 DIRECCIONES
# ============================================================

def sector_8(grados):

    grados = (
        np.asarray(
            grados,
            dtype=float
        )
        %
        360
    )


    indices = np.floor(
        (
            grados
            +
            22.5
        )
        %
        360
        /
        45
    ).astype(int)


    return np.array(
        SECTORES_8
    )[indices]


# ============================================================
# FRECUENCIA DIRECCIONAL DE 16 SECTORES
# ============================================================

def frecuencia_direccion_16(serie):

    """
    Devuelve el porcentaje de observaciones
    correspondiente a cada uno de los 16 sectores.
    """

    x = (
        serie
        .dropna()
        .to_numpy()
    )


    if len(x) == 0:

        return np.zeros(
            len(SECTORES_16)
        )


    sectores = sector_16(
        x
    )


    conteos = pd.Series(
        sectores
    ).value_counts()


    frecuencias = []


    for sector in SECTORES_16:

        cantidad = conteos.get(
            sector,
            0
        )


        porcentaje = (
            cantidad
            /
            len(x)
            *
            100
        )


        frecuencias.append(
            porcentaje
        )


    return np.array(
        frecuencias
    )


# ============================================================
# CONFIGURAR EJE POLAR
# ============================================================

def configurar_eje_polar(ax):

    """
    Configura la rosa para que:
    
    0° = Norte
    90° = Este
    180° = Sur
    270° = Oeste
    """

    ax.set_theta_zero_location(
        "N"
    )


    ax.set_theta_direction(
        -1
    )


    ax.set_xticks(
        np.deg2rad(
            np.arange(
                0,
                360,
                45
            )
        )
    )


    ax.set_xticklabels(
        [
            "N",
            "NE",
            "E",
            "SE",
            "S",
            "SW",
            "W",
            "NW"
        ]
    )


# ============================================================
# COMPROBAR ARCHIVOS
# ============================================================

print("=" * 80)
print("OBJETIVO 1 - GRÁFICOS DEL VIENTO")
print("=" * 80)


if not ARCHIVO_VIENTO.exists():

    raise FileNotFoundError(
        f"\nNo se encontró:\n"
        f"{ARCHIVO_VIENTO.resolve()}"
    )


if not ARCHIVO_ESTADISTICA.exists():

    raise FileNotFoundError(
        f"\nNo se encontró:\n"
        f"{ARCHIVO_ESTADISTICA.resolve()}"
    )


print("\nArchivo de viento:")
print(
    ARCHIVO_VIENTO.resolve()
)


print("\nArchivo estadístico:")
print(
    ARCHIVO_ESTADISTICA.resolve()
)


print("\nCarpeta de salida:")
print(
    CARPETA_SALIDA.resolve()
)


# ============================================================
# 1. CARGAR DATOS
# ============================================================

print("\n" + "=" * 80)
print("1. CARGANDO DATOS")
print("=" * 80)


df = pd.read_parquet(
    ARCHIVO_VIENTO,
    columns=[
        "fecha",
        "modelo",
        "escenario",
        "windspeed",
        "winddir"
    ]
)


df_estadistica = pd.read_csv(
    ARCHIVO_ESTADISTICA
)


print("\nDatos cargados correctamente.")


print(
    f"\nRegistros: "
    f"{len(df):,}"
)


print(
    f"Modelos: "
    f"{df['modelo'].nunique()}"
)


print(
    f"Escenarios: "
    f"{df['escenario'].nunique()}"
)


print(
    f"Faltantes windspeed: "
    f"{df['windspeed'].isna().sum()}"
)


print(
    f"Faltantes winddir: "
    f"{df['winddir'].isna().sum()}"
)


modelos = sorted(
    df["modelo"]
    .dropna()
    .unique()
)


# ============================================================
# 2. ESCALA COMÚN PARA WINDSPEED
# ============================================================

print("\n" + "=" * 80)
print("2. DEFINIENDO ESCALA DE WINDSPEED")
print("=" * 80)


windspeed_min = (
    df["windspeed"]
    .min()
)


windspeed_max = (
    df["windspeed"]
    .max()
)


limite_inferior = (
    np.floor(
        windspeed_min
        /
        ANCHO_BIN_WINDSPEED
    )
    *
    ANCHO_BIN_WINDSPEED
)


limite_superior = (
    np.ceil(
        windspeed_max
        /
        ANCHO_BIN_WINDSPEED
    )
    *
    ANCHO_BIN_WINDSPEED
)


bins_windspeed = np.arange(
    limite_inferior,
    limite_superior
    +
    ANCHO_BIN_WINDSPEED,
    ANCHO_BIN_WINDSPEED
)


print(
    f"\nWindspeed mínimo: "
    f"{windspeed_min:.4f}"
)


print(
    f"Windspeed máximo: "
    f"{windspeed_max:.4f}"
)


print(
    f"Escala utilizada: "
    f"{limite_inferior:.1f} "
    f"a "
    f"{limite_superior:.1f}"
)


# ============================================================
# 3. HISTOGRAMAS DE WINDSPEED POR MODELO
# ============================================================

print("\n" + "=" * 80)
print("3. HISTOGRAMAS DE WINDSPEED")
print("=" * 80)


fig, axes = plt.subplots(
    2,
    3,
    figsize=(16, 9),
    sharex=True,
    sharey=True
)


axes = axes.flatten()


for i, modelo in enumerate(modelos):

    ax = axes[i]


    datos_modelo = df[
        df["modelo"]
        ==
        modelo
    ]


    for escenario in ORDEN_ESCENARIOS:

        serie = datos_modelo.loc[
            datos_modelo["escenario"]
            ==
            escenario,
            "windspeed"
        ]


        if serie.empty:

            continue


        ax.hist(
            serie,
            bins=bins_windspeed,
            density=True,
            histtype="step",
            linewidth=1.5,
            label=escenario
        )


    ax.set_title(
        modelo
    )


    ax.set_xlabel(
        "Windspeed"
    )


    ax.set_ylabel(
        "Densidad"
    )


    ax.grid(
        alpha=0.25
    )


    ax.set_xlim(
        limite_inferior,
        limite_superior
    )


# Ocultar panel vacío

for j in range(
    len(modelos),
    len(axes)
):

    axes[j].axis(
        "off"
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
    "Distribución empírica de windspeed por modelo y escenario",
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


ARCHIVO_HISTOGRAMA = (
    CARPETA_SALIDA
    / "10_histogramas_windspeed_por_modelo.png"
)


fig.savefig(
    ARCHIVO_HISTOGRAMA,
    dpi=DPI,
    bbox_inches="tight"
)


plt.close(
    fig
)


print("\nGuardado:")
print(
    ARCHIVO_HISTOGRAMA.resolve()
)


# ============================================================
# 4. ECDF WINDSPEED POR MODELO
# ============================================================

print("\n" + "=" * 80)
print("4. ECDF DE WINDSPEED POR MODELO")
print("=" * 80)


fig, axes = plt.subplots(
    2,
    3,
    figsize=(16, 9),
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
            "windspeed"
        ]


        x, y = calcular_ecdf(
            serie
        )


        ax.plot(
            x,
            y,
            linewidth=1.5,
            label=escenario
        )


    ax.set_title(
        modelo
    )


    ax.set_xlabel(
        "Windspeed"
    )


    ax.set_ylabel(
        "Probabilidad acumulada"
    )


    ax.set_xlim(
        limite_inferior,
        limite_superior
    )


    ax.set_ylim(
        0,
        1
    )


    ax.grid(
        alpha=0.25
    )


for j in range(
    len(modelos),
    len(axes)
):

    axes[j].axis(
        "off"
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
    "Función de distribución empírica acumulada de windspeed",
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


ARCHIVO_ECDF = (
    CARPETA_SALIDA
    / "10_ecdf_windspeed_por_modelo.png"
)


fig.savefig(
    ARCHIVO_ECDF,
    dpi=DPI,
    bbox_inches="tight"
)


plt.close(
    fig
)


print("\nGuardado:")
print(
    ARCHIVO_ECDF.resolve()
)


# ============================================================
# 5. BOXPLOTS DE WINDSPEED
# ============================================================

print("\n" + "=" * 80)
print("5. BOXPLOTS DE WINDSPEED")
print("=" * 80)


fig, axes = plt.subplots(
    2,
    3,
    figsize=(16, 10),
    sharey=True
)


axes = axes.flatten()


for i, modelo in enumerate(modelos):

    ax = axes[i]


    datos_box = []

    etiquetas = []


    for escenario in ORDEN_ESCENARIOS:

        serie = (
            df.loc[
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
            .dropna()
            .to_numpy()
        )


        datos_box.append(
            serie
        )


        etiquetas.append(
            escenario
        )


    try:

        ax.boxplot(
            datos_box,
            tick_labels=etiquetas,
            showfliers=False
        )

    except TypeError:

        ax.boxplot(
            datos_box,
            labels=etiquetas,
            showfliers=False
        )


    ax.set_title(
        modelo
    )


    ax.set_ylabel(
        "Windspeed"
    )


    ax.tick_params(
        axis="x",
        rotation=20
    )


    ax.grid(
        axis="y",
        alpha=0.25
    )


for j in range(
    len(modelos),
    len(axes)
):

    axes[j].axis(
        "off"
    )


fig.suptitle(
    "Distribución de windspeed por escenario climático",
    fontsize=15
)


fig.tight_layout(
    rect=[
        0,
        0,
        1,
        0.95
    ]
)


ARCHIVO_BOXPLOT = (
    CARPETA_SALIDA
    / "10_boxplots_windspeed_por_modelo.png"
)


fig.savefig(
    ARCHIVO_BOXPLOT,
    dpi=DPI,
    bbox_inches="tight"
)


plt.close(
    fig
)


print("\nGuardado:")
print(
    ARCHIVO_BOXPLOT.resolve()
)


# ============================================================
# 6. PERCENTILES MULTIMODELO DE WINDSPEED
# ============================================================

print("\n" + "=" * 80)
print("6. PERCENTILES MULTIMODELO")
print("=" * 80)


df_estadistica["Escenario"] = pd.Categorical(
    df_estadistica["Escenario"],
    categories=ORDEN_ESCENARIOS,
    ordered=True
)


resumen_percentiles = (
    df_estadistica
    .groupby(
        "Escenario",
        observed=True
    )[
        [
            "P50",
            "P95",
            "P99"
        ]
    ]
    .mean()
    .reindex(
        ORDEN_ESCENARIOS
    )
)


print(
    resumen_percentiles
    .round(4)
    .to_string()
)


fig = plt.figure(
    figsize=(9, 6)
)


ax = plt.gca()


for columna, etiqueta in [

    (
        "P50",
        "P50 / Mediana"
    ),

    (
        "P95",
        "P95"
    ),

    (
        "P99",
        "P99"
    )

]:

    ax.plot(
        ORDEN_ESCENARIOS,
        resumen_percentiles[
            columna
        ],
        marker="o",
        linewidth=1.8,
        label=etiqueta
    )


ax.set_xlabel(
    "Escenario climático"
)


ax.set_ylabel(
    "Windspeed"
)


ax.set_title(
    "Percentiles multimodelo de windspeed"
)


ax.grid(
    alpha=0.25
)


ax.legend()


plt.xticks(
    rotation=15
)


plt.tight_layout()


ARCHIVO_PERCENTILES = (
    CARPETA_SALIDA
    / "10_percentiles_multimodelo_windspeed.png"
)


fig.savefig(
    ARCHIVO_PERCENTILES,
    dpi=DPI,
    bbox_inches="tight"
)


plt.close(
    fig
)


print("\nGuardado:")
print(
    ARCHIVO_PERCENTILES.resolve()
)


# ============================================================
# 7. ECDF MULTIMODELO POR ESCENARIO
# ============================================================

print("\n" + "=" * 80)
print("7. ECDF MULTIMODELO DE WINDSPEED")
print("=" * 80)


fig, axes = plt.subplots(
    1,
    3,
    figsize=(17, 5),
    sharex=True,
    sharey=True
)


for i, escenario in enumerate(
    ORDEN_ESCENARIOS
):

    ax = axes[i]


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
            "windspeed"
        ]


        x, y = calcular_ecdf(
            serie
        )


        ax.plot(
            x,
            y,
            linewidth=1.4,
            label=modelo
        )


    ax.set_title(
        escenario
    )


    ax.set_xlabel(
        "Windspeed"
    )


    ax.set_ylabel(
        "Probabilidad acumulada"
    )


    ax.set_ylim(
        0,
        1
    )


    ax.grid(
        alpha=0.25
    )


axes[-1].legend(
    title="Modelo"
)


fig.suptitle(
    "ECDF multimodelo de windspeed por escenario",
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


ARCHIVO_ECDF_MULTI = (
    CARPETA_SALIDA
    / "10_ecdf_multimodelo_windspeed.png"
)


fig.savefig(
    ARCHIVO_ECDF_MULTI,
    dpi=DPI,
    bbox_inches="tight"
)


plt.close(
    fig
)


print("\nGuardado:")
print(
    ARCHIVO_ECDF_MULTI.resolve()
)


# ============================================================
# 8. TABLA DE FRECUENCIA DIRECCIONAL EN 8 SECTORES
# ============================================================

print("\n" + "=" * 80)
print("8. FRECUENCIA DIRECCIONAL POR SECTORES")
print("=" * 80)


filas_sector = []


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
        ].dropna()


        sectores = sector_8(
            serie
        )


        conteos = pd.Series(
            sectores
        ).value_counts()


        for sector in SECTORES_8:

            n_sector = conteos.get(
                sector,
                0
            )


            porcentaje = (
                n_sector
                /
                len(serie)
                *
                100
            )


            filas_sector.append(
                {

                    "Modelo":
                        modelo,

                    "Escenario":
                        escenario,

                    "Sector":
                        sector,

                    "N":
                        n_sector,

                    "Porcentaje":
                        porcentaje
                }
            )


tabla_sectores = pd.DataFrame(
    filas_sector
)


ARCHIVO_SECTORES = (
    CARPETA_SALIDA
    / "10_frecuencia_winddir_8_sectores.csv"
)


tabla_sectores.to_csv(
    ARCHIVO_SECTORES,
    index=False
)


# ============================================================
# MOSTRAR SECTOR PRINCIPAL DE CADA GRUPO
# ============================================================

sector_principal = (
    tabla_sectores
    .sort_values(
        "Porcentaje",
        ascending=False
    )
    .groupby(
        [
            "Modelo",
            "Escenario"
        ],
        as_index=False
    )
    .first()
)


print(
    "\nSector con mayor frecuencia "
    "por modelo y escenario:\n"
)


print(
    sector_principal[
        [
            "Modelo",
            "Escenario",
            "Sector",
            "Porcentaje"
        ]
    ]
    .round(3)
    .to_string(index=False)
)


# ============================================================
# 9. SÍNTESIS MULTIMODELO POR SECTOR
# ============================================================

print("\n" + "=" * 80)
print("9. SÍNTESIS MULTIMODELO DE DIRECCIÓN")
print("=" * 80)


# Cada modelo tiene el mismo peso.
#
# Primero calculamos el porcentaje sectorial
# de cada modelo.
#
# Luego promediamos esos porcentajes.


sintesis_sectores = (
    tabla_sectores
    .groupby(
        [
            "Escenario",
            "Sector"
        ],
        observed=True
    )[
        "Porcentaje"
    ]
    .agg(
        [
            "mean",
            "std",
            "min",
            "max"
        ]
    )
    .reset_index()
    .rename(
        columns={
            "mean":
                "Promedio_modelos_pct",

            "std":
                "Desv_entre_modelos_pct",

            "min":
                "Min_modelos_pct",

            "max":
                "Max_modelos_pct"
        }
    )
)


ARCHIVO_SINTESIS_SECTORES = (
    CARPETA_SALIDA
    / "10_sintesis_multimodelo_winddir_8_sectores.csv"
)


sintesis_sectores.to_csv(
    ARCHIVO_SINTESIS_SECTORES,
    index=False
)


print(
    "\nFrecuencia direccional multimodelo:\n"
)


tabla_pivot_sectores = (
    sintesis_sectores
    .pivot(
        index="Sector",
        columns="Escenario",
        values="Promedio_modelos_pct"
    )
    .reindex(
        SECTORES_8
    )
)


print(
    tabla_pivot_sectores
    .round(3)
    .to_string()
)


# ============================================================
# 10. ROSAS DE DIRECCIÓN POR MODELO Y ESCENARIO
# ============================================================

print("\n" + "=" * 80)
print("10. ROSAS DIRECCIONALES POR MODELO Y ESCENARIO")
print("=" * 80)


fig, axes = plt.subplots(
    len(modelos),
    3,
    figsize=(15, 20),
    subplot_kw={
        "projection":
            "polar"
    }
)


for fila, modelo in enumerate(
    modelos
):

    for columna, escenario in enumerate(
        ORDEN_ESCENARIOS
    ):

        ax = axes[
            fila,
            columna
        ]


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


        frecuencias = (
            frecuencia_direccion_16(
                serie
            )
        )


        ax.bar(
            CENTROS_16_RAD,
            frecuencias,
            width=ANCHO_SECTOR_RAD,
            align="center",
            edgecolor="black",
            linewidth=0.4,
            alpha=0.8
        )


        configurar_eje_polar(
            ax
        )


        ax.set_title(
            f"{modelo}\n{escenario}",
            fontsize=10
        )


        ax.set_ylabel(
            "%"
        )


fig.suptitle(
    "Distribución direccional del viento por modelo y escenario",
    fontsize=16
)


fig.tight_layout(
    rect=[
        0,
        0,
        1,
        0.97
    ]
)


ARCHIVO_ROSAS_MODELOS = (
    CARPETA_SALIDA
    / "10_rosas_direccion_modelo_escenario.png"
)


fig.savefig(
    ARCHIVO_ROSAS_MODELOS,
    dpi=DPI,
    bbox_inches="tight"
)


plt.close(
    fig
)


print("\nGuardado:")
print(
    ARCHIVO_ROSAS_MODELOS.resolve()
)


# ============================================================
# 11. ROSAS DIRECCIONALES MULTIMODELO
# ============================================================

print("\n" + "=" * 80)
print("11. ROSAS DIRECCIONALES MULTIMODELO")
print("=" * 80)


fig, axes = plt.subplots(
    1,
    3,
    figsize=(16, 6),
    subplot_kw={
        "projection":
            "polar"
    }
)


for i, escenario in enumerate(
    ORDEN_ESCENARIOS
):

    ax = axes[i]


    frecuencias_modelos = []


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
            "winddir"
        ]


        frecuencias = (
            frecuencia_direccion_16(
                serie
            )
        )


        frecuencias_modelos.append(
            frecuencias
        )


    frecuencias_modelos = np.array(
        frecuencias_modelos
    )


    frecuencia_promedio = (
        frecuencias_modelos
        .mean(
            axis=0
        )
    )


    ax.bar(
        CENTROS_16_RAD,
        frecuencia_promedio,
        width=ANCHO_SECTOR_RAD,
        align="center",
        edgecolor="black",
        linewidth=0.5,
        alpha=0.8
    )


    configurar_eje_polar(
        ax
    )


    ax.set_title(
        escenario
    )


fig.suptitle(
    "Distribución direccional multimodelo del viento",
    fontsize=16
)


fig.tight_layout(
    rect=[
        0,
        0,
        1,
        0.93
    ]
)


ARCHIVO_ROSA_MULTI = (
    CARPETA_SALIDA
    / "10_rosas_direccion_multimodelo.png"
)


fig.savefig(
    ARCHIVO_ROSA_MULTI,
    dpi=DPI,
    bbox_inches="tight"
)


plt.close(
    fig
)


print("\nGuardado:")
print(
    ARCHIVO_ROSA_MULTI.resolve()
)


# ============================================================
# 12. ROSA DE VIENTO COMPLETA:
#     DIRECCIÓN + MAGNITUD DE WINDSPEED
# ============================================================

print("\n" + "=" * 80)
print("12. ROSA DE VIENTO: DIRECCIÓN + WINDSPEED")
print("=" * 80)


# Esta parte genera una verdadera rosa de viento:
#
# - orientación angular = winddir
# - segmentos apilados = rangos de windspeed
#
# Para el resumen multimodelo:
#
# 1. calculamos porcentajes dentro de cada modelo;
# 2. promediamos los porcentajes de los cinco modelos.
#
# Así cada modelo conserva el mismo peso.


fig, axes = plt.subplots(
    1,
    3,
    figsize=(18, 6),
    subplot_kw={
        "projection":
            "polar"
    }
)


for indice_escenario, escenario in enumerate(
    ORDEN_ESCENARIOS
):

    ax = axes[
        indice_escenario
    ]


    matrices_modelos = []


    for modelo in modelos:

        datos = df.loc[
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
            [
                "winddir",
                "windspeed"
            ]
        ].dropna().copy()


        datos[
            "Sector16"
        ] = sector_16(
            datos[
                "winddir"
            ]
        )


        datos[
            "Rango_velocidad"
        ] = pd.cut(
            datos[
                "windspeed"
            ],
            bins=BINS_VELOCIDAD,
            labels=ETIQUETAS_VELOCIDAD,
            right=False,
            include_lowest=True
        )


        tabla = pd.crosstab(
            datos[
                "Sector16"
            ],
            datos[
                "Rango_velocidad"
            ],
            normalize=False
        )


        tabla = tabla.reindex(
            index=SECTORES_16,
            columns=ETIQUETAS_VELOCIDAD,
            fill_value=0
        )


        # Convertir a porcentaje del total
        # de registros del modelo.

        tabla = (
            tabla
            /
            len(datos)
            *
            100
        )


        matrices_modelos.append(
            tabla.to_numpy()
        )


    matriz_promedio = np.mean(
        np.array(
            matrices_modelos
        ),
        axis=0
    )


    bottom = np.zeros(
        len(
            SECTORES_16
        )
    )


    for j, etiqueta in enumerate(
        ETIQUETAS_VELOCIDAD
    ):

        valores = matriz_promedio[
            :,
            j
        ]


        ax.bar(
            CENTROS_16_RAD,
            valores,
            width=ANCHO_SECTOR_RAD,
            bottom=bottom,
            align="center",
            edgecolor="black",
            linewidth=0.3,
            alpha=0.85,
            label=etiqueta
        )


        bottom = (
            bottom
            +
            valores
        )


    configurar_eje_polar(
        ax
    )


    ax.set_title(
        escenario
    )


# Leyenda solamente una vez

axes[-1].legend(
    title="Windspeed",
    bbox_to_anchor=(
        1.30,
        1.15
    ),
    loc="upper right"
)


fig.suptitle(
    "Rosa de viento multimodelo: dirección y windspeed",
    fontsize=16
)


fig.tight_layout(
    rect=[
        0,
        0,
        0.95,
        0.93
    ]
)


ARCHIVO_ROSA_COMPLETA = (
    CARPETA_SALIDA
    / "10_rosa_viento_multimodelo_velocidad_direccion.png"
)


fig.savefig(
    ARCHIVO_ROSA_COMPLETA,
    dpi=DPI,
    bbox_inches="tight"
)


plt.close(
    fig
)


print("\nGuardado:")
print(
    ARCHIVO_ROSA_COMPLETA.resolve()
)


# ============================================================
# 13. CREAR TABLA DIRECCIÓN + WINDSPEED MULTIMODELO
# ============================================================

print("\n" + "=" * 80)
print("13. TABLA DIRECCIÓN + WINDSPEED")
print("=" * 80)


filas_rosa = []


for escenario in ORDEN_ESCENARIOS:

    for modelo in modelos:

        datos = df.loc[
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
            [
                "winddir",
                "windspeed"
            ]
        ].dropna().copy()


        datos[
            "Sector16"
        ] = sector_16(
            datos[
                "winddir"
            ]
        )


        datos[
            "Rango_velocidad"
        ] = pd.cut(
            datos[
                "windspeed"
            ],
            bins=BINS_VELOCIDAD,
            labels=ETIQUETAS_VELOCIDAD,
            right=False,
            include_lowest=True
        )


        total = len(
            datos
        )


        for sector in SECTORES_16:

            for rango in ETIQUETAS_VELOCIDAD:

                n = (
                    (
                        datos[
                            "Sector16"
                        ]
                        ==
                        sector
                    )
                    &
                    (
                        datos[
                            "Rango_velocidad"
                        ]
                        ==
                        rango
                    )
                ).sum()


                porcentaje = (
                    n
                    /
                    total
                    *
                    100
                )


                filas_rosa.append(
                    {

                        "Modelo":
                            modelo,

                        "Escenario":
                            escenario,

                        "Sector":
                            sector,

                        "Rango_windspeed":
                            rango,

                        "Porcentaje":
                            porcentaje
                    }
                )


tabla_rosa = pd.DataFrame(
    filas_rosa
)


tabla_rosa_multimodelo = (
    tabla_rosa
    .groupby(
        [
            "Escenario",
            "Sector",
            "Rango_windspeed"
        ],
        observed=True
    )[
        "Porcentaje"
    ]
    .mean()
    .reset_index(
        name=
            "Promedio_modelos_pct"
    )
)


ARCHIVO_TABLA_ROSA = (
    CARPETA_SALIDA
    / "10_tabla_rosa_viento_multimodelo.csv"
)


tabla_rosa_multimodelo.to_csv(
    ARCHIVO_TABLA_ROSA,
    index=False
)


# ============================================================
# 14. RESUMEN DIRECCIONAL
# ============================================================

print("\n" + "=" * 80)
print("14. RESUMEN DIRECCIONAL")
print("=" * 80)


print(
    """
IMPORTANTE PARA INTERPRETAR LAS ROSAS:

Los ángulos se representan exactamente como aparecen
en la variable winddir:

    0°   -> N
    90°  -> E
    180° -> S
    270° -> W

Todavía NO se está afirmando que esos ángulos indiquen
"desde donde viene" o "hacia donde va" el viento.

Esa convención debe confirmarse con la documentación
original del conjunto de datos.

Lo que sí podemos estudiar ahora es:

- qué sectores angulares son más frecuentes;
- si la distribución direccional cambia;
- si aumenta o disminuye su concentración;
- cómo se distribuye windspeed según dirección.
"""
)


# ============================================================
# 15. ARCHIVOS GENERADOS
# ============================================================

print("\n" + "=" * 80)
print("15. ARCHIVOS GENERADOS")
print("=" * 80)


archivos_generados = [

    ARCHIVO_HISTOGRAMA,

    ARCHIVO_ECDF,

    ARCHIVO_BOXPLOT,

    ARCHIVO_PERCENTILES,

    ARCHIVO_ECDF_MULTI,

    ARCHIVO_SECTORES,

    ARCHIVO_SINTESIS_SECTORES,

    ARCHIVO_ROSAS_MODELOS,

    ARCHIVO_ROSA_MULTI,

    ARCHIVO_ROSA_COMPLETA,

    ARCHIVO_TABLA_ROSA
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
# 16. RESUMEN FINAL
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
    "\nSe generaron gráficos de windspeed:"
    "\n- histogramas"
    "\n- ECDF por modelo"
    "\n- boxplots"
    "\n- percentiles multimodelo"
    "\n- ECDF multimodelo"
)


print(
    "\nSe generaron gráficos de winddir:"
    "\n- rosas direccionales por modelo"
    "\n- rosas direccionales multimodelo"
    "\n- rosa de viento dirección + windspeed"
)


print(
    "\nTambién se generaron:"
    "\n- frecuencias por sectores"
    "\n- síntesis multimodelo direccional"
    "\n- tabla dirección + windspeed"
)


print("\n" + "=" * 80)
print("OBJETIVO 1 - ETAPA GRÁFICA DEL VIENTO FINALIZADA")
print("=" * 80)