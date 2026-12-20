import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
CARPETA = BASE / "data" / "processed" / "som" / "32"

PESOS = CARPETA.parent / "29" / "29_pesos_SOM_10x10.npy"
PROTOTIPOS = CARPETA.parent / "30" / "30_prototipos_SOM_definitivo.csv"
OCUPACION = CARPETA.parent / "30" / "30_ocupacion_SOM_definitivo.csv"

FILAS = 10
COLUMNAS = 10

print("FIGURAS PARA ENTREGA SOM")


# 1. Cargar resultados del SOM ya entrenado         

pesos = np.load(PESOS)
prototipos = pd.read_csv(PROTOTIPOS)
ocupacion = pd.read_csv(OCUPACION)

print("Pesos SOM:", pesos.shape)
print("Prototipos:", len(prototipos))
print("Nodos ocupados:", (ocupacion["N_registros"] > 0).sum())


# 2. U-Matrix


u_matrix = np.zeros((FILAS, COLUMNAS))

for i in range(FILAS):
    for j in range(COLUMNAS):

        distancias = []

        for di in [-1, 0, 1]:
            for dj in [-1, 0, 1]:

                if di == 0 and dj == 0:
                    continue

                ni = i + di
                nj = j + dj

                if (
                    0 <= ni < FILAS
                    and 0 <= nj < COLUMNAS
                ):
                    distancia = np.linalg.norm(
                        pesos[i, j] - pesos[ni, nj]
                    )

                    distancias.append(distancia)

        u_matrix[i, j] = np.mean(distancias)


# 3. Figura U-Matrix


fig, ax = plt.subplots(figsize=(9, 8))

imagen = ax.imshow(u_matrix)

plt.colorbar(
    imagen,
    ax=ax,
    label="Distancia media entre prototipos vecinos"
)

for i in range(FILAS):
    for j in range(COLUMNAS):

        nodo = i * COLUMNAS + j + 1

        ax.text(
            j,
            i,
            str(nodo),
            ha="center",
            va="center",
            fontsize=7
        )

ax.set_xlabel("Columna SOM")
ax.set_ylabel("Fila SOM")
ax.set_title(
    "U-Matrix del Self-Organizing Map 10×10"
)

plt.tight_layout()

plt.savefig(
    CARPETA / "32_U_Matrix_SOM.png",
    dpi=300
)

plt.close()


# 4. Mapa fisico de los nodos


hm0 = (
    prototipos
    .sort_values("SOM_nodo")["Hm0 [m]"]
    .to_numpy()
    .reshape(FILAS, COLUMNAS)
)

fig, ax = plt.subplots(figsize=(9, 8))

imagen = ax.imshow(hm0)

plt.colorbar(
    imagen,
    ax=ax,
    label="Hm0 del prototipo [m]"
)

for i in range(FILAS):
    for j in range(COLUMNAS):

        nodo = i * COLUMNAS + j + 1

        ax.text(
            j,
            i,
            f"{nodo}\n{hm0[i,j]:.2f}",
            ha="center",
            va="center",
            fontsize=6
        )

ax.set_xlabel("Columna SOM")
ax.set_ylabel("Fila SOM")
ax.set_title(
    "Mapa de nodos SOM – Hm0 del prototipo"
)

plt.tight_layout()

plt.savefig(
    CARPETA / "32_mapa_nodos_Hm0.png",
    dpi=300
)

plt.close()


# 5. Tabla para interpretar nodos


tabla = prototipos.merge(
    ocupacion[
        ["SOM_nodo", "N_registros", "Porcentaje"]
    ],
    on="SOM_nodo",
    how="left"
)

tabla.to_csv(
    CARPETA / "32_nodos_interpretacion.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nARCHIVOS GENERADOS:")
print(CARPETA / "32_U_Matrix_SOM.png")
print(CARPETA / "32_mapa_nodos_Hm0.png")
print(CARPETA / "32_nodos_interpretacion.csv")

print("\nCÓDIGO 32 FINALIZADO")