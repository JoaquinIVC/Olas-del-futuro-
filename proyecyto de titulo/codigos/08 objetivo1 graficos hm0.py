import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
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


ARCHIVO_ESTADISTICA = (
    BASE
    / "data"
    / "processed"
    / "objetivo1_hm0"
    / "07_estadistica_hm0_modelo_escenario.csv"
)


CARPETA_SALIDA = (
    BASE
    / "data"
    / "processed"
    / "objetivo1_hm0"
    / "graficos_08"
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
# PARÁMETROS GRÁFICOS
# ============================================================

# Ancho de cada intervalo del histograma.
#
# 0.10 significa que cada barra representa
# un intervalo de 10 cm de Hm0.

ANCHO_BIN = 0.10


# Resolución para guardar las figuras

DPI = 300


# ============================================================
# FUNCIONES AUXILIARES
# ============================================================

def limpiar_nombre_archivo(texto):

    """
    Convierte un texto en un nombre seguro
    para utilizarlo como nombre de archivo.
    """

    texto = str(texto)

    texto = re.sub(
        r"[^A-Za-z0-9_-]+",
        "_",
        texto
    )

    return texto.strip("_")


def calcular_ecdf(serie):

    """
    Calcula la función de distribución
    empírica acumulada (ECDF).
    """

    x = (
        serie
        .dropna()
        .to_numpy()
    )

    x = np.sort(x)

    n = len(x)

    if n == 0:

        return np.array([]), np.array([])


    y = (
        np.arange(1, n + 1)
        /
        n
    )

    return x, y


# ============================================================
# COMPROBACIONES
# ============================================================

print("=" * 80)
print("OBJETIVO 1 - GRÁFICOS DE DISTRIBUCIÓN EMPÍRICA DE Hm0")
print("=" * 80)


if not ARCHIVO_MAESTRO.exists():

    raise FileNotFoundError(
        f"\nNo se encontró:\n"
        f"{ARCHIVO_MAESTRO.resolve()}"
    )


if not ARCHIVO_ESTADISTICA.exists():

    raise FileNotFoundError(
        f"\nNo se encontró:\n"
        f"{ARCHIVO_ESTADISTICA.resolve()}"
    )


print("\nArchivo maestro:")
print(ARCHIVO_MAESTRO.resolve())


print("\nEstadísticas:")
print(ARCHIVO_ESTADISTICA.resolve())


print("\nLos gráficos serán guardados en:")
print(CARPETA_SALIDA.resolve())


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


df_estadistica = pd.read_csv(
    ARCHIVO_ESTADISTICA
)


print("\nDatos cargados correctamente.")


print(
    f"\nRegistros originales: "
    f"{len(df):,}"
)


# ============================================================
# ELIMINAR SOLAMENTE Hm0 FALTANTES PARA LOS GRÁFICOS
# ============================================================

faltantes = (
    df["Hm0 [m]"]
    .isna()
    .sum()
)


print(
    f"\nValores faltantes Hm0: "
    f"{faltantes}"
)


df = df.dropna(
    subset=["Hm0 [m]"]
).copy()


print(
    f"Registros utilizados en gráficos: "
    f"{len(df):,}"
)


# ============================================================
# MODELOS
# ============================================================

modelos = sorted(
    df["modelo"]
    .unique()
)


print("\nModelos:")

for modelo in modelos:
    print(f" - {modelo}")


# ============================================================
# 2. DEFINIR ESCALA COMÚN DE Hm0
# ============================================================

print("\n" + "=" * 80)
print("2. DEFINIENDO ESCALA COMÚN")
print("=" * 80)


hm0_min = (
    df["Hm0 [m]"]
    .min()
)


hm0_max = (
    df["Hm0 [m]"]
    .max()
)


# Redondear hacia abajo y hacia arriba
# para producir límites gráficos limpios.

limite_inferior = (
    np.floor(
        hm0_min
        / ANCHO_BIN
    )
    *
    ANCHO_BIN
)


limite_superior = (
    np.ceil(
        hm0_max
        / ANCHO_BIN
    )
    *
    ANCHO_BIN
)


bins_globales = np.arange(
    limite_inferior,
    limite_superior + ANCHO_BIN,
    ANCHO_BIN
)


print(
    f"\nHm0 mínimo global: "
    f"{hm0_min:.4f} m"
)


print(
    f"Hm0 máximo global: "
    f"{hm0_max:.4f} m"
)


print(
    f"Escala utilizada: "
    f"{limite_inferior:.2f} "
    f"a "
    f"{limite_superior:.2f} m"
)


print(
    f"Ancho de bin: "
    f"{ANCHO_BIN:.2f} m"
)


# ============================================================
# 3. HISTOGRAMAS POR MODELO
# ============================================================

print("\n" + "=" * 80)
print("3. GENERANDO HISTOGRAMAS")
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

        datos = datos_modelo.loc[
            datos_modelo["escenario"]
            ==
            escenario,
            "Hm0 [m]"
        ]


        if datos.empty:
            continue


        ax.hist(
            datos,
            bins=bins_globales,
            density=True,
            histtype="step",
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
        "Densidad"
    )


    ax.grid(
        alpha=0.25
    )


    ax.set_xlim(
        limite_inferior,
        limite_superior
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
    bbox_to_anchor=(0.5, 0.96)
)


fig.suptitle(
    "Distribución empírica de Hm0 por modelo y escenario",
    fontsize=15
)


fig.tight_layout(
    rect=[
        0,
        0,
        1,
        0.91
    ]
)


ARCHIVO_HISTOGRAMAS = (
    CARPETA_SALIDA
    / "08_histogramas_hm0_por_modelo.png"
)


fig.savefig(
    ARCHIVO_HISTOGRAMAS,
    dpi=DPI,
    bbox_inches="tight"
)


plt.close(fig)


print("\nHistograma guardado:")
print(ARCHIVO_HISTOGRAMAS.resolve())


# ============================================================
# 4. ECDF POR MODELO
# ============================================================

print("\n" + "=" * 80)
print("4. GENERANDO ECDF POR MODELO")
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
            "Hm0 [m]"
        ]


        if serie.empty:
            continue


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
        "Hm0 [m]"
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


