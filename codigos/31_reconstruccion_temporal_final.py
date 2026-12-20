import pandas as pd
import numpy as np
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
CARPETA = BASE / "data" / "processed" / "som" / "31"

ARCHIVO = CARPETA.parent / "30" / "30_asignacion_SOM_definitivo.csv"
PROTOTIPOS = CARPETA.parent / "30" / "30_prototipos_SOM_definitivo.csv"

N_NODOS = 100
PASO_HORAS = 3

print("\nRECONSTRUCCIÓN TEMPORAL FINAL DEL SOM")

# 1. CARGAR DATOS
datos = pd.read_csv(
    ARCHIVO,
    parse_dates=["fecha"]
)

prototipos = pd.read_csv(
    PROTOTIPOS
)

datos = datos.sort_values(
    ["modelo", "escenario", "fecha"]
).reset_index(drop=True)

datos["Ano"] = datos["fecha"].dt.year

print(f"\nRegistros: {len(datos):,}")
print(f"Modelos: {datos['modelo'].nunique()}")
print(f"Escenarios: {datos['escenario'].nunique()}")
print(f"Nodos SOM: {datos['SOM_nodo'].nunique()}")

# 2. DIFERENCIA TEMPORAL DENTRO DE CADA MODELO/ESCENARIO
grupo = datos.groupby(
    ["modelo", "escenario"],
    sort=False
)

datos["delta_horas"] = (
    grupo["fecha"]
    .diff()
    .dt.total_seconds()
    / 3600
)

datos["nodo_anterior"] = (
    grupo["SOM_nodo"]
    .shift()
)

# 3. IDENTIFICAR INICIO DE UN NUEVO PERÍODO
datos["nuevo_periodo"] = (
    datos["nodo_anterior"].isna()
    | (datos["SOM_nodo"] != datos["nodo_anterior"])
    | (
        datos["delta_horas"].notna()
        & (datos["delta_horas"] != PASO_HORAS)
    )
)

datos["periodo_id"] = (
    datos.groupby(
        ["modelo", "escenario"]
    )["nuevo_periodo"]
    .cumsum()
    .astype(int)
)

# 4. CONTAR SALTOS TEMPORALES
saltos = datos[
    datos["delta_horas"].notna()
    & (datos["delta_horas"] != PASO_HORAS)
]

print(
    f"\nSaltos temporales distintos de "
    f"{PASO_HORAS} h: {len(saltos)}"
)

# 5. CONSTRUIR PERÍODOS CONTINUOS
periodos = (
    datos.groupby(
        [
            "modelo",
            "escenario",
            "periodo_id",
            "SOM_nodo"
        ],
        as_index=False
    )
    .agg(
        inicio=("fecha", "min"),
        fin=("fecha", "max"),
        N_registros=("fecha", "size"),
        Hm0_medio=("Hm0 [m]", "mean"),
        Hm0_max=("Hm0 [m]", "max"),
        Tpeak_medio=("Tpeak [s]", "mean"),
        Tm01_medio=("Tm01 [s]", "mean"),
        windspeed_medio=("windspeed", "mean"),
        windspeed_max=("windspeed", "max")
    )
)

# Horas representadas por los registros
periodos["horas_representadas"] = (
    periodos["N_registros"]
    * PASO_HORAS
)

# Diferencia estricta entre primera y última fecha
periodos["duracion_intervalo_h"] = (
    (
        periodos["fin"]
        - periodos["inicio"]
    )
    .dt.total_seconds()
    / 3600
)

# 6. AGREGAR CARACTERÍSTICAS DEL PROTOTIPO
proto = prototipos.rename(
    columns={
        "Hm0 [m]": "PROTO_Hm0",
        "Tpeak [s]": "PROTO_Tpeak",
        "Tz [s]": "PROTO_Tz",
        "Tm10 [s]": "PROTO_Tm10",
        "Tm01 [s]": "PROTO_Tm01",
        "PWD_grados": "PROTO_PWD",
        "MWD_grados": "PROTO_MWD",
        "windspeed": "PROTO_windspeed",
        "winddir_grados": "PROTO_winddir"
    }
)

