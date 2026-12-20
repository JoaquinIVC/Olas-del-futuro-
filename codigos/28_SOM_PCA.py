import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from minisom import MiniSom

# RUTAS
BASE = Path(__file__).resolve().parent.parent
ARCHIVO = BASE / "data" / "processed" / "database oleaje viento valparaiso.csv"
CARPETA = BASE / "data" / "processed" / "som" / "28"

# CONFIGURACIÓN
FILAS = 7
COLUMNAS = 7
N_COMPONENTES = 8
SIGMA = 2.0
LEARNING_RATE = 0.5
EPOCAS = 1
SEMILLA = 42
FACTOR_DIRECCION = 1 / np.sqrt(2)

MODELOS = [
    "Access1.0",
    "CMCC-CM",
    "EC-EARTH",
    "MIROC5",
    "MRI-CGCM3"
]

VARIABLES_FISICAS = [
    "Hm0 [m]", "Tpeak [s]", "PWD [ N]", "MWD [ N]",
    "Tz [s]", "Tm10 [s]", "Tm01 [s]", "windspeed", "winddir"
]

VARIABLES_MATEMATICAS = [
    "Hm0 [m]", "Tpeak [s]", "Tz [s]", "Tm10 [s]",
    "Tm01 [s]", "windspeed",
    "PWD_sin", "PWD_cos",
    "MWD_sin", "MWD_cos",
    "winddir_sin", "winddir_cos"
]

print("\nSOM PCA - 8 COMPONENTES PRINCIPALES")

# 1. CARGAR DATOS
df = pd.read_csv(ARCHIVO, parse_dates=["fecha"])
df = df[df["modelo"].isin(MODELOS)].copy()

print(f"\nRegistros base: {len(df):,}")

# 2. REGISTROS UTILIZABLES
df["usable_SOM"] = ~df[VARIABLES_FISICAS].isna().any(axis=1)
datos = df[df["usable_SOM"]].copy()

print(f"Registros utilizables: {len(datos):,}")
print(f"Registros excluidos: {(~df['usable_SOM']).sum():,}")

# 3. DIRECCIONES A SENO/COSENO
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
X = scaler.fit_transform(datos[VARIABLES_MATEMATICAS])

# 5. PONDERAR DIRECCIONES
indices_dir = [6, 7, 8, 9, 10, 11]
X[:, indices_dir] *= FACTOR_DIRECCION

# 6. PCA
pca = PCA(n_components=N_COMPONENTES)
X_pca = pca.fit_transform(X)

varianza_retenida = pca.explained_variance_ratio_.sum() * 100

print(f"\nMatriz original ponderada: {X.shape[0]:,} x {X.shape[1]}")
print(f"Matriz PCA: {X_pca.shape[0]:,} x {X_pca.shape[1]}")
print(f"Varianza retenida: {varianza_retenida:.2f}%")

print("\nVarianza por componente:")
for i, valor in enumerate(pca.explained_variance_ratio_, start=1):
    print(f"PC{i}: {valor*100:.2f}%")

# 7. CREAR SOM
som = MiniSom(
    x=FILAS,
    y=COLUMNAS,
    input_len=N_COMPONENTES,
    sigma=SIGMA,
    learning_rate=LEARNING_RATE,
    neighborhood_function="gaussian",
    random_seed=SEMILLA
)

print("\nInicializando SOM mediante PCA...")
som.pca_weights_init(X_pca)

# 8. ORDEN DE ENTRENAMIENTO REPRODUCIBLE
rng = np.random.default_rng(SEMILLA)
indices = rng.permutation(len(X_pca))
X_train = X_pca[indices]

N_ITERACIONES = len(X_train) * EPOCAS

print("\nENTRENANDO SOM PCA")
print(f"Malla: {FILAS} x {COLUMNAS}")
print(f"Nodos: {FILAS * COLUMNAS}")
print(f"Componentes: {N_COMPONENTES}")
print(f"Registros: {len(X_train):,}")
print(f"Actualizaciones: {N_ITERACIONES:,}")

som.train_batch(
    X_train,
    num_iteration=N_ITERACIONES,
    verbose=True
)

print("\nEntrenamiento finalizado.")

# 9. ERROR DE CUANTIZACIÓN
qe = som.quantization_error(X_pca)

print(f"\nError de cuantización PCA: {qe:.6f}")

# 10. ASIGNAR BMU
print("\nAsignando BMU...")

bmus = [som.winner(x) for x in X_pca]

datos["SOM_fila"] = [b[0] for b in bmus]
datos["SOM_columna"] = [b[1] for b in bmus]
datos["SOM_nodo"] = [
    f * COLUMNAS + c + 1
    for f, c in bmus
]