handles, labels = (
    axes[0]
    .get_legend_handles_labels()
)


fig.legend(
    handles,
    labels,
    loc="upper center",
    ncol=3,
    bbox_to_anchor=(0.5, 0.96)
)


fig.suptitle(
    "Función de distribución empírica acumulada de Hm0",
    fontsize=15
)


fig.tight_layout(
    rect=[
        0,
        0,
        1,
        0.91
    ]
)


ARCHIVO_ECDF_MODELOS = (
    CARPETA_SALIDA
    / "08_ecdf_hm0_por_modelo.png"
)


fig.savefig(
    ARCHIVO_ECDF_MODELOS,
    dpi=DPI,
    bbox_inches="tight"
)


plt.close(fig)


print("\nECDF por modelo guardada:")
print(ARCHIVO_ECDF_MODELOS.resolve())


# ============================================================
# 5. BOXPLOTS POR MODELO
# ============================================================

print("\n" + "=" * 80)
print("5. GENERANDO BOXPLOTS")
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


    datos_modelo = df[
        df["modelo"]
        ==
        modelo
    ]


    datos_boxplot = []


    etiquetas = []


    for escenario in ORDEN_ESCENARIOS:

        datos = (
            datos_modelo.loc[
                datos_modelo["escenario"]
                ==
                escenario,
                "Hm0 [m]"
            ]
            .dropna()
            .to_numpy()
        )


        if len(datos) == 0:
            continue


        datos_boxplot.append(
            datos
        )


        etiquetas.append(
            escenario
        )


    # Compatibilidad entre versiones de matplotlib

    try:

        ax.boxplot(
            datos_boxplot,
            tick_labels=etiquetas,
            showfliers=False
        )

    except TypeError:

        ax.boxplot(
            datos_boxplot,
            labels=etiquetas,
            showfliers=False
        )


    ax.set_title(
        modelo
    )


    ax.set_ylabel(
        "Hm0 [m]"
    )


    ax.tick_params(
        axis="x",
        rotation=20
    )


    ax.grid(
        axis="y",
        alpha=0.25
    )


fig.suptitle(
    "Distribución de Hm0 por escenario climático",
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


ARCHIVO_BOXPLOTS = (
    CARPETA_SALIDA
    / "08_boxplots_hm0_por_modelo.png"
)


fig.savefig(
    ARCHIVO_BOXPLOTS,
    dpi=DPI,
    bbox_inches="tight"
)


plt.close(fig)


print("\nBoxplots guardados:")
print(ARCHIVO_BOXPLOTS.resolve())


# ============================================================
# 6. ECDF MULTIMODELO POR ESCENARIO
# ============================================================

print("\n" + "=" * 80)
print("6. GENERANDO ECDF MULTIMODELO")
print("=" * 80)


archivos_ecdf_multimodelo = []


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


        x, y = calcular_ecdf(
            serie
        )


        ax.plot(
            x,
            y,
            linewidth=1.4,
            label=modelo
        )


    ax.set_xlabel(
        "Hm0 [m]"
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


    ax.legend(
        title="Modelo"
    )


    ax.set_title(
        f"ECDF multimodelo de Hm0 - {escenario}"
    )


    plt.tight_layout()


    nombre_seguro = limpiar_nombre_archivo(
        escenario
    )


    archivo = (
        CARPETA_SALIDA
        /
        f"08_ecdf_multimodelo_{nombre_seguro}.png"
    )


    fig.savefig(
        archivo,
        dpi=DPI,
        bbox_inches="tight"
    )


    plt.close(fig)


    archivos_ecdf_multimodelo.append(
        archivo
    )


    print(
        f"\nECDF {escenario}:"
    )

    print(
        archivo.resolve()
    )


# ============================================================
# 7. GRÁFICO DE PERCENTILES MULTIMODELO
# ============================================================

print("\n" + "=" * 80)
print("7. GENERANDO RESUMEN DE PERCENTILES")
print("=" * 80)


# ============================================================
# ASEGURAR ORDEN DE ESCENARIOS
# ============================================================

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
            "P50_m",
            "P95_m",
            "P99_m"
        ]
    ]
    .mean()
    .reindex(
        ORDEN_ESCENARIOS
    )
)


