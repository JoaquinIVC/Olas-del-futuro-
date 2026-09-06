import pandas as pd
import numpy as np
from pathlib import Path


# ============================================================
# CONFIGURACIÓN
# ============================================================

# El código está dentro de:
#
# proyecto/codigos/
#
# Por eso subimos un nivel para llegar
# a la carpeta principal del proyecto.

BASE = Path(__file__).resolve().parent.parent


# ============================================================
# ARCHIVOS DE Hm0
# ============================================================

ARCHIVO_HM0_SINTESIS = (
    BASE
    / "data"
    / "processed"
    / "objetivo1_hm0"
    / "07_sintesis_multimodelo_hm0.csv"
)


ARCHIVO_HM0_CAMBIOS = (
    BASE
    / "data"
    / "processed"
    / "objetivo1_hm0"
    / "07_sintesis_cambios_hm0.csv"
)


ARCHIVO_HM0_EXCEDENCIAS = (
    BASE
    / "data"
    / "processed"
    / "objetivo1_hm0"
    / "graficos_08b"
    / "08b_sintesis_excedencias_multimodelo.csv"
)


# ============================================================
# ARCHIVOS DE WINDSPEED
# ============================================================

ARCHIVO_WIND_SINTESIS = (
    BASE
    / "data"
    / "processed"
    / "objetivo1_viento"
    / "09_sintesis_multimodelo_windspeed.csv"
)


ARCHIVO_WIND_CAMBIOS = (
    BASE
    / "data"
    / "processed"
    / "objetivo1_viento"
    / "09_sintesis_cambios_windspeed.csv"
)


# ============================================================
# ARCHIVOS DE WINDDIR
# ============================================================

ARCHIVO_WINDDIR_CIRCULAR = (
    BASE
    / "data"
    / "processed"
    / "objetivo1_viento"
    / "09_sintesis_multimodelo_winddir.csv"
)


ARCHIVO_WINDDIR_SECTORES = (
    BASE
    / "data"
    / "processed"
    / "objetivo1_viento"
    / "graficos_10"
    / "10_sintesis_multimodelo_winddir_8_sectores.csv"
)


# ============================================================
# CARPETA DE SALIDA
# ============================================================

