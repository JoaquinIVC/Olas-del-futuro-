import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA

# RUTAS
BASE = Path(__file__).resolve().parent.parent
ARCHIVO = BASE / "data" / "processed" / "database oleaje viento valparaiso.csv"
CARPETA = BASE / "data" / "processed" / "som" / "26"

VARIABLES_FISICAS = [
    "Hm0 [m]",
    "Tpeak [s]",
    "PWD [ N]",
    "MWD [ N]",
    "Tz [s]",
    "Tm10 [s]",
    "Tm01 [s]",
    "windspeed",
    "winddir"
]

VARIABLES_PCA = [
    "Hm0 [m]",
    "Tpeak [s]",
    "Tz [s]",
    "Tm10 [s]",
    "Tm01 [s]",
    "windspeed",
    "PWD_sin",
    "PWD_cos",
    "MWD_sin",
    "MWD_cos",
    "winddir_sin",
    "winddir_cos"
]

print("\nPCA - VARIABLES OLEAJE Y VIENTO")

# 1. CARGAR DATOS
df = pd.read_csv(ARCHIVO)

print(f"\nRegistros base: {len(df):,}")

# 2. ELIMINAR SOLO REGISTROS INCOMPLETOS PARA PCA
datos = df.dropna(subset=VARIABLES_FISICAS).copy()

print(f"Registros utilizables: {len(datos):,}")
print(f"Registros excluidos: {len(df) - len(datos):,}")

# 3. TRANSFORMAR DIRECCIONES
pwd = np.deg2rad(datos["PWD [ N]"])
mwd = np.deg2rad(datos["MWD [ N]"])
wind = np.deg2rad(datos["winddir"])

datos["PWD_sin"] = np.sin(pwd)
datos["PWD_cos"] = np.cos(pwd)
datos["MWD_sin"] = np.sin(mwd)
datos["MWD_cos"] = np.cos(mwd)
datos["winddir_sin"] = np.sin(wind)
datos["winddir_cos"] = np.cos(wind)

# 4. ESTANDARIZAR
scaler = StandardScaler()

X = scaler.fit_transform(
    datos[VARIABLES_PCA]
)

print(f"\nMatriz PCA: {X.shape[0]:,} x {X.shape[1]}")

# 5. PCA CON TODAS LAS COMPONENTES
pca = PCA()
X_pca = pca.fit_transform(X)

varianza = pca.explained_variance_ratio_
acumulada = np.cumsum(varianza)

# 6. TABLA DE VARIANZA
tabla_varianza = pd.DataFrame({
    "Componente": [
        f"PC{i+1}"
        for i in range(len(varianza))
    ],
    "Varianza_pct": varianza * 100,
    "Varianza_acumulada_pct": acumulada * 100
})

print("\nVARIANZA EXPLICADA")

print(
    tabla_varianza.to_string(
        index=False,
        formatters={
            "Varianza_pct": "{:.2f}".format,
            "Varianza_acumulada_pct": "{:.2f}".format
        }
    )
)

# 7. NÚMERO DE COMPONENTES PARA 90%, 95% Y 99%
for objetivo in [0.90, 0.95, 0.99]:

    n = np.argmax(
        acumulada >= objetivo
    ) + 1

    print(
        f"\nComponentes para explicar "
        f"{objetivo*100:.0f}%: {n}"
    )

# 8. CARGAS DE LAS COMPONENTES
cargas = pd.DataFrame(
    pca.components_.T,
    index=VARIABLES_PCA,
    columns=[
        f"PC{i+1}"
        for i in range(len(VARIABLES_PCA))
    ]
)

print("\nCARGAS PC1 A PC5")

print(
    cargas.iloc[:, :5]
    .round(3)
    .to_string()
)

# 9. VARIABLES MÁS IMPORTANTES POR PC
print("\nVARIABLES DOMINANTES EN LAS PRIMERAS 5 PC")

for pc in cargas.columns[:5]:

    importancia = (
        cargas[pc]
        .abs()
        .sort_values(ascending=False)
        .head(5)
    )

    print(f"\n{pc}")

    for variable, valor in importancia.items():
        print(
            f"{variable}: "
            f"{cargas.loc[variable, pc]:.4f}"
        )

# 10. GRÁFICO DE VARIANZA ACUMULADA
plt.figure(figsize=(8, 5))

plt.plot(
    range(1, len(acumulada) + 1),
    acumulada * 100,
    marker="o"
)

plt.axhline(
    90,
    linestyle="--"
)

plt.axhline(
    95,
    linestyle="--"
)

plt.xlabel("Número de componentes principales")
plt.ylabel("Varianza acumulada [%]")
plt.title("Varianza explicada acumulada - PCA")
plt.xticks(range(1, len(acumulada) + 1))
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    CARPETA / "26_varianza_acumulada_PCA.png",
    dpi=300
)

plt.close()

# 11. GUARDAR RESULTADOS
tabla_varianza.to_csv(
    CARPETA / "26_varianza_PCA.csv",
    index=False,
    encoding="utf-8-sig"
)

cargas.to_csv(
    CARPETA / "26_cargas_PCA.csv",
    encoding="utf-8-sig"
)

with open(
    CARPETA / "26_resumen_PCA.txt",
    "w",
    encoding="utf-8"
) as archivo:

    archivo.write("PCA - VARIABLES OLEAJE Y VIENTO\n\n")
    archivo.write(
        f"Registros utilizados: {len(datos)}\n"
    )

    archivo.write(
        f"Variables matemáticas originales: "
        f"{len(VARIABLES_PCA)}\n\n"
    )

    archivo.write(
        tabla_varianza.to_string(index=False)
    )

    for objetivo in [0.90, 0.95, 0.99]:

        n = np.argmax(
            acumulada >= objetivo
        ) + 1

        archivo.write(
            f"\n\nComponentes para "
            f"{objetivo*100:.0f}%: {n}"
        )

    archivo.write(
        "\n\nCARGAS PC1-PC5\n\n"
    )

    archivo.write(
        cargas.iloc[:, :5]
        .round(4)
        .to_string()
    )

print("\nARCHIVOS GENERADOS:")
print(CARPETA / "26_varianza_PCA.csv")
print(CARPETA / "26_cargas_PCA.csv")
print(CARPETA / "26_varianza_acumulada_PCA.png")
print(CARPETA / "26_resumen_PCA.txt")

print("\nCÓDIGO 26 FINALIZADO")