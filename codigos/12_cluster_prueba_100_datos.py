import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

# Rutas
BASE = Path(__file__).resolve().parent.parent
ARCHIVO = BASE / "data" / "processed" / "valparaiso_maestro.parquet"
SALIDA = BASE / "data" / "processed" / "cluster_prueba_100"
SALIDA.mkdir(parents=True, exist_ok=True)

# Configuración
MODELO = "Access1.0"
ESCENARIO = "Historical"
N_DATOS = 100
K = 3
SEMILLA = 42

VARIABLES = ["Hm0 [m]", "Tpeak [s]", "windspeed"]

# 1. Cargar datos
df = pd.read_parquet(
    ARCHIVO,
    columns=["fecha", "modelo", "escenario", *VARIABLES]
)

# 2. Filtrar modelo y escenario
df = df[
    (df["modelo"] == MODELO) &
    (df["escenario"] == ESCENARIO)
].dropna(subset=VARIABLES)

# 3. Elegir 100 registros aleatorios reproducibles
muestra = (
    df.sample(n=N_DATOS, random_state=SEMILLA)
      .sort_values("fecha")
      .reset_index(drop=True)
)

# 4. Estandarizar
scaler = StandardScaler()
X = scaler.fit_transform(muestra[VARIABLES])

# 5. K-means
kmeans = KMeans(
    n_clusters=K,
    random_state=SEMILLA,
    n_init=10
)

muestra["Cluster"] = kmeans.fit_predict(X)

# 6. Centroides en unidades originales
centros = scaler.inverse_transform(kmeans.cluster_centers_)

centroides = pd.DataFrame(
    centros,
    columns=VARIABLES
)

centroides.insert(0, "Cluster", range(K))

conteo = muestra["Cluster"].value_counts().sort_index()
centroides.insert(
    1,
    "N",
    centroides["Cluster"].map(conteo)
)

# 7. Mostrar resultados
print("\nPRUEBA DE CLUSTERING")
print(f"Modelo: {MODELO}")
print(f"Escenario: {ESCENARIO}")
print(f"Registros: {len(muestra)}")
print(f"Variables: {VARIABLES}")
print(f"Clusters: {K}")

print("\nRegistros por cluster:")
print(conteo)

print("\nCentroides:")
print(centroides.round(3).to_string(index=False))

# 8. Gráfico
plt.figure(figsize=(8, 6))

scatter = plt.scatter(
    muestra["Hm0 [m]"],
    muestra["windspeed"],
    c=muestra["Cluster"],
    s=60
)

plt.xlabel("Hm0 [m]")
plt.ylabel("Windspeed")
plt.title("K-means con 100 registros\nAccess1.0 - Historical")
plt.grid(alpha=0.25)
plt.colorbar(scatter, label="Cluster")
plt.tight_layout()

plt.savefig(
    SALIDA / "12_cluster_100_datos.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# 9. Guardar resultados
muestra.to_csv(
    SALIDA / "12_cluster_100_datos.csv",
    index=False
)

centroides.to_csv(
    SALIDA / "12_centroides_clusters.csv",
    index=False
)

print("\nArchivos guardados en:")
print(SALIDA.resolve())
print("\nCLUSTERING FINALIZADO")