# 11. OCUPACIÓN GLOBAL
ocupacion = (
    datos.groupby("SOM_nodo")
    .size()
    .reindex(range(1, FILAS * COLUMNAS + 1), fill_value=0)
    .reset_index(name="N_registros")
)

ocupacion["Porcentaje"] = (
    ocupacion["N_registros"] / len(datos) * 100
)

print(f"\nNodos ocupados: {(ocupacion['N_registros'] > 0).sum()}")
print(f"Nodos vacíos: {(ocupacion['N_registros'] == 0).sum()}")

print("\n10 nodos más frecuentes:")
print(
    ocupacion.sort_values(
        "Porcentaje",
        ascending=False
    ).head(10).to_string(index=False)
)

# 12. FRECUENCIA POR MODELO Y ESCENARIO
frecuencia_modelo = (
    datos.groupby(["modelo", "escenario", "SOM_nodo"])
    .size()
    .reset_index(name="N_registros")
)

totales_modelo = (
    frecuencia_modelo
    .groupby(["modelo", "escenario"])["N_registros"]
    .transform("sum")
)

frecuencia_modelo["Porcentaje"] = (
    frecuencia_modelo["N_registros"]
    / totales_modelo
    * 100
)

# 13. FRECUENCIA GLOBAL POR ESCENARIO
frecuencia_escenario = (
    datos.groupby(["escenario", "SOM_nodo"])
    .size()
    .reset_index(name="N_registros")
)

totales_escenario = (
    frecuencia_escenario
    .groupby("escenario")["N_registros"]
    .transform("sum")
)

frecuencia_escenario["Porcentaje"] = (
    frecuencia_escenario["N_registros"]
    / totales_escenario
    * 100
)

# 14. GUARDAR PARÁMETROS DE ESCALADO
parametros = pd.DataFrame({
    "variable": VARIABLES_MATEMATICAS,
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

# 15. GUARDAR RESULTADOS
np.save(
    CARPETA / "28_pesos_SOM_PCA_7x7.npy",
    som.get_weights()
)

np.save(
    CARPETA / "28_componentes_PCA.npy",
    pca.components_
)

np.save(
    CARPETA / "28_media_PCA.npy",
    pca.mean_
)

parametros.to_csv(
    CARPETA / "28_parametros_preprocesamiento.csv",
    index=False,
    encoding="utf-8-sig"
)

datos[
    [
        "fecha", "modelo", "escenario",
        *VARIABLES_FISICAS,
        "SOM_fila", "SOM_columna", "SOM_nodo"
    ]
].to_csv(
    CARPETA / "28_asignacion_SOM_PCA.csv",
    index=False,
    encoding="utf-8-sig"
)

ocupacion.to_csv(
    CARPETA / "28_ocupacion_SOM_PCA.csv",
    index=False,
    encoding="utf-8-sig"
)

frecuencia_modelo.to_csv(
    CARPETA / "28_frecuencia_modelo_escenario.csv",
    index=False,
    encoding="utf-8-sig"
)

frecuencia_escenario.to_csv(
    CARPETA / "28_frecuencia_escenario_global.csv",
    index=False,
    encoding="utf-8-sig"
)

# 16. RESUMEN
with open(
    CARPETA / "28_resumen_SOM_PCA.txt",
    "w",
    encoding="utf-8"
) as archivo:

    archivo.write("SOM PCA - 8 COMPONENTES PRINCIPALES\n\n")
    archivo.write(f"Registros utilizados: {len(datos)}\n")
    archivo.write("Variables físicas originales: 9\n")
    archivo.write("Dimensiones matemáticas originales: 12\n")
    archivo.write(f"Componentes PCA utilizadas: {N_COMPONENTES}\n")
    archivo.write(f"Varianza retenida: {varianza_retenida:.6f}%\n")
    archivo.write(f"Malla SOM: {FILAS} x {COLUMNAS}\n")
    archivo.write(f"Nodos: {FILAS * COLUMNAS}\n")
    archivo.write(f"Nodos ocupados: {(ocupacion['N_registros'] > 0).sum()}\n")
    archivo.write(f"Nodos vacíos: {(ocupacion['N_registros'] == 0).sum()}\n")
    archivo.write(f"Error de cuantización: {qe}\n")

print("\nARCHIVOS GENERADOS:")
print(CARPETA / "28_pesos_SOM_PCA_7x7.npy")
print(CARPETA / "28_asignacion_SOM_PCA.csv")
print(CARPETA / "28_ocupacion_SOM_PCA.csv")
print(CARPETA / "28_frecuencia_modelo_escenario.csv")
print(CARPETA / "28_frecuencia_escenario_global.csv")
print(CARPETA / "28_resumen_SOM_PCA.txt")

print("\nCÓDIGO 28 FINALIZADO")