CARPETA_SALIDA = (
    BASE
    / "data"
    / "processed"
    / "resumen_objetivo1"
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
# FUNCIÓN AUXILIAR
# ============================================================

def diferencia_angular(grados_final, grados_inicial):

    """
    Calcula la diferencia angular más corta
    entre dos direcciones.

    El resultado queda entre -180° y +180°.
    """

    diferencia = (
        grados_final
        -
        grados_inicial
        +
        180
    ) % 360 - 180

    return diferencia


# ============================================================
# INICIO
# ============================================================

print("=" * 80)
print("RESUMEN FINAL DEL OBJETIVO 1")
print("=" * 80)


print(
    "\nObjetivo:"
    "\nCaracterizar estadísticamente la distribución empírica "
    "de Hm0 y del viento en los tres escenarios climáticos."
)


# ============================================================
# 1. COMPROBAR ARCHIVOS
# ============================================================

print("\n" + "=" * 80)
print("1. COMPROBANDO ARCHIVOS DE ENTRADA")
print("=" * 80)


archivos_entrada = [

    ARCHIVO_HM0_SINTESIS,

    ARCHIVO_HM0_CAMBIOS,

    ARCHIVO_HM0_EXCEDENCIAS,

    ARCHIVO_WIND_SINTESIS,

    ARCHIVO_WIND_CAMBIOS,

    ARCHIVO_WINDDIR_CIRCULAR,

    ARCHIVO_WINDDIR_SECTORES
]


faltantes = []


for archivo in archivos_entrada:

    if archivo.exists():

        print(
            f"\nOK:"
            f"\n{archivo.resolve()}"
        )

    else:

        faltantes.append(
            archivo
        )

        print(
            f"\nFALTA:"
            f"\n{archivo.resolve()}"
        )


if len(faltantes) > 0:

    print(
        "\nNo se puede continuar."
        "\nFaltan archivos necesarios."
    )

    raise FileNotFoundError(
        "Uno o más archivos de entrada no existen."
    )


print(
    "\nTodos los archivos necesarios fueron encontrados."
)


# ============================================================
# 2. CARGAR RESULTADOS
# ============================================================

print("\n" + "=" * 80)
print("2. CARGANDO RESULTADOS")
print("=" * 80)


hm0_sintesis = pd.read_csv(
    ARCHIVO_HM0_SINTESIS
)


hm0_cambios = pd.read_csv(
    ARCHIVO_HM0_CAMBIOS
)


hm0_excedencias = pd.read_csv(
    ARCHIVO_HM0_EXCEDENCIAS
)


wind_sintesis = pd.read_csv(
    ARCHIVO_WIND_SINTESIS
)


wind_cambios = pd.read_csv(
    ARCHIVO_WIND_CAMBIOS
)


winddir_circular = pd.read_csv(
    ARCHIVO_WINDDIR_CIRCULAR
)


winddir_sectores = pd.read_csv(
    ARCHIVO_WINDDIR_SECTORES
)


print(
    "\nArchivos cargados correctamente."
)


# ============================================================
# 3. TABLA RESUMEN DE Hm0
# ============================================================

print("\n" + "=" * 80)
print("3. CREANDO TABLA RESUMEN DE Hm0")
print("=" * 80)


filas_hm0 = []


for escenario in ORDEN_ESCENARIOS:

    datos = hm0_sintesis[
        hm0_sintesis["Escenario"]
        ==
        escenario
    ]


    if datos.empty:

        continue


    datos = datos.iloc[0]


    fila = {

        "Escenario":
            escenario,

        "N_modelos":
            int(
                datos["N_modelos"]
            ),

        "Media_Hm0_m":
            datos[
                "Media_m_Promedio_modelos"
            ],

        "Mediana_Hm0_m":
            datos[
                "Mediana_m_Promedio_modelos"
            ],

        "Desv_est_Hm0_m":
            datos[
                "Desv_est_m_Promedio_modelos"
            ],

        "P90_Hm0_m":
            datos[
                "P90_m_Promedio_modelos"
            ],

        "P95_Hm0_m":
            datos[
                "P95_m_Promedio_modelos"
            ],

        "P99_Hm0_m":
            datos[
                "P99_m_Promedio_modelos"
            ],

        "Max_Hm0_promedio_modelos_m":
            datos[
                "Max_m_Promedio_modelos"
            ]
    }


    # --------------------------------------------------------
    # AGREGAR EXCEDENCIAS
    # --------------------------------------------------------

    excedencias_escenario = (
        hm0_excedencias[
            hm0_excedencias["Escenario"]
            ==
            escenario
        ]
    )


    for umbral in [
        3.0,
        3.5,
        4.0,
        4.5,
        5.0
    ]:

        dato_umbral = (
            excedencias_escenario[
                excedencias_escenario[
                    "Umbral_Hm0_m"
                ]
                ==
                umbral
            ]
        )


        if not dato_umbral.empty:

            porcentaje = (
                dato_umbral.iloc[0]
                [
                    "Promedio_modelos_pct"
                ]
            )

        else:

            porcentaje = np.nan


        nombre_umbral = str(
            umbral
        ).replace(
            ".",
            "_"
        )


        fila[
            f"Excede_{nombre_umbral}m_pct"
        ] = porcentaje


    filas_hm0.append(
        fila
    )


tabla_hm0 = pd.DataFrame(
    filas_hm0
)


tabla_hm0["Escenario"] = pd.Categorical(
    tabla_hm0["Escenario"],
    categories=ORDEN_ESCENARIOS,
    ordered=True
)


tabla_hm0 = (
    tabla_hm0
    .sort_values(
        "Escenario"
    )
    .reset_index(
        drop=True
    )
)


print(
    "\nTABLA RESUMEN DE Hm0:\n"
)


print(
    tabla_hm0
    .round(4)
    .to_string(
        index=False
    )
)


# ============================================================
# GUARDAR TABLA Hm0
# ============================================================

ARCHIVO_RESUMEN_HM0 = (
    CARPETA_SALIDA
    / "11_resumen_hm0.csv"
)


tabla_hm0.round(
    6
).to_csv(
    ARCHIVO_RESUMEN_HM0,
    index=False
)


# ============================================================
# 4. TABLA RESUMEN DE WINDSPEED
# ============================================================

print("\n" + "=" * 80)
print("4. CREANDO TABLA RESUMEN DE WINDSPEED")
print("=" * 80)


filas_windspeed = []


for escenario in ORDEN_ESCENARIOS:

    datos = wind_sintesis[
        wind_sintesis["Escenario"]
        ==
        escenario
    ]


    if datos.empty:

        continue


    datos = datos.iloc[0]


    fila = {

        "Escenario":
            escenario,

        "N_modelos":
            int(
                datos[
                    "N_modelos"
                ]
            ),

        "Media_windspeed":
            datos[
                "Media_Promedio_modelos"
            ],

        "Mediana_windspeed":
            datos[
                "Mediana_Promedio_modelos"
            ],

        "Desv_est_windspeed":
            datos[
                "Desv_est_Promedio_modelos"
            ],

        "P90_windspeed":
            datos[
                "P90_Promedio_modelos"
            ],

        "P95_windspeed":
            datos[
                "P95_Promedio_modelos"
            ],

        "P99_windspeed":
            datos[
                "P99_Promedio_modelos"
            ],

        "Max_windspeed_promedio_modelos":
            datos[
                "Max_Promedio_modelos"
            ]
    }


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
        "Escenario"
    )
    .reset_index(
        drop=True
    )
)


