import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Rutas
BASE = Path(__file__).resolve().parent.parent
ENTRADA = BASE / "data" / "processed" / "cluster_prueba_100"
ARCHIVO = ENTRADA / "12_cluster_100_datos.csv"
SALIDA = ENTRADA / "12b_visualizacion_clusters.png"

# 1. Cargar los 100 datos ya clasificados
df = pd.read_csv(ARCHIVO)

print("\nVISUALIZACIÓN DE LOS CLUSTERS")
print(f"Registros: {len(df)}")
print(f"Clusters: {sorted(df['Cluster'].unique())}")

# 2. Crear los tres gráficos
fig, axes = plt.subplots(1, 3, figsize=(17, 5))

graficos = [
    ("Hm0 [m]", "windspeed", "Hm0 vs Windspeed"),
    ("Hm0 [m]", "Tpeak [s]", "Hm0 vs Tpeak"),
    ("Tpeak [s]", "windspeed", "Tpeak vs Windspeed")
]

for ax, (x, y, titulo) in zip(axes, graficos):

    scatter = ax.scatter(
        df[x],
        df[y],
        c=df["Cluster"],
        s=55
    )

    ax.set_xlabel(x)
    ax.set_ylabel(y)
    ax.set_title(titulo)
    ax.grid(alpha=0.25)

# 3. Dejar espacio libre a la derecha
fig.subplots_adjust(
    top=0.80,
    right=0.88,
    wspace=0.30
)

# 4. Crear un eje exclusivo para la barra de clusters
barra_ax = fig.add_axes([
    0.91,   # posición horizontal
    0.18,   # posición vertical
    0.015,  # ancho
    0.62    # alto
])

barra = fig.colorbar(
    scatter,
    cax=barra_ax,
    ticks=[0, 1, 2]
)

barra.set_label("Cluster")

# 5. Título general
fig.suptitle(
    "Visualización de los clusters - 100 registros\n"
    "Access1.0 - Historical",
    fontsize=15
)

# 6. Guardar
plt.savefig(
    SALIDA,
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nGráfico guardado en:")
print(SALIDA.resolve())
print("\nVISUALIZACIÓN FINALIZADA")