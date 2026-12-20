import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# RUTAS
BASE = Path(__file__).resolve().parent.parent
CARPETA = BASE / "data" / "processed" / "som" / "17"

ARCHIVO_SERIE = CARPETA.parent / "14" / "14_serie_completa_access_historical.csv"
ARCHIVO_BMU = CARPETA.parent / "15" / "15_asignacion_BMU.csv"
ARCHIVO_PROTOTIPOS = CARPETA.parent / "16" / "16_prototipos_unidades_fisicas.csv"

print("\nRECONSTRUCCIÓN TEMPORAL DEL SOM")

# 1. CARGAR DATOS
serie = pd.read_csv(ARCHIVO_SERIE, parse_dates=["fecha"])
bmu = pd.read_csv(ARCHIVO_BMU, parse_dates=["fecha"])
prototipos = pd.read_csv(ARCHIVO_PROTOTIPOS)

print(f"\nSerie completa: {len(serie):,}")
print(f"Registros con BMU: {len(bmu):,}")

# 2. UNIR BMU CON SERIE ORIGINAL
serie_som = serie.merge(
    bmu[["fecha", "SOM_fila", "SOM_columna", "SOM_nodo"]],
    on="fecha",
    how="left"
)

# 3. AGREGAR CARACTERÍSTICAS DEL PROTOTIPO
columnas_prototipo = [
    "SOM_nodo",
    "Hm0 [m]",
    "Tm01 [s]",
    "MWD_grados",
    "windspeed",
    "winddir_grados"
]

proto = prototipos[columnas_prototipo].rename(columns={
    "Hm0 [m]": "SOM_Hm0",
    "Tm01 [s]": "SOM_Tm01",
    "MWD_grados": "SOM_MWD",
    "windspeed": "SOM_windspeed",
    "winddir_grados": "SOM_winddir"
})

serie_som = serie_som.merge(proto, on="SOM_nodo", how="left")
serie_som = serie_som.sort_values("fecha").reset_index(drop=True)

print("\nBMU faltantes:", serie_som["SOM_nodo"].isna().sum())

# 4. IDENTIFICAR PERIODOS CONTINUOS EN UN MISMO NODO
serie_util = serie_som.dropna(subset=["SOM_nodo"]).copy()
serie_util["SOM_nodo"] = serie_util["SOM_nodo"].astype(int)

cambio = (
    (serie_util["SOM_nodo"] != serie_util["SOM_nodo"].shift())
    | (serie_util["fecha"].diff() != pd.Timedelta(hours=3))
)

serie_util["periodo_id"] = cambio.cumsum()

periodos = (
    serie_util
    .groupby("periodo_id")
    .agg(
        inicio=("fecha", "min"),
        fin=("fecha", "max"),
        SOM_nodo=("SOM_nodo", "first"),
        N_registros=("fecha", "size"),
        Hm0_medio=("Hm0 [m]", "mean"),
        Hm0_max=("Hm0 [m]", "max"),
        windspeed_medio=("windspeed", "mean")
    )
    .reset_index(drop=True)
)

periodos["duracion_horas"] = periodos["N_registros"] * 3

# 5. AGREGAR PROTOTIPO A CADA PERIODO
periodos = periodos.merge(
    proto,
    on="SOM_nodo",
    how="left"
)

# 6. MOSTRAR PERIODOS MÁS LARGOS
print("\n10 PERIODOS MÁS LARGOS EN UN MISMO NODO")

top_largos = periodos.sort_values(
    "duracion_horas",
    ascending=False
).head(10)

print(top_largos[
    ["inicio", "fin", "SOM_nodo", "N_registros",
     "duracion_horas", "Hm0_medio", "Hm0_max"]
].to_string(index=False))

# 7. MOSTRAR PERIODOS ASOCIADOS A MAYOR Hm0 DEL PROTOTIPO
print("\n10 PERIODOS CON MAYOR Hm0 DEL PROTOTIPO")

top_hm0 = periodos.sort_values(
    ["SOM_Hm0", "duracion_horas"],
    ascending=[False, False]
).head(10)

print(top_hm0[
    ["inicio", "fin", "SOM_nodo",
     "duracion_horas", "SOM_Hm0",
     "Hm0_medio", "Hm0_max"]
].to_string(index=False))

# 8. FRECUENCIA ANUAL DE CADA NODO
serie_util["Ano"] = serie_util["fecha"].dt.year

frecuencia_anual = (
    serie_util
    .groupby(["Ano", "SOM_nodo"])
    .size()
    .reset_index(name="N_registros")
)

totales = (
    frecuencia_anual
    .groupby("Ano")["N_registros"]
    .transform("sum")
)

frecuencia_anual["Porcentaje"] = (
    frecuencia_anual["N_registros"] / totales * 100
)

# 9. GRÁFICO TEMPORAL DE Hm0
plt.figure(figsize=(14, 6))
plt.plot(
    serie_som["fecha"],
    serie_som["Hm0 [m]"],
    linewidth=0.4,
    label="Hm0 observado"
)

plt.plot(
    serie_som["fecha"],
    serie_som["SOM_Hm0"],
    linewidth=0.4,
    alpha=0.7,
    label="Hm0 prototipo SOM"
)

plt.xlabel("Fecha")
plt.ylabel("Hm0 [m]")
plt.title("Reconstrucción temporal mediante SOM - Access1.0 Historical")
plt.legend()
plt.tight_layout()

plt.savefig(
    CARPETA / "17_reconstruccion_temporal_Hm0.png",
    dpi=300
)

plt.close()

# 10. GUARDAR RESULTADOS
serie_som.to_csv(
    CARPETA / "17_serie_temporal_SOM.csv",
    index=False,
    encoding="utf-8-sig"
)

periodos.to_csv(
    CARPETA / "17_periodos_continuos_SOM.csv",
    index=False,
    encoding="utf-8-sig"
)

frecuencia_anual.to_csv(
    CARPETA / "17_frecuencia_anual_nodos.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nARCHIVOS GENERADOS:")
print(CARPETA / "17_serie_temporal_SOM.csv")
print(CARPETA / "17_periodos_continuos_SOM.csv")
print(CARPETA / "17_frecuencia_anual_nodos.csv")
print(CARPETA / "17_reconstruccion_temporal_Hm0.png")
print("\nCÓDIGO 17 FINALIZADO")