print(
    "\nTABLA RESUMEN DE WINDSPEED:\n"
)


print(
    tabla_windspeed
    .round(4)
    .to_string(
        index=False
    )
)


ARCHIVO_RESUMEN_WINDSPEED = (
    CARPETA_SALIDA
    / "11_resumen_windspeed.csv"
)


tabla_windspeed.round(
    6
).to_csv(
    ARCHIVO_RESUMEN_WINDSPEED,
    index=False
)


# ============================================================
# 5. TABLA RESUMEN DE WINDDIR
# ============================================================

print("\n" + "=" * 80)
print("5. CREANDO TABLA RESUMEN DE WINDDIR")
print("=" * 80)


filas_winddir = []


for escenario in ORDEN_ESCENARIOS:

    circular = (
        winddir_circular[
            winddir_circular["Escenario"]
            ==
            escenario
        ]
    )


    sectores = (
        winddir_sectores[
            winddir_sectores["Escenario"]
            ==
            escenario
        ]
    )


    if circular.empty:

        continue


    circular = (
        circular.iloc[0]
    )


    fila = {

        "Escenario":
            escenario,

        "N_modelos":
            int(
                circular[
                    "N_modelos"
                ]
            ),

        "Direccion_media_circular_deg":
            circular[
                "Direccion_media_circular_modelos_deg"
            ],

        "R_direccion_entre_modelos":
            circular[
                "R_direccion_entre_modelos"
            ],

        "R_interno_promedio":
            circular[
                "R_interno_promedio"
            ],

        "Desv_circular_promedio_deg":
            circular[
                "Desv_circular_promedio_deg"
            ]
    }


    # --------------------------------------------------------
    # EXTRAER SECTORES IMPORTANTES
    # --------------------------------------------------------

    for sector in [
        "N",
        "S",
        "SW",
        "NW"
    ]:

        dato_sector = (
            sectores[
                sectores["Sector"]
                ==
                sector
            ]
        )


        if not dato_sector.empty:

            valor = (
                dato_sector.iloc[0]
                [
                    "Promedio_modelos_pct"
                ]
            )

        else:

            valor = np.nan


        fila[
            f"Sector_{sector}_pct"
        ] = valor


    # S + SW

    fila[
        "Sector_S_SW_pct"
    ] = (
        fila[
            "Sector_S_pct"
        ]
        +
        fila[
            "Sector_SW_pct"
        ]
    )


    filas_winddir.append(
        fila
    )


tabla_winddir = pd.DataFrame(
    filas_winddir
)


tabla_winddir["Escenario"] = pd.Categorical(
    tabla_winddir["Escenario"],
    categories=ORDEN_ESCENARIOS,
    ordered=True
)


tabla_winddir = (
    tabla_winddir
    .sort_values(
        "Escenario"
    )
    .reset_index(
        drop=True
    )
)


# ============================================================
# CAMBIOS RESPECTO DEL HISTÓRICO
# ============================================================

historico_dir = tabla_winddir[
    tabla_winddir["Escenario"]
    ==
    "Historical"
].iloc[0]


direccion_hist = (
    historico_dir[
        "Direccion_media_circular_deg"
    ]
)