columnas_proto = [
    "SOM_nodo",
    "PROTO_Hm0",
    "PROTO_Tpeak",
    "PROTO_Tz",
    "PROTO_Tm10",
    "PROTO_Tm01",
    "PROTO_PWD",
    "PROTO_MWD",
    "PROTO_windspeed",
    "PROTO_winddir"
]

periodos = periodos.merge(
    proto[columnas_proto],
    on="SOM_nodo",
    how="left"
)

print(f"Períodos continuos detectados: {len(periodos):,}")

# 7. PERSISTENCIA POR MODELO, ESCENARIO Y NODO
persistencia = (
    periodos.groupby(
        ["modelo", "escenario", "SOM_nodo"],
        as_index=False
    )
    .agg(
        N_periodos=("periodo_id", "size"),
        registros_total=("N_registros", "sum"),
        persistencia_media_h=(
            "horas_representadas",
            "mean"
        ),
        persistencia_mediana_h=(
            "horas_representadas",
            "median"
        ),
        persistencia_max_h=(
            "horas_representadas",
            "max"
        ),
        Hm0_medio_periodos=(
            "Hm0_medio",
            "mean"
        ),
        Hm0_max_absoluto=(
            "Hm0_max",
            "max"
        )
    )
)

# P90 de persistencia
p90 = (
    periodos.groupby(
        ["modelo", "escenario", "SOM_nodo"]
    )["horas_representadas"]
    .quantile(0.90)
    .reset_index(
        name="persistencia_P90_h"
    )
)

persistencia = persistencia.merge(
    p90,
    on=["modelo", "escenario", "SOM_nodo"],
    how="left"
)

# 8. FRECUENCIA ANUAL POR NODO
conteo_anual = (
    datos.groupby(
        ["modelo", "escenario", "Ano", "SOM_nodo"]
    )
    .size()
    .reset_index(
        name="N_registros"
    )
)

grupos_anuales = (
    datos[
        ["modelo", "escenario", "Ano"]
    ]
    .drop_duplicates()
    .copy()
)

nodos = pd.DataFrame({
    "SOM_nodo": range(1, N_NODOS + 1)
})

grupos_anuales["_key"] = 1
nodos["_key"] = 1

frecuencia_anual = (
    grupos_anuales
    .merge(
        nodos,
        on="_key"
    )
    .drop(columns="_key")
    .merge(
        conteo_anual,
        on=[
            "modelo",
            "escenario",
            "Ano",
            "SOM_nodo"
        ],
        how="left"
    )
)

frecuencia_anual["N_registros"] = (
    frecuencia_anual["N_registros"]
    .fillna(0)
    .astype(int)
)

totales_anuales = (
    datos.groupby(
        ["modelo", "escenario", "Ano"]
    )
    .size()
    .reset_index(
        name="N_total"
    )
)

frecuencia_anual = frecuencia_anual.merge(
    totales_anuales,
    on=["modelo", "escenario", "Ano"],
    how="left"
)

frecuencia_anual["Porcentaje"] = (
    frecuencia_anual["N_registros"]
    / frecuencia_anual["N_total"]
    * 100
)

# 9. FRECUENCIA TOTAL POR MODELO Y ESCENARIO
frecuencia_modelo = (
    datos.groupby(
        ["modelo", "escenario", "SOM_nodo"]
    )
    .size()
    .reset_index(
        name="N_registros"
    )
)

combinaciones = (
    datos[
        ["modelo", "escenario"]
    ]
    .drop_duplicates()
    .copy()
)

combinaciones["_key"] = 1

nodos2 = pd.DataFrame({
    "SOM_nodo": range(1, N_NODOS + 1),
    "_key": 1
})

