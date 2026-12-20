import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.preprocessing import StandardScaler
from minisom import MiniSom

# RUTAS
BASE = Path(__file__).resolve().parent.parent
ARCHIVO = BASE / "data" / "processed" / "database oleaje viento valparaiso.csv"
CARPETA = BASE / "data" / "processed" / "som" / "23"

# CONFIGURACIÓN
FILAS = 7
COLUMNAS = 7
SIGMA = 2.0
LEARNING_RATE = 0.5
EPOCAS = 1
SEMILLA = 42

MODELOS = [
    "Access1.0",
    "CMCC-CM",
    "EC-EARTH",
    "MIROC5",
    "MRI-CGCM3"
]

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

VARIABLES_SOM = [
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

print("\nSOM CORREGIDO - PESO DE VARIABLES DIRECCIONALES")

# 1. CARGAR BASE
df = pd.read_csv(ARCHIVO, parse_dates=["fecha"])
df = df[df["modelo"].isin(MODELOS)].copy()

print(f"\nRegistros base: {len(df):,}")

# 2. DATOS COMPLETOS
df["usable_SOM"] = ~df[VARIABLES_FISICAS].isna().any(axis=1)
datos = df[df["usable_SOM"]].copy()

print(f"Registros utilizables: {len(datos):,}")
print(f"Registros excluidos: {(~df['usable_SOM']).sum():,}")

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
X = scaler.fit_transform(datos[VARIABLES_SOM])

# 5. CORREGIR PESO DE DIRECCIONES
FACTOR_DIRECCION = 1 / np.sqrt(2)

indices_direcciones = [6, 7, 8, 9, 10, 11]

X[:, indices_direcciones] *= FACTOR_DIRECCION

print(f"\nMatriz SOM: {X.shape[0]:,} x {X.shape[1]}")
print("Factor aplicado a seno/coseno:", FACTOR_DIRECCION)
print("Valores faltantes:", np.isnan(X).sum())

# 6. CREAR SOM
som = MiniSom(
    x=FILAS,
    y=COLUMNAS,
    input_len=X.shape[1],
    sigma=SIGMA,
    learning_rate=LEARNING_RATE,
    neighborhood_function="gaussian",
    random_seed=SEMILLA
)

print("\nInicializando mediante PCA...")
som.pca_weights_init(X)

# 7. ENTRENAR CON TODOS LOS DATOS
rng = np.random.default_rng(SEMILLA)
indices = rng.permutation(len(X))
X_train = X[indices]

N_ITERACIONES = len(X_train) * EPOCAS

print("\nENTRENANDO")
print(f"Malla: {FILAS} x {COLUMNAS}")
print(f"Nodos: {FILAS * COLUMNAS}")
print(f"Actualizaciones: {N_ITERACIONES:,}")

som.train_batch(
    X_train,
    num_iteration=N_ITERACIONES,
    verbose=True
)

# 8. ERROR
error = som.quantization_error(X)

print(f"\nError de cuantización: {error:.6f}")

# 9. BMU
print("\nAsignando BMU...")

bmus = [som.winner(x) for x in X]

datos["SOM_fila"] = [b[0] for b in bmus]
datos["SOM_columna"] = [b[1] for b in bmus]
datos["SOM_nodo"] = [
    f * COLUMNAS + c + 1
    for f, c in bmus
]

# 10. FRECUENCIA POR ESCENARIO
frecuencia = (
    datos
    .groupby(["escenario", "SOM_nodo"])
    .size()
    .reset_index(name="N_registros")
)

totales = (
    frecuencia
    .groupby("escenario")["N_registros"]
    .transform("sum")
)

frecuencia["Porcentaje"] = (
    frecuencia["N_registros"] / totales * 100
)

# 11. GUARDAR PARÁMETROS
parametros = pd.DataFrame({
    "variable": VARIABLES_SOM,
    "media": scaler.mean_,
    "desviacion": scaler.scale_
})

parametros["factor_peso"] = 1.0
parametros.loc[
    parametros["variable"].isin([
        "PWD_sin", "PWD_cos",
        "MWD_sin", "MWD_cos",
        "winddir_sin", "winddir_cos"
    ]),
    "factor_peso"
] = FACTOR_DIRECCION

# 12. GUARDAR RESULTADOS
np.save(
    CARPETA / "23_pesos_SOM_corregido.npy",
    som.get_weights()
)

datos.to_csv(
    CARPETA / "23_asignacion_SOM_corregido.csv",
    index=False,
    encoding="utf-8-sig"
)

frecuencia.to_csv(
    CARPETA / "23_frecuencia_escenario.csv",
    index=False,
    encoding="utf-8-sig"
)

parametros.to_csv(
    CARPETA / "23_parametros_SOM_corregido.csv",
    index=False,
    encoding="utf-8-sig"
)

with open(
    CARPETA / "23_resumen_SOM_corregido.txt",
    "w",
    encoding="utf-8"
) as archivo:

    archivo.write("SOM CORREGIDO - DIRECCIONES\n\n")
    archivo.write(f"Registros utilizados: {len(datos)}\n")
    archivo.write("Variables físicas: 9\n")
    archivo.write("Dimensiones matemáticas: 12\n")
    archivo.write(f"Malla: {FILAS} x {COLUMNAS}\n")
    archivo.write(f"Nodos: {FILAS * COLUMNAS}\n")
    archivo.write(
        f"Factor direccional: {FACTOR_DIRECCION}\n"
    )
    archivo.write(
        f"Error de cuantización: {error}\n"
    )

print("\nARCHIVOS GENERADOS:")
print(CARPETA / "23_pesos_SOM_corregido.npy")
print(CARPETA / "23_asignacion_SOM_corregido.csv")
print(CARPETA / "23_frecuencia_escenario.csv")
print(CARPETA / "23_parametros_SOM_corregido.csv")
print(CARPETA / "23_resumen_SOM_corregido.txt")

print("\nCÓDIGO 23 FINALIZADO")