sector_ssw_hist = (
    historico_dir[
        "Sector_S_SW_pct"
    ]
)


cambios_direccion = []

cambios_ssw = []


for _, fila in tabla_winddir.iterrows():

    diferencia_dir = diferencia_angular(
        fila[
            "Direccion_media_circular_deg"
        ],
        direccion_hist
    )


    diferencia_ssw = (
        fila[
            "Sector_S_SW_pct"
        ]
        -
        sector_ssw_hist
    )


    cambios_direccion.append(
        diferencia_dir
    )


    cambios_ssw.append(
        diferencia_ssw
    )


tabla_winddir[
    "Cambio_direccion_vs_Historical_deg"
] = cambios_direccion


tabla_winddir[
    "Cambio_S_SW_vs_Historical_puntos_pct"
] = cambios_ssw


print(
    "\nTABLA RESUMEN DE WINDDIR:\n"
)


print(
    tabla_winddir
    .round(4)
    .to_string(
        index=False
    )
)


ARCHIVO_RESUMEN_WINDDIR = (
    CARPETA_SALIDA
    / "11_resumen_winddir.csv"
)


tabla_winddir.round(
    6
).to_csv(
    ARCHIVO_RESUMEN_WINDDIR,
    index=False
)


# ============================================================
# 6. TABLA ÚNICA DE CAMBIOS
# ============================================================

print("\n" + "=" * 80)
print("6. CREANDO TABLA DE CAMBIOS ENTRE ESCENARIOS")
print("=" * 80)


filas_cambios = []


# ============================================================
# Hm0
# ============================================================

for comparacion in [
    "Mid vs Historical",
    "End vs Historical"
]:

    datos = hm0_cambios[
        hm0_cambios["Comparacion"]
        ==
        comparacion
    ]


    if datos.empty:

        continue


    datos = datos.iloc[0]


    fila = {

        "Variable":
            "Hm0",

        "Comparacion":
            comparacion,

        "N_modelos":
            int(
                datos[
                    "N_modelos"
                ]
            ),

        "Delta_Media_pct":
            datos[
                "Delta_Media_pct_Promedio"
            ],

        "Delta_Mediana_pct":
            datos[
                "Delta_Mediana_pct_Promedio"
            ],

        "Delta_P90_pct":
            datos[
                "Delta_P90_pct_Promedio"
            ],

        "Delta_P95_pct":
            datos[
                "Delta_P95_pct_Promedio"
            ],

        "Delta_P99_pct":
            datos[
                "Delta_P99_pct_Promedio"
            ],

        "Cambio_excedencia_4m_pct":
            np.nan,

        "Cambio_excedencia_5m_pct":
            np.nan
    }


    # --------------------------------------------------------
    # CAMBIO RELATIVO DE EXCEDENCIAS
    # --------------------------------------------------------

    if comparacion.startswith(
        "Mid"
    ):

        escenario_futuro = (
            "Mid RCP8.5"
        )

    else:

        escenario_futuro = (
            "End RCP8.5"
        )


    for umbral in [
        4.0,
        5.0
    ]:

        historico = (
            hm0_excedencias[
                (
                    hm0_excedencias["Escenario"]
                    ==
                    "Historical"
                )
                &
                (
                    hm0_excedencias["Umbral_Hm0_m"]
                    ==
                    umbral
                )
            ]
        )


        futuro = (
            hm0_excedencias[
                (
                    hm0_excedencias["Escenario"]
                    ==
                    escenario_futuro
                )
                &
                (
                    hm0_excedencias["Umbral_Hm0_m"]
                    ==
                    umbral
                )
            ]
        )


        if (
            not historico.empty
            and
            not futuro.empty
        ):

            valor_hist = (
                historico.iloc[0]
                [
                    "Promedio_modelos_pct"
                ]
            )


            valor_futuro = (
                futuro.iloc[0]
                [
                    "Promedio_modelos_pct"
                ]
            )


            if valor_hist != 0:

                cambio_relativo = (
                    (
                        valor_futuro
                        -
                        valor_hist
                    )
                    /
                    valor_hist
                    *
                    100
                )

            else:

                cambio_relativo = np.nan


            if umbral == 4.0:

                fila[
                    "Cambio_excedencia_4m_pct"
                ] = cambio_relativo

            elif umbral == 5.0:

                fila[
                    "Cambio_excedencia_5m_pct"
                ] = cambio_relativo


    filas_cambios.append(
        fila
    )