frecuencia_modelo_completa = (
    combinaciones
    .merge(
        nodos2,
        on="_key"
    )
    .drop(columns="_key")
    .merge(
        frecuencia_modelo,
        on=[
            "modelo",
            "escenario",
            "SOM_nodo"
        ],
        how="left"
    )
)

frecuencia_modelo_completa[
    "N_registros"
] = (
    frecuencia_modelo_completa[
        "N_registros"
    ]
    .fillna(0)
    .astype(int)
)

totales = (
    datos.groupby(
        ["modelo", "escenario"]
    )
    .size()
    .reset_index(
        name="N_total"
    )
)

frecuencia_modelo_completa = (
    frecuencia_modelo_completa
    .merge(
        totales,
        on=["modelo", "escenario"],
        how="left"
    )
)

frecuencia_modelo_completa[
    "Porcentaje"
] = (
    frecuencia_modelo_completa[
        "N_registros"
    ]
    / frecuencia_modelo_completa[
        "N_total"
    ]
    * 100
)

# 10. PROMEDIO ENTRE LOS 5 MODELOS
frecuencia_ensamble = (
    frecuencia_modelo_completa
    .groupby(
        ["escenario", "SOM_nodo"],
        as_index=False
    )
    .agg(
        Frecuencia_media_pct=(
            "Porcentaje",
            "mean"
        ),
        Frecuencia_std_pct=(
            "Porcentaje",
            "std"
        ),
        Frecuencia_min_pct=(
            "Porcentaje",
            "min"
        ),
        Frecuencia_max_pct=(
            "Porcentaje",
            "max"
        )
    )
)

# 11. CAMBIO DE FRECUENCIA DEL ENSAMBLE
tabla_cambio = frecuencia_ensamble.pivot(
    index="SOM_nodo",
    columns="escenario",
    values="Frecuencia_media_pct"
)

cambio_ensamble = tabla_cambio.reset_index()

cambio_ensamble[
    "Delta_Mid_vs_Historical"
] = (
    cambio_ensamble["Mid RCP8.5"]
    - cambio_ensamble["Historical"]
)

cambio_ensamble[
    "Delta_End_vs_Historical"
] = (
    cambio_ensamble["End RCP8.5"]
    - cambio_ensamble["Historical"]
)

# 12. RESUMEN DE PERSISTENCIA POR ESCENARIO
persistencia_escenario = (
    periodos.groupby(
        "escenario",
        as_index=False
    )
    .agg(
        N_periodos=("periodo_id", "size"),
        persistencia_media_h=(
            "horas_representadas",
            "mean"
        ),
        persistencia_mediana_h=(
            "horas_representadas",
            "median"
        ),
        persistencia_max_h=(
            "horas_representadas",
            "max"
        )
    )
)

# 13. MOSTRAR PERÍODOS MÁS LARGOS
print("\n10 PERÍODOS MÁS LARGOS")

top_periodos = periodos.sort_values(
    "horas_representadas",
    ascending=False
).head(10)

print(
    top_periodos[
        [
            "modelo",
            "escenario",
            "inicio",
            "fin",
            "SOM_nodo",
            "N_registros",
            "horas_representadas",
            "Hm0_medio",
            "Hm0_max",
            "windspeed_medio"
        ]
    ].to_string(index=False)
)

print("\nPERSISTENCIA GENERAL POR ESCENARIO")

print(
    persistencia_escenario.to_string(
        index=False,
        formatters={
            "persistencia_media_h": "{:.2f}".format,
            "persistencia_mediana_h": "{:.2f}".format,
            "persistencia_max_h": "{:.2f}".format
        }
    )
)

# 14. MAYORES CAMBIOS DEL ENSAMBLE
print("\n5 MAYORES AUMENTOS END VS HISTORICAL")

print(
    cambio_ensamble.sort_values(
        "Delta_End_vs_Historical",
        ascending=False
    ).head(5).to_string(index=False)
)

print("\n5 MAYORES DISMINUCIONES END VS HISTORICAL")

