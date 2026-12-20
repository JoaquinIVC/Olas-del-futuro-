import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from sklearn.preprocessing import StandardScaler

# RUTAS
BASE = Path(__file__).resolve().parent.parent
CARPETA_SOM = BASE / "data" / "processed" / "som" / "16"
ARCHIVO_DATOS_FISICOS = CARPETA_SOM.parent / "14" / "14_datos_fisicos_SOM.csv"
ARCHIVO_MATRIZ = CARPETA_SOM.parent / "14" / "14_matriz_estandarizada_SOM.csv"
ARCHIVO_PESOS = CARPETA_SOM.parent / "15" / "15_pesos_SOM_7x7.npy"
ARCHIVO_OCUPACION = CARPETA_SOM.parent / "15" / "15_ocupacion_nodos.csv"

# CONFIGURACIÓN
FILAS_SOM = 7
COLUMNAS_SOM = 7
VARIABLES_SOM = [
    "Hm0 [m]",
    "Tm01 [s]",
    "windspeed",
    "MWD_sin",
    "MWD_cos",
    "winddir_sin",
    "winddir_cos"
]

# 1. CARGAR RESULTADOS
print("\nDIAGNÓSTICO SOM 7x7")

datos_fisicos = pd.read_csv(ARCHIVO_DATOS_FISICOS, parse_dates=["fecha"])
matriz_som = pd.read_csv(ARCHIVO_MATRIZ, parse_dates=["fecha"])
ocupacion = pd.read_csv(ARCHIVO_OCUPACION)
pesos = np.load(ARCHIVO_PESOS)

print(f"\nDatos físicos: {len(datos_fisicos):,}")
print(f"Matriz SOM: {len(matriz_som):,}")
print("Forma de pesos:", pesos.shape)

# 2. RECONSTRUIR STANDARD SCALER
scaler = StandardScaler()
scaler.fit(datos_fisicos[VARIABLES_SOM])

print("\nParámetros de estandarización recuperados.")
print("\nMedias:")

for variable, media in zip(VARIABLES_SOM, scaler.mean_):
    print(f"{variable}: {media:.6f}")

# 3. PASAR PROTOTIPOS A UNIDADES ORIGINALES
pesos_planos = pesos.reshape(
    FILAS_SOM * COLUMNAS_SOM,
    len(VARIABLES_SOM)
)

pesos_fisicos = scaler.inverse_transform(pesos_planos)

prototipos = pd.DataFrame(
    pesos_fisicos,
    columns=VARIABLES_SOM
)

# 4. AGREGAR FILA, COLUMNA Y NODO
filas = []
columnas = []
nodos = []

for fila in range(FILAS_SOM):
    for columna in range(COLUMNAS_SOM):
        nodo = fila * COLUMNAS_SOM + columna + 1
        filas.append(fila)
        columnas.append(columna)
        nodos.append(nodo)

prototipos.insert(0, "SOM_fila", filas)
prototipos.insert(1, "SOM_columna", columnas)
prototipos.insert(2, "SOM_nodo", nodos)

# 5. RECONSTRUIR DIRECCIONES
mwd_grados = np.degrees(
    np.arctan2(
        prototipos["MWD_sin"],
        prototipos["MWD_cos"]
    )
)

wind_grados = np.degrees(
    np.arctan2(
        prototipos["winddir_sin"],
        prototipos["winddir_cos"]
    )
)

prototipos["MWD_grados"] = mwd_grados % 360
prototipos["winddir_grados"] = wind_grados % 360

# 6. AGREGAR FRECUENCIA DE OCURRENCIA
prototipos = prototipos.merge(
    ocupacion[
        ["SOM_nodo", "N_registros", "Porcentaje"]
    ],
    on="SOM_nodo",
    how="left"
)

# 7. TABLA RESUMIDA
COLUMNAS_RESUMEN = [
    "SOM_fila",
    "SOM_columna",
    "SOM_nodo",
    "Hm0 [m]",
    "Tm01 [s]",
    "MWD_grados",
    "windspeed",
    "winddir_grados",
    "N_registros",
    "Porcentaje"
]

resumen = prototipos[COLUMNAS_RESUMEN].copy()

print("\nPRIMEROS 10 PROTOTIPOS")
print(resumen.head(10).to_string(index=False))

# 8. IDENTIFICAR PROTOTIPOS EXTREMOS
nodo_hm0_max = resumen.loc[resumen["Hm0 [m]"].idxmax()]
nodo_hm0_min = resumen.loc[resumen["Hm0 [m]"].idxmin()]
nodo_viento_max = resumen.loc[resumen["windspeed"].idxmax()]
nodo_periodo_max = resumen.loc[resumen["Tm01 [s]"].idxmax()]

print("\nNODO CON MAYOR Hm0")
print(nodo_hm0_max.to_string())

print("\nNODO CON MENOR Hm0")
print(nodo_hm0_min.to_string())

print("\nNODO CON MAYOR WINDSPEED")
print(nodo_viento_max.to_string())

print("\nNODO CON MAYOR Tm01")
print(nodo_periodo_max.to_string())

# 9. MAPA DE OCUPACIÓN
matriz_ocupacion = np.zeros((FILAS_SOM, COLUMNAS_SOM))

for _, fila in ocupacion.iterrows():
    matriz_ocupacion[
        int(fila["SOM_fila"]),
        int(fila["SOM_columna"])
    ] = fila["Porcentaje"]