# ============================================================
# WINDSPEED
# ============================================================

for comparacion in [
    "Mid vs Historical",
    "End vs Historical"
]:

    datos = wind_cambios[
        wind_cambios["Comparacion"]
        ==
        comparacion
    ]


    if datos.empty:

        continue


    datos = datos.iloc[0]


    fila = {

        "Variable":
            "windspeed",

        "Comparacion":
            comparacion,

        "N_modelos":
            int(
                datos[
                    "N_modelos"
                ]
            ),

        "Delta_Media_pct":
            datos[
                "Delta_Media_pct_Promedio"
            ],

        "Delta_Mediana_pct":
            datos[
                "Delta_Mediana_pct_Promedio"
            ],

        "Delta_P90_pct":
            datos[
                "Delta_P90_pct_Promedio"
            ],

        "Delta_P95_pct":
            datos[
                "Delta_P95_pct_Promedio"
            ],

        "Delta_P99_pct":
            datos[
                "Delta_P99_pct_Promedio"
            ],

        "Cambio_excedencia_4m_pct":
            np.nan,

        "Cambio_excedencia_5m_pct":
            np.nan
    }


    filas_cambios.append(
        fila
    )


tabla_cambios = pd.DataFrame(
    filas_cambios
)


print(
    "\nTABLA DE CAMBIOS:\n"
)


print(
    tabla_cambios
    .round(3)
    .to_string(
        index=False
    )
)


ARCHIVO_CAMBIOS = (
    CARPETA_SALIDA
    / "11_cambios_objetivo1.csv"
)


tabla_cambios.round(
    6
).to_csv(
    ARCHIVO_CAMBIOS,
    index=False
)


# ============================================================
# 7. EXTRAER VALORES CLAVE PARA EL RESUMEN NARRATIVO
# ============================================================

print("\n" + "=" * 80)
print("7. CREANDO RESUMEN NARRATIVO")
print("=" * 80)


# ------------------------------------------------------------
# Hm0 - escenario Historical
# ------------------------------------------------------------

hm0_hist = tabla_hm0[
    tabla_hm0["Escenario"]
    ==
    "Historical"
].iloc[0]


hm0_mid = tabla_hm0[
    tabla_hm0["Escenario"]
    ==
    "Mid RCP8.5"
].iloc[0]


hm0_end = tabla_hm0[
    tabla_hm0["Escenario"]
    ==
    "End RCP8.5"
].iloc[0]


# ------------------------------------------------------------
# Windspeed
# ------------------------------------------------------------

wind_hist = tabla_windspeed[
    tabla_windspeed["Escenario"]
    ==
    "Historical"
].iloc[0]


wind_mid = tabla_windspeed[
    tabla_windspeed["Escenario"]
    ==
    "Mid RCP8.5"
].iloc[0]


wind_end = tabla_windspeed[
    tabla_windspeed["Escenario"]
    ==
    "End RCP8.5"
].iloc[0]


# ------------------------------------------------------------
# Winddir
# ------------------------------------------------------------

dir_hist = tabla_winddir[
    tabla_winddir["Escenario"]
    ==
    "Historical"
].iloc[0]


dir_mid = tabla_winddir[
    tabla_winddir["Escenario"]
    ==
    "Mid RCP8.5"
].iloc[0]


dir_end = tabla_winddir[
    tabla_winddir["Escenario"]
    ==
    "End RCP8.5"
].iloc[0]


# ------------------------------------------------------------
# Cambios
# ------------------------------------------------------------

cambio_hm0_mid = tabla_cambios[
    (
        tabla_cambios["Variable"]
        ==
        "Hm0"
    )
    &
    (
        tabla_cambios["Comparacion"]
        ==
        "Mid vs Historical"
    )
].iloc[0]


cambio_hm0_end = tabla_cambios[
    (
        tabla_cambios["Variable"]
        ==
        "Hm0"
    )
    &
    (
        tabla_cambios["Comparacion"]
        ==
        "End vs Historical"
    )
].iloc[0]


cambio_wind_mid = tabla_cambios[
    (
        tabla_cambios["Variable"]
        ==
        "windspeed"
    )
    &
    (
        tabla_cambios["Comparacion"]
        ==
        "Mid vs Historical"
    )
].iloc[0]


