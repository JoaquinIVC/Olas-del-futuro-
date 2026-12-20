import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
ARCHIVO = BASE / "data" / "processed" / "database oleaje viento valparaiso.csv"
CARPETA = BASE / "data" / "processed" / "som" / "30"

PESOS = CARPETA.parent / "29" / "29_pesos_SOM_10x10.npy"
PARAMETROS = CARPETA.parent / "28" / "28_parametros_preprocesamiento.csv"
COMPONENTES = CARPETA.parent / "28" / "28_componentes_PCA.npy"
MEDIA_PCA = CARPETA.parent / "28" / "28_media_PCA.npy"

FILAS = 10
COLUMNAS = 10
BATCH = 5000

VARIABLES_FISICAS = [
    "Hm0 [m]", "Tpeak [s]", "PWD [ N]", "MWD [ N]",
    "Tz [s]", "Tm10 [s]", "Tm01 [s]", "windspeed", "winddir"
]

VARIABLES_MATEMATICAS = [
    "Hm0 [m]", "Tpeak [s]", "Tz [s]", "Tm10 [s]",
    "Tm01 [s]", "windspeed",
    "PWD_sin", "PWD_cos", "MWD_sin", "MWD_cos",
    "winddir_sin", "winddir_cos"
]

print("\nRESULTADOS SOM 10x10")

# 1. CARGAR BASE
df = pd.read_csv(ARCHIVO, parse_dates=["fecha"])
df["usable_SOM"] = ~df[VARIABLES_FISICAS].isna().any(axis=1)
datos = df[df["usable_SOM"]].copy().reset_index(drop=True)

print(f"\nRegistros base: {len(df):,}")
print(f"Registros utilizables: {len(datos):,}")
print(f"Registros excluidos: {(~df['usable_SOM']).sum():,}")

# 2. CONSTRUIR MATRIZ MATEMÁTICA
pwd = np.deg2rad(datos["PWD [ N]"].to_numpy())
mwd = np.deg2rad(datos["MWD [ N]"].to_numpy())
wind = np.deg2rad(datos["winddir"].to_numpy())

X = np.column_stack([
    datos["Hm0 [m]"],
    datos["Tpeak [s]"],
    datos["Tz [s]"],
    datos["Tm10 [s]"],
    datos["Tm01 [s]"],
    datos["windspeed"],
    np.sin(pwd), np.cos(pwd),
    np.sin(mwd), np.cos(mwd),
    np.sin(wind), np.cos(wind)
]).astype(np.float64)

# 3. MISMO PREPROCESAMIENTO DEL SOM
parametros = pd.read_csv(PARAMETROS).set_index("variable")

media = parametros.loc[VARIABLES_MATEMATICAS, "media"].to_numpy()
desviacion = parametros.loc[VARIABLES_MATEMATICAS, "desviacion"].to_numpy()
factores = parametros.loc[VARIABLES_MATEMATICAS, "factor_peso"].to_numpy()

X_std = (X - media) / desviacion
X_pond = X_std * factores

componentes = np.load(COMPONENTES)
media_pca = np.load(MEDIA_PCA)

X_pca = (X_pond - media_pca) @ componentes.T

print(f"Matriz PCA: {X_pca.shape[0]:,} x {X_pca.shape[1]}")

# 4. CARGAR SOM
pesos = np.load(PESOS)
pesos_planos = pesos.reshape(FILAS * COLUMNAS, X_pca.shape[1])

print("Forma pesos SOM:", pesos.shape)

# 5. ASIGNAR BMU EN BLOQUES
bmus = np.empty(len(X_pca), dtype=np.int32)

for inicio in range(0, len(X_pca), BATCH):
    fin = min(inicio + BATCH, len(X_pca))
    xb = X_pca[inicio:fin]

    dist2 = (
        np.sum(xb**2, axis=1, keepdims=True)
        + np.sum(pesos_planos**2, axis=1)[None, :]
        - 2 * xb @ pesos_planos.T
    )

    bmus[inicio:fin] = np.argmin(dist2, axis=1)

datos["SOM_nodo"] = bmus + 1
datos["SOM_fila"] = bmus // COLUMNAS
datos["SOM_columna"] = bmus % COLUMNAS

print("\nBMU asignados:", len(datos))

# 6. RECONSTRUIR PROTOTIPOS FÍSICOS
prototipos_pond = pesos_planos @ componentes + media_pca
prototipos_std = prototipos_pond / factores
prototipos_original = prototipos_std * desviacion + media

proto = pd.DataFrame(
    prototipos_original,
    columns=VARIABLES_MATEMATICAS
)