fig = plt.figure(
    figsize=(9, 6)
)


ax = plt.gca()


for columna, etiqueta in [

    (
        "P50_m",
        "P50 / Mediana"
    ),

    (
        "P95_m",
        "P95"
    ),

    (
        "P99_m",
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


ax.set_ylabel(
    "Hm0 [m]"
)


ax.set_xlabel(
    "Escenario climático"
)


ax.set_title(
    "Percentiles multimodelo de Hm0"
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
    / "08_percentiles_multimodelo_hm0.png"
)


fig.savefig(
    ARCHIVO_PERCENTILES,
    dpi=DPI,
    bbox_inches="tight"
)


plt.close(fig)


print("\nResumen de percentiles guardado:")
print(ARCHIVO_PERCENTILES.resolve())


# ============================================================
# 8. CREAR CATÁLOGO DE FIGURAS
# ============================================================

print("\n" + "=" * 80)
print("8. CREANDO CATÁLOGO DE FIGURAS")
print("=" * 80)


catalogo = [

    {
        "Archivo":
            ARCHIVO_HISTOGRAMAS.name,

        "Tipo":
            "Histograma",

        "Descripcion":
            (
                "Comparación de la densidad empírica "
                "de Hm0 entre escenarios para cada modelo."
            )
    },

    {
        "Archivo":
            ARCHIVO_ECDF_MODELOS.name,

        "Tipo":
            "ECDF",

        "Descripcion":
            (
                "Comparación de la distribución "
                "empírica acumulada entre escenarios "
                "para cada modelo."
            )
    },

    {
        "Archivo":
            ARCHIVO_BOXPLOTS.name,

        "Tipo":
            "Boxplot",

        "Descripcion":
            (
                "Comparación de mediana y dispersión "
                "de Hm0 entre escenarios."
            )
    },

    {
        "Archivo":
            ARCHIVO_PERCENTILES.name,

        "Tipo":
            "Percentiles",

        "Descripcion":
            (
                "Evolución multimodelo de P50, "
                "P95 y P99 entre escenarios."
            )
    }
]


for archivo in archivos_ecdf_multimodelo:

    catalogo.append(
        {
            "Archivo":
                archivo.name,

            "Tipo":
                "ECDF multimodelo",

            "Descripcion":
                (
                    "Comparación de los seis modelos "
                    "dentro de un mismo escenario."
                )
        }
    )


catalogo = pd.DataFrame(
    catalogo
)


ARCHIVO_CATALOGO = (
    CARPETA_SALIDA
    / "08_catalogo_graficos.csv"
)


catalogo.to_csv(
    ARCHIVO_CATALOGO,
    index=False
)


print("\nCatálogo guardado:")
print(ARCHIVO_CATALOGO.resolve())


# ============================================================
# 9. MOSTRAR ARCHIVOS GENERADOS
# ============================================================

print("\n" + "=" * 80)
print("9. ARCHIVOS GENERADOS")
print("=" * 80)


archivos_generados = [

    ARCHIVO_HISTOGRAMAS,

    ARCHIVO_ECDF_MODELOS,

    ARCHIVO_BOXPLOTS,

    *archivos_ecdf_multimodelo,

    ARCHIVO_PERCENTILES,

    ARCHIVO_CATALOGO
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
            f"\n   Tamaño: {tamano_mb:.2f} MB"
            f"\n   Ruta: {archivo.resolve()}"
        )


# ============================================================
# 10. RESUMEN FINAL
# ============================================================

print("\n" + "=" * 80)
print("RESUMEN FINAL")
print("=" * 80)


print(
    f"\nRegistros utilizados: "
    f"{len(df):,}"
)


print(
    f"Modelos representados: "
    f"{len(modelos)}"
)


print(
    f"Escenarios representados: "
    f"{df['escenario'].nunique()}"
)


print(
    f"Figuras generadas: "
    f"{len(archivos_generados) - 1}"
)


print(
    "\nSe generaron:"
    "\n- histogramas por modelo"
    "\n- ECDF por modelo"
    "\n- boxplots por modelo"
    "\n- ECDF multimodelo por escenario"
    "\n- resumen gráfico de P50, P95 y P99"
)


print("\n" + "=" * 80)
print("OBJETIVO 1 - ETAPA GRÁFICA DE Hm0 FINALIZADA")
print("=" * 80)