cambio_wind_end = tabla_cambios[
    (
        tabla_cambios["Variable"]
        ==
        "windspeed"
    )
    &
    (
        tabla_cambios["Comparacion"]
        ==
        "End vs Historical"
    )
].iloc[0]


# ============================================================
# 8. CREAR TEXTO
# ============================================================

texto = f"""
RESUMEN NUMÉRICO DEL OBJETIVO 1
================================

NODO DE ESTUDIO
---------------
Longitud: -73.0°
Latitud:  -33.0°

ESCENARIOS
----------
Historical: 1985-2004
Mid RCP8.5:  2026-2045
End RCP8.5:  2081-2100

Nota:
Para HadGEM2-ES, los períodos futuros disponibles de Hm0
terminan en 2044 y 2099 respectivamente.


1. Hm0
======

La síntesis de Hm0 utiliza seis modelos climáticos.

Historical:
- Media multimodelo: {hm0_hist['Media_Hm0_m']:.4f} m
- Mediana multimodelo: {hm0_hist['Mediana_Hm0_m']:.4f} m
- P95: {hm0_hist['P95_Hm0_m']:.4f} m
- P99: {hm0_hist['P99_Hm0_m']:.4f} m
- Registros Hm0 > 4 m: {hm0_hist['Excede_4_0m_pct']:.4f} %
- Registros Hm0 > 5 m: {hm0_hist['Excede_5_0m_pct']:.4f} %

Mid RCP8.5:
- Media multimodelo: {hm0_mid['Media_Hm0_m']:.4f} m
- Mediana multimodelo: {hm0_mid['Mediana_Hm0_m']:.4f} m
- P95: {hm0_mid['P95_Hm0_m']:.4f} m
- P99: {hm0_mid['P99_Hm0_m']:.4f} m
- Cambio de media respecto a Historical:
  {cambio_hm0_mid['Delta_Media_pct']:.3f} %
- Cambio de P95 respecto a Historical:
  {cambio_hm0_mid['Delta_P95_pct']:.3f} %
- Cambio de P99 respecto a Historical:
  {cambio_hm0_mid['Delta_P99_pct']:.3f} %

End RCP8.5:
- Media multimodelo: {hm0_end['Media_Hm0_m']:.4f} m
- Mediana multimodelo: {hm0_end['Mediana_Hm0_m']:.4f} m
- P95: {hm0_end['P95_Hm0_m']:.4f} m
- P99: {hm0_end['P99_Hm0_m']:.4f} m
- Cambio de media respecto a Historical:
  {cambio_hm0_end['Delta_Media_pct']:.3f} %
- Cambio de mediana respecto a Historical:
  {cambio_hm0_end['Delta_Mediana_pct']:.3f} %
- Cambio de P95 respecto a Historical:
  {cambio_hm0_end['Delta_P95_pct']:.3f} %
- Cambio de P99 respecto a Historical:
  {cambio_hm0_end['Delta_P99_pct']:.3f} %
- Registros Hm0 > 4 m: {hm0_end['Excede_4_0m_pct']:.4f} %
- Registros Hm0 > 5 m: {hm0_end['Excede_5_0m_pct']:.4f} %
- Cambio relativo de registros > 4 m:
  {cambio_hm0_end['Cambio_excedencia_4m_pct']:.3f} %
- Cambio relativo de registros > 5 m:
  {cambio_hm0_end['Cambio_excedencia_5m_pct']:.3f} %

Interpretación descriptiva:
La distribución de Hm0 presenta cambios reducidos entre el
período Historical y Mid RCP8.5. En End RCP8.5 aparece una
reducción más clara, cuya magnitud aumenta hacia la cola
superior de la distribución.


2. WINDSPEED
============

La síntesis de windspeed utiliza cinco modelos climáticos.

Historical:
- Media multimodelo: {wind_hist['Media_windspeed']:.4f}
- Mediana multimodelo: {wind_hist['Mediana_windspeed']:.4f}
- P95: {wind_hist['P95_windspeed']:.4f}
- P99: {wind_hist['P99_windspeed']:.4f}

Mid RCP8.5:
- Media multimodelo: {wind_mid['Media_windspeed']:.4f}
- Mediana multimodelo: {wind_mid['Mediana_windspeed']:.4f}
- P95: {wind_mid['P95_windspeed']:.4f}
- P99: {wind_mid['P99_windspeed']:.4f}
- Cambio de media respecto a Historical:
  {cambio_wind_mid['Delta_Media_pct']:.3f} %
- Cambio de P95:
  {cambio_wind_mid['Delta_P95_pct']:.3f} %
- Cambio de P99:
  {cambio_wind_mid['Delta_P99_pct']:.3f} %

End RCP8.5:
- Media multimodelo: {wind_end['Media_windspeed']:.4f}
- Mediana multimodelo: {wind_end['Mediana_windspeed']:.4f}
- P95: {wind_end['P95_windspeed']:.4f}
- P99: {wind_end['P99_windspeed']:.4f}
- Cambio de media respecto a Historical:
  {cambio_wind_end['Delta_Media_pct']:.3f} %
- Cambio de mediana respecto a Historical:
  {cambio_wind_end['Delta_Mediana_pct']:.3f} %
- Cambio de P95:
  {cambio_wind_end['Delta_P95_pct']:.3f} %
- Cambio de P99:
  {cambio_wind_end['Delta_P99_pct']:.3f} %

Interpretación descriptiva:
La zona central de la distribución de windspeed permanece
relativamente estable y presenta un ligero aumento, mientras
los percentiles superiores disminuyen hacia End RCP8.5.
La magnitud de la respuesta varía entre modelos.


3. WINDDIR
==========

Historical:
- Dirección media circular:
  {dir_hist['Direccion_media_circular_deg']:.2f}°
- R interno promedio:
  {dir_hist['R_interno_promedio']:.4f}
- Desviación circular promedio:
  {dir_hist['Desv_circular_promedio_deg']:.2f}°
- Sector angular S:
  {dir_hist['Sector_S_pct']:.2f} %
- Sector angular SW:
  {dir_hist['Sector_SW_pct']:.2f} %
- Sectores S + SW:
  {dir_hist['Sector_S_SW_pct']:.2f} %

Mid RCP8.5:
- Dirección media circular:
  {dir_mid['Direccion_media_circular_deg']:.2f}°
- R interno promedio:
  {dir_mid['R_interno_promedio']:.4f}
- Desviación circular promedio:
  {dir_mid['Desv_circular_promedio_deg']:.2f}°
- Sectores S + SW:
  {dir_mid['Sector_S_SW_pct']:.2f} %

End RCP8.5:
- Dirección media circular:
  {dir_end['Direccion_media_circular_deg']:.2f}°
- Cambio angular respecto a Historical:
  {dir_end['Cambio_direccion_vs_Historical_deg']:.2f}°
- R interno promedio:
  {dir_end['R_interno_promedio']:.4f}
- Desviación circular promedio:
  {dir_end['Desv_circular_promedio_deg']:.2f}°
- Sector angular S:
  {dir_end['Sector_S_pct']:.2f} %
- Sector angular SW:
  {dir_end['Sector_SW_pct']:.2f} %
- Sectores S + SW:
  {dir_end['Sector_S_SW_pct']:.2f} %
- Cambio S + SW respecto a Historical:
  {dir_end['Cambio_S_SW_vs_Historical_puntos_pct']:.2f}
  puntos porcentuales

Interpretación descriptiva:
La orientación media circular cambia poco entre escenarios,
pero la distribución direccional se vuelve más concentrada
hacia End RCP8.5.

Esto se evidencia mediante:
- aumento de R;
- disminución de la desviación circular;
- aumento de la proporción de registros en los sectores
  angulares S y SW.


ADVERTENCIA SOBRE WINDDIR
=========================

Los sectores N, NE, E, SE, S, SW, W y NW describen únicamente
la orientación angular contenida en la variable winddir.

Antes de afirmar que el viento "proviene de" o "se dirige hacia"
estos sectores se debe verificar la convención utilizada por
la fuente original de datos.


CONCLUSIÓN GENERAL DEL OBJETIVO 1
=================================

Los resultados muestran que el escenario Mid RCP8.5 mantiene,
en términos generales, características similares al período
Historical tanto para Hm0 como para windspeed.

En End RCP8.5 se observa una modificación más clara de las
distribuciones. Para Hm0, la reducción es más pronunciada en
los percentiles y niveles de excedencia asociados a la cola
superior. Para windspeed, las medidas centrales permanecen
relativamente estables mientras los percentiles superiores
disminuyen.

En términos direccionales, winddir presenta una mayor
concentración angular hacia End RCP8.5, con un incremento de
la participación conjunta de los sectores S y SW.

Todos estos resultados corresponden a una caracterización
estadística descriptiva y empírica. No representan todavía
pruebas de significancia estadística, ajustes probabilísticos
ni estimaciones de períodos de retorno.
"""