proto.insert(0, "SOM_nodo", np.arange(1, FILAS * COLUMNAS + 1))
proto.insert(0, "SOM_columna", np.tile(np.arange(COLUMNAS), FILAS))
proto.insert(0, "SOM_fila", np.repeat(np.arange(FILAS), COLUMNAS))

def direccion(seno, coseno):
    return np.degrees(np.arctan2(seno, coseno)) % 360

proto["PWD_grados"] = direccion(proto["PWD_sin"], proto["PWD_cos"])
proto["MWD_grados"] = direccion(proto["MWD_sin"], proto["MWD_cos"])
proto["winddir_grados"] = direccion(
    proto["winddir_sin"],
    proto["winddir_cos"]
)

prototipos = proto[[
    "SOM_fila", "SOM_columna", "SOM_nodo",
    "Hm0 [m]", "Tpeak [s]", "Tz [s]",
    "Tm10 [s]", "Tm01 [s]",
    "PWD_grados", "MWD_grados",
    "windspeed", "winddir_grados"
]].copy()

# 7. FRECUENCIA GLOBAL POR ESCENARIO
frecuencia = (
    datos.groupby(["escenario", "SOM_nodo"])
    .size()
    .reset_index(name="N_registros")
)

frecuencia["Porcentaje"] = (
    frecuencia["N_registros"]
    / frecuencia.groupby("escenario")["N_registros"].transform("sum")
    * 100
)

tabla = frecuencia.pivot(
    index="SOM_nodo",
    columns="escenario",
    values="Porcentaje"
).fillna(0)

tabla["Delta_Mid_vs_Historical"] = (
    tabla["Mid RCP8.5"] - tabla["Historical"]
)

tabla["Delta_End_vs_Historical"] = (
    tabla["End RCP8.5"] - tabla["Historical"]
)

cambios = tabla.reset_index().merge(
    prototipos,
    on="SOM_nodo",
    how="left"
)

# 8. FRECUENCIA POR MODELO Y ESCENARIO
frecuencia_modelo = (
    datos.groupby(["modelo", "escenario", "SOM_nodo"])
    .size()
    .reset_index(name="N_registros")
)

frecuencia_modelo["Porcentaje"] = (
    frecuencia_modelo["N_registros"]
    / frecuencia_modelo.groupby(
        ["modelo", "escenario"]
    )["N_registros"].transform("sum")
    * 100
)

# 9. CAMBIO POR MODELO
resultados_modelo = []

for modelo in datos["modelo"].unique():

    sub = frecuencia_modelo[
        frecuencia_modelo["modelo"] == modelo
    ]

    t = sub.pivot(
        index="SOM_nodo",
        columns="escenario",
        values="Porcentaje"
    ).fillna(0)

    t["Delta_Mid_vs_Historical"] = (
        t["Mid RCP8.5"] - t["Historical"]
    )

    t["Delta_End_vs_Historical"] = (
        t["End RCP8.5"] - t["Historical"]
    )

    t = t.reset_index()
    t.insert(0, "modelo", modelo)

    resultados_modelo.append(t)

cambios_modelo = pd.concat(
    resultados_modelo,
    ignore_index=True
)

# 10. OCUPACIÓN GLOBAL
ocupacion = (
    datos.groupby("SOM_nodo")
    .size()
    .reindex(range(1, 101), fill_value=0)
    .reset_index(name="N_registros")
)

ocupacion["Porcentaje"] = (
    ocupacion["N_registros"] / len(datos) * 100
)

# 11. MOSTRAR CAMBIOS PRINCIPALES
print("\n5 MAYORES AUMENTOS - END VS HISTORICAL")

print(
    cambios.sort_values(
        "Delta_End_vs_Historical",
        ascending=False
    )[[
        "SOM_nodo",
        "Hm0 [m]",
        "Tm01 [s]",
        "windspeed",
        "Delta_End_vs_Historical"
    ]].head(5).to_string(index=False)
)

print("\n5 MAYORES DISMINUCIONES - END VS HISTORICAL")

print(
    cambios.sort_values(
        "Delta_End_vs_Historical"
    )[[
        "SOM_nodo",
        "Hm0 [m]",
        "Tm01 [s]",
        "windspeed",
        "Delta_End_vs_Historical"
    ]].head(5).to_string(index=False)
)