print(
    cambio_ensamble.sort_values(
        "Delta_End_vs_Historical"
    ).head(5).to_string(index=False)
)

# 15. GUARDAR RESULTADOS
periodos.to_csv(
    CARPETA / "31_periodos_continuos_SOM.csv",
    index=False,
    encoding="utf-8-sig"
)

persistencia.to_csv(
    CARPETA / "31_persistencia_modelo_nodo.csv",
    index=False,
    encoding="utf-8-sig"
)

frecuencia_anual.to_csv(
    CARPETA / "31_frecuencia_anual_nodos.csv",
    index=False,
    encoding="utf-8-sig"
)

frecuencia_modelo_completa.to_csv(
    CARPETA / "31_frecuencia_modelo_escenario.csv",
    index=False,
    encoding="utf-8-sig"
)

frecuencia_ensamble.to_csv(
    CARPETA / "31_frecuencia_ensamble.csv",
    index=False,
    encoding="utf-8-sig"
)

cambio_ensamble.to_csv(
    CARPETA / "31_cambio_frecuencia_ensamble.csv",
    index=False,
    encoding="utf-8-sig"
)

persistencia_escenario.to_csv(
    CARPETA / "31_persistencia_escenario.csv",
    index=False,
    encoding="utf-8-sig"
)

# 16. RESUMEN
with open(
    CARPETA / "31_resumen_temporal_final.txt",
    "w",
    encoding="utf-8"
) as archivo:

    archivo.write(
        "RECONSTRUCCIÓN TEMPORAL FINAL DEL SOM\n\n"
    )

    archivo.write(
        f"Registros analizados: {len(datos)}\n"
    )

    archivo.write(
        f"Modelos: {datos['modelo'].nunique()}\n"
    )

    archivo.write(
        f"Escenarios: {datos['escenario'].nunique()}\n"
    )

    archivo.write(
        f"Nodos SOM: {datos['SOM_nodo'].nunique()}\n"
    )

    archivo.write(
        f"Períodos continuos: {len(periodos)}\n"
    )

    archivo.write(
        f"Saltos temporales != {PASO_HORAS} h: "
        f"{len(saltos)}\n"
    )

    archivo.write(
        "\nPERSISTENCIA POR ESCENARIO\n\n"
    )

    archivo.write(
        persistencia_escenario.to_string(
            index=False
        )
    )

    archivo.write(
        "\n\n10 PERÍODOS MÁS LARGOS\n\n"
    )

    archivo.write(
        top_periodos[
            [
                "modelo",
                "escenario",
                "inicio",
                "fin",
                "SOM_nodo",
                "N_registros",
                "horas_representadas",
                "Hm0_medio",
                "Hm0_max",
                "windspeed_medio"
            ]
        ].to_string(index=False)
    )

    archivo.write(
        "\n\n5 MAYORES AUMENTOS END VS HISTORICAL\n\n"
    )

    archivo.write(
        cambio_ensamble.sort_values(
            "Delta_End_vs_Historical",
            ascending=False
        ).head(5).to_string(index=False)
    )

    archivo.write(
        "\n\n5 MAYORES DISMINUCIONES END VS HISTORICAL\n\n"
    )

    archivo.write(
        cambio_ensamble.sort_values(
            "Delta_End_vs_Historical"
        ).head(5).to_string(index=False)
    )

print("\nARCHIVOS GENERADOS:")
print(CARPETA / "31_periodos_continuos_SOM.csv")
print(CARPETA / "31_persistencia_modelo_nodo.csv")
print(CARPETA / "31_frecuencia_anual_nodos.csv")
print(CARPETA / "31_frecuencia_ensamble.csv")
print(CARPETA / "31_cambio_frecuencia_ensamble.csv")
print(CARPETA / "31_persistencia_escenario.csv")
print(CARPETA / "31_resumen_temporal_final.txt")

print("\nCÓDIGO 31 FINALIZADO")