# ============================================================
# GUARDAR RESUMEN NARRATIVO
# ============================================================

ARCHIVO_RESUMEN_TEXTO = (
    CARPETA_SALIDA
    / "11_resumen_narrativo_objetivo1.txt"
)


with open(
    ARCHIVO_RESUMEN_TEXTO,
    "w",
    encoding="utf-8"
) as archivo:

    archivo.write(
        texto.strip()
    )


# ============================================================
# MOSTRAR RESUMEN EN TERMINAL
# ============================================================

print(
    texto
)


# ============================================================
# 9. CREAR TABLA COMPACTA FINAL DE ESCENARIOS
# ============================================================

print("\n" + "=" * 80)
print("8. CREANDO TABLA COMPACTA FINAL")
print("=" * 80)


tabla_final = pd.DataFrame(
    {

        "Escenario":
            ORDEN_ESCENARIOS,

        # Hm0
        "Hm0_Media_m":
            tabla_hm0[
                "Media_Hm0_m"
            ].to_numpy(),

        "Hm0_P95_m":
            tabla_hm0[
                "P95_Hm0_m"
            ].to_numpy(),

        "Hm0_P99_m":
            tabla_hm0[
                "P99_Hm0_m"
            ].to_numpy(),

        "Hm0_mayor_4m_pct":
            tabla_hm0[
                "Excede_4_0m_pct"
            ].to_numpy(),

        "Hm0_mayor_5m_pct":
            tabla_hm0[
                "Excede_5_0m_pct"
            ].to_numpy(),

        # Windspeed
        "Windspeed_Media":
            tabla_windspeed[
                "Media_windspeed"
            ].to_numpy(),

        "Windspeed_P95":
            tabla_windspeed[
                "P95_windspeed"
            ].to_numpy(),

        "Windspeed_P99":
            tabla_windspeed[
                "P99_windspeed"
            ].to_numpy(),

        # Dirección
        "Winddir_media_circular_deg":
            tabla_winddir[
                "Direccion_media_circular_deg"
            ].to_numpy(),

        "Winddir_R":
            tabla_winddir[
                "R_interno_promedio"
            ].to_numpy(),

        "Winddir_S_SW_pct":
            tabla_winddir[
                "Sector_S_SW_pct"
            ].to_numpy()
    }
)


