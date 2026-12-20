import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.preprocessing import StandardScaler
from minisom import MiniSom

# RUTAS
BASE = Path(__file__).resolve().parent.parent
ARCHIVO = BASE / "data" / "processed" / "database oleaje viento valparaiso.csv"
CARPETA = BASE / "data" / "processed" / "som" / "20"

# CONFIGURACIÓN
FILAS_SOM = 7
COLUMNAS_SOM = 7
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

print("\nSOM GLOBAL - TODAS LAS VARIABLES")

# 1. CARGAR BASE
df = pd.read_csv(ARCHIVO, parse_dates=["fecha"])
df = df[df["modelo"].isin(MODELOS)].copy()

print(f"\nRegistros cargados: {len(df):,}")

# 2. REVISAR FALTANTES
print("\nVALORES FALTANTES")

for variable in VARIABLES_FISICAS:
    print(f"{variable}: {df[variable].isna().sum()}")

df["usable_SOM"] = ~df[VARIABLES_FISICAS].isna().any(axis=1)
datos = df[df["usable_SOM"]].copy()

print(f"\nRegistros utilizables: {len(datos):,}")
print(f"Registros excluidos: {(~df['usable_SOM']).sum():,}")

# 3. TRANSFORMAR DIRECCIONES
pwd_rad = np.deg2rad(datos["PWD [ N]"])
mwd_rad = np.deg2rad(datos["MWD [ N]"])
wind_rad = np.deg2rad(datos["winddir"])

datos["PWD_sin"] = np.sin(pwd_rad)
datos["PWD_cos"] = np.cos(pwd_rad)

datos["MWD_sin"] = np.sin(mwd_rad)
datos["MWD_cos"] = np.cos(mwd_rad)

datos["winddir_sin"] = np.sin(wind_rad)
datos["winddir_cos"] = np.cos(wind_rad)

# 4. ESTANDARIZAR
scaler = StandardScaler()
X = scaler.fit_transform(datos[VARIABLES_SOM])

print(
    f"\nMatriz SOM: "
    f"{X.shape[0]:,} filas x {X.shape[1]} variables"
)

print("Valores faltantes:", np.isnan(X).sum())

# 5. CREAR SOM
som = MiniSom(
    x=FILAS_SOM,
    y=COLUMNAS_SOM,
    input_len=X.shape[1],
    sigma=SIGMA,
    learning_rate=LEARNING_RATE,
    neighborhood_function="gaussian",
    random_seed=SEMILLA
)

print("\nInicializando SOM mediante PCA...")
som.pca_weights_init(X)

# 6. MEZCLAR ORDEN DE ENTRENAMIENTO
rng = np.random.default_rng(SEMILLA)
indices = rng.permutation(len(X))
X_entrenamiento = X[indices]

N_ITERACIONES = len(X_entrenamiento) * EPOCAS

print("\nENTRENANDO SOM COMPLETO")
print(f"Malla: {FILAS_SOM} x {COLUMNAS_SOM}")
print(f"Nodos: {FILAS_SOM * COLUMNAS_SOM}")
print(f"Registros: {len(X_entrenamiento):,}")
print(f"Variables matemáticas: {len(VARIABLES_SOM)}")
print(f"Actualizaciones: {N_ITERACIONES:,}")

som.train_batch(
    X_entrenamiento,
    num_iteration=N_ITERACIONES,
    verbose=True
)

print("\nEntrenamiento finalizado.")

# 7. ERROR
error = som.quantization_error(X)

print(
    f"\nError de cuantización: "
    f"{error:.6f}"
)

# 8. ASIGNAR BMU
print("\nAsignando BMU...")

bmus = [
    som.winner(registro)
    for registro in X
]

datos["SOM_fila"] = [
    bmu[0]
    for bmu in bmus
]

datos["SOM_columna"] = [
    bmu[1]
    for bmu in bmus
]

datos["SOM_nodo"] = [
    fila * COLUMNAS_SOM + columna + 1
    for fila, columna in bmus
]

# 9. FRECUENCIA POR MODELO Y ESCENARIO
frecuencia = (
    datos
    .groupby(
        ["modelo", "escenario", "SOM_nodo"]
    )
    .size()
    .reset_index(name="N_registros")
)

totales = (
    frecuencia
    .groupby(
        ["modelo", "escenario"]
    )["N_registros"]
    .transform("sum")
)

frecuencia["Porcentaje"] = (
    frecuencia["N_registros"]
    / totales
    * 100
)

# 10. FRECUENCIA GLOBAL POR ESCENARIO
frecuencia_escenario = (
    datos
    .groupby(
        ["escenario", "SOM_nodo"]
    )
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

# 11. GUARDAR PESOS
pesos = som.get_weights()

np.save(
    CARPETA / "20_pesos_SOM_todas_variables.npy",
    pesos
)

# 12. GUARDAR ASIGNACIONES
datos[
    [
        "fecha",
        "modelo",
        "escenario",
        *VARIABLES_FISICAS,
        "SOM_fila",
        "SOM_columna",
        "SOM_nodo"
    ]
].to_csv(
    CARPETA / "20_asignacion_SOM_todas_variables.csv",
    index=False,
    encoding="utf-8-sig"
)

frecuencia.to_csv(
    CARPETA / "20_frecuencia_modelo_escenario.csv",
    index=False,
    encoding="utf-8-sig"
)

frecuencia_escenario.to_csv(
    CARPETA / "20_frecuencia_escenario_global.csv",
    index=False,
    encoding="utf-8-sig"
)

# 13. GUARDAR PARÁMETROS DE ESCALADO
parametros = pd.DataFrame({
    "variable": VARIABLES_SOM,
    "media": scaler.mean_,
    "desviacion": scaler.scale_
})

parametros.to_csv(
    CARPETA / "20_parametros_estandarizacion.csv",
    index=False,
    encoding="utf-8-sig"
)

# 14. RESUMEN
with open(
    CARPETA / "20_resumen_SOM_todas_variables.txt",
    "w",
    encoding="utf-8"
) as archivo:

    archivo.write(
        "SOM GLOBAL - TODAS LAS VARIABLES\n\n"
    )

    archivo.write(
        f"Registros base: {len(df)}\n"
    )

    archivo.write(
        f"Registros utilizados: {len(datos)}\n"
    )

    archivo.write(
        f"Variables físicas: {len(VARIABLES_FISICAS)}\n"
    )

    archivo.write(
        f"Variables matemáticas: {len(VARIABLES_SOM)}\n"
    )

    archivo.write(
        f"Modelos: {datos['modelo'].nunique()}\n"
    )

    archivo.write(
        f"Escenarios: {datos['escenario'].nunique()}\n"
    )

    archivo.write(
        f"Malla: {FILAS_SOM} x {COLUMNAS_SOM}\n"
    )

    archivo.write(
        f"Error de cuantización: {error}\n"
    )

print("\nARCHIVOS GENERADOS:")
print(CARPETA / "20_pesos_SOM_todas_variables.npy")
print(CARPETA / "20_asignacion_SOM_todas_variables.csv")
print(CARPETA / "20_frecuencia_modelo_escenario.csv")
print(CARPETA / "20_frecuencia_escenario_global.csv")
print(CARPETA / "20_parametros_estandarizacion.csv")
print(CARPETA / "20_resumen_SOM_todas_variables.txt")

print("\nCÓDIGO 20 FINALIZADO")