plt.figure(figsize=(8, 7))
imagen = plt.imshow(matriz_ocupacion)
plt.colorbar(imagen, label="Frecuencia (%)")
plt.title("Frecuencia de ocupación de los nodos SOM")
plt.xlabel("Columna SOM")
plt.ylabel("Fila SOM")

for i in range(FILAS_SOM):
    for j in range(COLUMNAS_SOM):
        plt.text(
            j,
            i,
            f"{matriz_ocupacion[i, j]:.1f}",
            ha="center",
            va="center"
        )

plt.tight_layout()
plt.savefig(
    CARPETA_SOM / "16_mapa_ocupacion_SOM.png",
    dpi=300
)
plt.close()

# 10. U-MATRIX
u_matrix = np.zeros((FILAS_SOM, COLUMNAS_SOM))

for fila in range(FILAS_SOM):
    for columna in range(COLUMNAS_SOM):
        distancias = []
        prototipo_actual = pesos[fila, columna]

        for dfila in [-1, 0, 1]:
            for dcolumna in [-1, 0, 1]:
                if dfila == 0 and dcolumna == 0:
                    continue

                vecino_fila = fila + dfila
                vecino_columna = columna + dcolumna

                if (
                    0 <= vecino_fila < FILAS_SOM
                    and 0 <= vecino_columna < COLUMNAS_SOM
                ):
                    prototipo_vecino = pesos[
                        vecino_fila,
                        vecino_columna
                    ]

                    distancia = np.linalg.norm(
                        prototipo_actual - prototipo_vecino
                    )

                    distancias.append(distancia)

        u_matrix[fila, columna] = np.mean(distancias)

plt.figure(figsize=(8, 7))
imagen = plt.imshow(u_matrix)
plt.colorbar(
    imagen,
    label="Distancia media entre prototipos vecinos"
)
plt.title("U-Matrix del SOM 7x7")
plt.xlabel("Columna SOM")
plt.ylabel("Fila SOM")
plt.tight_layout()
plt.savefig(
    CARPETA_SOM / "16_U_matrix_SOM.png",
    dpi=300
)
plt.close()

# 11. FUNCIÓN PARA MAPAS DE COMPONENTES
def mapa_componente(variable, titulo, nombre_archivo):
    matriz = (
        resumen
        .pivot(
            index="SOM_fila",
            columns="SOM_columna",
            values=variable
        )
        .sort_index()
        .sort_index(axis=1)
        .to_numpy()
    )

    plt.figure(figsize=(8, 7))
    imagen = plt.imshow(matriz)
    plt.colorbar(imagen, label=variable)
    plt.title(titulo)
    plt.xlabel("Columna SOM")
    plt.ylabel("Fila SOM")

    for i in range(FILAS_SOM):
        for j in range(COLUMNAS_SOM):
            plt.text(
                j,
                i,
                f"{matriz[i, j]:.2f}",
                ha="center",
                va="center"
            )

    plt.tight_layout()
    plt.savefig(
        CARPETA_SOM / nombre_archivo,
        dpi=300
    )
    plt.close()

# 12. MAPAS DE COMPONENTES
mapa_componente(
    "Hm0 [m]",
    "Prototipos SOM - Hm0",
    "16_componente_Hm0.png"
)

mapa_componente(
    "Tm01 [s]",
    "Prototipos SOM - Tm01",
    "16_componente_Tm01.png"
)

mapa_componente(
    "windspeed",
    "Prototipos SOM - Windspeed",
    "16_componente_windspeed.png"
)

# 13. GUARDAR TABLA
resumen.to_csv(
    CARPETA_SOM / "16_prototipos_unidades_fisicas.csv",
    index=False,
    encoding="utf-8-sig"
)

# 14. GUARDAR RESUMEN
with open(
    CARPETA_SOM / "16_resumen_diagnostico.txt",
    "w",
    encoding="utf-8"
) as archivo:

    archivo.write("DIAGNÓSTICO SOM 7x7\n\n")
    archivo.write(f"Registros analizados: {len(matriz_som)}\n")
    archivo.write(
        f"Nodos: {FILAS_SOM * COLUMNAS_SOM}\n\n"
    )

    archivo.write("NODO MAYOR Hm0\n")
    archivo.write(nodo_hm0_max.to_string())

    archivo.write("\n\nNODO MENOR Hm0\n")
    archivo.write(nodo_hm0_min.to_string())

    archivo.write("\n\nNODO MAYOR WINDSPEED\n")
    archivo.write(nodo_viento_max.to_string())

    archivo.write("\n\nNODO MAYOR Tm01\n")
    archivo.write(nodo_periodo_max.to_string())

# FINAL
print("\nARCHIVOS GENERADOS:")
print(CARPETA_SOM / "16_prototipos_unidades_fisicas.csv")
print(CARPETA_SOM / "16_mapa_ocupacion_SOM.png")
print(CARPETA_SOM / "16_U_matrix_SOM.png")
print(CARPETA_SOM / "16_componente_Hm0.png")
print(CARPETA_SOM / "16_componente_Tm01.png")
print(CARPETA_SOM / "16_componente_windspeed.png")
print(CARPETA_SOM / "16_resumen_diagnostico.txt")

print("\nCÓDIGO 16 FINALIZADO")