print(
    "\nTABLA FINAL DEL OBJETIVO 1:\n"
)


print(
    tabla_final
    .round(4)
    .to_string(
        index=False
    )
)


ARCHIVO_TABLA_FINAL = (
    CARPETA_SALIDA
    / "11_tabla_final_objetivo1.csv"
)


tabla_final.round(
    6
).to_csv(
    ARCHIVO_TABLA_FINAL,
    index=False
)


# ============================================================
# 10. ARCHIVOS GENERADOS
# ============================================================

print("\n" + "=" * 80)
print("9. ARCHIVOS GENERADOS")
print("=" * 80)


archivos_generados = [

    ARCHIVO_RESUMEN_HM0,

    ARCHIVO_RESUMEN_WINDSPEED,

    ARCHIVO_RESUMEN_WINDDIR,

    ARCHIVO_CAMBIOS,

    ARCHIVO_TABLA_FINAL,

    ARCHIVO_RESUMEN_TEXTO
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
# 11. FIN
# ============================================================

print("\n" + "=" * 80)
print("OBJETIVO 1 - RESUMEN FINAL COMPLETADO")
print("=" * 80)


print(
    "\nSe generaron:"
    "\n- tabla resumen de Hm0"
    "\n- tabla resumen de windspeed"
    "\n- tabla resumen de winddir"
    "\n- tabla de cambios entre escenarios"
    "\n- tabla compacta final"
    "\n- resumen narrativo automático"
)


print(
    "\nEstos archivos resumen los análisis realizados "
    "en los códigos 07, 08, 08b, 09 y 10."
)