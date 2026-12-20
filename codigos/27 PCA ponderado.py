import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA

BASE = Path(__file__).resolve().parent.parent
ARCHIVO = BASE / "data" / "processed" / "database oleaje viento valparaiso.csv"
CARPETA = BASE / "data" / "processed" / "som" / "27"

VARIABLES_FISICAS = [
    "Hm0 [m]", "Tpeak [s]", "PWD [ N]", "MWD [ N]",
    "Tz [s]", "Tm10 [s]", "Tm01 [s]", "windspeed", "winddir"
]

VARIABLES_PCA = [
    "Hm0 [m]", "Tpeak [s]", "Tz [s]", "Tm10 [s]",
    "Tm01 [s]", "windspeed",
    "PWD_sin", "PWD_cos",
    "MWD_sin", "MWD_cos",
    "winddir_sin", "winddir_cos"
]

FACTOR_DIRECCION = 1 / np.sqrt(2)

print("\nPCA PONDERADO - OLEAJE Y VIENTO")

# 1. CARGAR DATOS
df = pd.read_csv(ARCHIVO)
datos = df.dropna(subset=VARIABLES_FISICAS).copy()

print(f"\nRegistros base: {len(df):,}")
print(f"Registros utilizables: {len(datos):,}")
print(f"Registros excluidos: {len(df)-len(datos):,}")

# 2. DIRECCIONES A SENO/COSENO
pwd = np.deg2rad(datos["PWD [ N]"])
mwd = np.deg2rad(datos["MWD [ N]"])
wind = np.deg2rad(datos["winddir"])

datos["PWD_sin"] = np.sin(pwd)
datos["PWD_cos"] = np.cos(pwd)
datos["MWD_sin"] = np.sin(mwd)
datos["MWD_cos"] = np.cos(mwd)
datos["winddir_sin"] = np.sin(wind)
datos["winddir_cos"] = np.cos(wind)

# 3. ESTANDARIZAR
scaler = StandardScaler()
X = scaler.fit_transform(datos[VARIABLES_PCA])

# 4. PONDERAR DIRECCIONES
indices_dir = [6, 7, 8, 9, 10, 11]
X[:, indices_dir] *= FACTOR_DIRECCION

print(f"\nMatriz PCA ponderada: {X.shape[0]:,} x {X.shape[1]}")
print(f"Factor direccional: {FACTOR_DIRECCION:.6f}")

# 5. PCA
pca = PCA()
X_pca = pca.fit_transform(X)

varianza = pca.explained_variance_ratio_
acumulada = np.cumsum(varianza)

tabla = pd.DataFrame({
    "Componente": [f"PC{i+1}" for i in range(len(varianza))],
    "Varianza_pct": varianza * 100,
    "Varianza_acumulada_pct": acumulada * 100
})

print("\nVARIANZA EXPLICADA")
print(
    tabla.to_string(
        index=False,
        formatters={
            "Varianza_pct": "{:.2f}".format,
            "Varianza_acumulada_pct": "{:.2f}".format
        }
    )
)

# 6. NÚMERO DE COMPONENTES
for objetivo in [0.90, 0.95, 0.99]:
    n = np.argmax(acumulada >= objetivo) + 1
    print(f"\nComponentes para {objetivo*100:.0f}%: {n}")

# 7. CARGAS
cargas = pd.DataFrame(
    pca.components_.T,
    index=VARIABLES_PCA,
    columns=[f"PC{i+1}" for i in range(len(VARIABLES_PCA))]
)

print("\nCARGAS PC1-PC5")
print(cargas.iloc[:, :5].round(3).to_string())

print("\nVARIABLES DOMINANTES")

for pc in cargas.columns[:5]:
    top = cargas[pc].abs().sort_values(ascending=False).head(5)

    print(f"\n{pc}")

    for variable in top.index:
        print(f"{variable}: {cargas.loc[variable, pc]:.4f}")

# 8. GRÁFICO
plt.figure(figsize=(8, 5))

plt.plot(
    range(1, len(acumulada) + 1),
    acumulada * 100,
    marker="o"
)

plt.axhline(90, linestyle="--")
plt.axhline(95, linestyle="--")

plt.xlabel("Número de componentes principales")
plt.ylabel("Varianza acumulada [%]")
plt.title("Varianza explicada acumulada - PCA ponderado")
plt.xticks(range(1, len(acumulada) + 1))
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    CARPETA / "27_varianza_acumulada_PCA_ponderado.png",
    dpi=300
)

plt.close()

# 9. GUARDAR PARÁMETROS
parametros = pd.DataFrame({
    "variable": VARIABLES_PCA,
    "media": scaler.mean_,
    "desviacion": scaler.scale_,
    "factor_peso": 1.0
})

parametros.loc[
    parametros["variable"].isin([
        "PWD_sin", "PWD_cos",
        "MWD_sin", "MWD_cos",
        "winddir_sin", "winddir_cos"
    ]),
    "factor_peso"
] = FACTOR_DIRECCION

tabla.to_csv(
    CARPETA / "27_varianza_PCA_ponderado.csv",
    index=False,
    encoding="utf-8-sig"
)

cargas.to_csv(
    CARPETA / "27_cargas_PCA_ponderado.csv",
    encoding="utf-8-sig"
)

parametros.to_csv(
    CARPETA / "27_parametros_PCA_ponderado.csv",
    index=False,
    encoding="utf-8-sig"
)

np.save(
    CARPETA / "27_componentes_PCA.npy",
    pca.components_
)

np.save(
    CARPETA / "27_media_PCA.npy",
    pca.mean_
)

with open(
    CARPETA / "27_resumen_PCA_ponderado.txt",
    "w",
    encoding="utf-8"
) as archivo:

    archivo.write("PCA PONDERADO - OLEAJE Y VIENTO\n\n")
    archivo.write(f"Registros utilizados: {len(datos)}\n")
    archivo.write(f"Factor direccional: {FACTOR_DIRECCION}\n\n")
    archivo.write(tabla.to_string(index=False))

    for objetivo in [0.90, 0.95, 0.99]:
        n = np.argmax(acumulada >= objetivo) + 1
        archivo.write(
            f"\n\nComponentes para {objetivo*100:.0f}%: {n}"
        )

    archivo.write("\n\nCARGAS PC1-PC5\n\n")
    archivo.write(cargas.iloc[:, :5].round(4).to_string())

print("\nARCHIVOS GENERADOS:")
print(CARPETA / "27_varianza_PCA_ponderado.csv")
print(CARPETA / "27_cargas_PCA_ponderado.csv")
print(CARPETA / "27_parametros_PCA_ponderado.csv")
print(CARPETA / "27_varianza_acumulada_PCA_ponderado.png")
print(CARPETA / "27_resumen_PCA_ponderado.txt")

print("\nCÓDIGO 27 FINALIZADO")