# 12. FUNCIÓN MAPA
def mapa(variable, titulo, archivo, simetrico=False):

    matriz = (
        cambios
        .pivot(
            index="SOM_fila",
            columns="SOM_columna",
            values=variable
        )
        .sort_index()
        .sort_index(axis=1)
        .to_numpy()
    )

    plt.figure(figsize=(9, 8))

    if simetrico:
        limite = np.nanmax(np.abs(matriz))
        imagen = plt.imshow(
            matriz,
            vmin=-limite,
            vmax=limite
        )
    else:
        imagen = plt.imshow(matriz)

    plt.colorbar(imagen)

    for i in range(FILAS):
        for j in range(COLUMNAS):
            if simetrico:
                texto = f"{matriz[i,j]:+.2f}"
            else:
                texto = f"{matriz[i,j]:.2f}"

            plt.text(
                j, i, texto,
                ha="center",
                va="center",
                fontsize=7
            )

    plt.xlabel("Columna SOM")
    plt.ylabel("Fila SOM")
    plt.title(titulo)
    plt.tight_layout()
    plt.savefig(CARPETA / archivo, dpi=300)
    plt.close()

# 13. MAPAS FÍSICOS
mapa(
    "Hm0 [m]",
    "SOM 10x10 - Hm0",
    "30_mapa_Hm0.png"
)

mapa(
    "Tm01 [s]",
    "SOM 10x10 - Tm01",
    "30_mapa_Tm01.png"
)

mapa(
    "windspeed",
    "SOM 10x10 - Windspeed",
    "30_mapa_windspeed.png"
)

# 14. MAPAS DE CAMBIO
mapa(
    "Delta_Mid_vs_Historical",
    "Cambio de frecuencia - Mid vs Historical",
    "30_delta_Mid_vs_Historical.png",
    True
)

mapa(
    "Delta_End_vs_Historical",
    "Cambio de frecuencia - End vs Historical",
    "30_delta_End_vs_Historical.png",
    True
)

# 15. GUARDAR
prototipos.to_csv(
    CARPETA / "30_prototipos_SOM.csv",
    index=False,
    encoding="utf-8-sig"
)

datos[[
    "fecha", "modelo", "escenario",
    *VARIABLES_FISICAS,
    "SOM_fila", "SOM_columna", "SOM_nodo"
]].to_csv(
    CARPETA / "30_asignacion_SOM.csv",
    index=False,
    encoding="utf-8-sig"
)

frecuencia.to_csv(
    CARPETA / "30_frecuencia_escenarios.csv",
    index=False,
    encoding="utf-8-sig"
)

cambios.to_csv(
    CARPETA / "30_cambios_escenarios.csv",
    index=False,
    encoding="utf-8-sig"
)

frecuencia_modelo.to_csv(
    CARPETA / "30_frecuencia_modelo_escenario.csv",
    index=False,
    encoding="utf-8-sig"
)

cambios_modelo.to_csv(
    CARPETA / "30_cambios_por_modelo.csv",
    index=False,
    encoding="utf-8-sig"
)

ocupacion.to_csv(
    CARPETA / "30_ocupacion_SOM.csv",
    index=False,
    encoding="utf-8-sig"
)

# 16. RESUMEN
with open(
    CARPETA / "30_resumen_resultados.txt",
    "w",
    encoding="utf-8"
) as archivo:

    archivo.write("RESULTADOS SOM 10x10\n\n")
    archivo.write(f"Registros utilizados: {len(datos)}\n")
    archivo.write("Variables físicas originales: 9\n")
    archivo.write("Componentes PCA: 8\n")
    archivo.write("Varianza retenida PCA: 96.40%\n")
    archivo.write("Malla: 10x10\n")
    archivo.write("Nodos: 100\n")
    archivo.write(
        f"Nodos ocupados: "
        f"{(ocupacion['N_registros'] > 0).sum()}\n"
    )

    archivo.write(
        "\n5 MAYORES AUMENTOS END VS HISTORICAL\n\n"
    )

    archivo.write(
        cambios.sort_values(
            "Delta_End_vs_Historical",
            ascending=False
        ).head(5).to_string(index=False)
    )

    archivo.write(
        "\n\n5 MAYORES DISMINUCIONES END VS HISTORICAL\n\n"
    )

    archivo.write(
        cambios.sort_values(
            "Delta_End_vs_Historical"
        ).head(5).to_string(index=False)
    )

print("\nARCHIVOS GENERADOS:")
print(CARPETA / "30_prototipos_SOM.csv")
print(CARPETA / "30_asignacion_SOM.csv")
print(CARPETA / "30_frecuencia_escenarios.csv")
print(CARPETA / "30_cambios_escenarios.csv")
print(CARPETA / "30_cambios_por_modelo.csv")
print(CARPETA / "30_resumen_resultados.txt")
print("\nCÓDIGO 30 FINALIZADO")