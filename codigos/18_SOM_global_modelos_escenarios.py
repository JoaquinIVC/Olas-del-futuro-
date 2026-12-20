import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from sklearn.preprocessing import StandardScaler
from minisom import MiniSom

# RUTAS
BASE = Path(__file__).resolve().parent.parent
ARCHIVO = BASE / "data" / "processed" / "database oleaje viento valparaiso.csv"
CARPETA = BASE / "data" / "processed" / "som" / "18"
CARPETA.mkdir(parents=True, exist_ok=True)

# CONFIGURACIÓN
FILAS_SOM = 7
COLUMNAS_SOM = 7
SIGMA = 2.0
LEARNING_RATE = 0.5
EPOCAS = 1
SEMILLA = 42

MODELOS = ["Access1.0", "CMCC-CM", "EC-EARTH", "MIROC5", "MRI-CGCM3"]
VARIABLES_FISICAS = ["Hm0 [m]", "Tm01 [s]", "MWD [ N]", "windspeed", "winddir"]
VARIABLES_SOM = [
    "Hm0 [m]", "Tm01 [s]", "windspeed",
    "MWD_sin", "MWD_cos",
    "winddir_sin", "winddir_cos"
]

print("\nSOM GLOBAL - MODELOS Y ESCENARIOS")

# 1. CARGAR BASE
df = pd.read_csv(ARCHIVO, parse_dates=["fecha"])
df = df[df["modelo"].isin(MODELOS)].copy()
df = df.sort_values(["modelo", "escenario", "fecha"]).reset_index(drop=True)

print(f"\nRegistros cargados: {len(df):,}")
print("\nModelos:")
print(df["modelo"].value_counts().sort_index())

print("\nEscenarios:")
print(df["escenario"].value_counts().sort_index())

# 2. REVISAR DATOS FALTANTES
print("\nVALORES FALTANTES")
for variable in VARIABLES_FISICAS:
    print(f"{variable}: {df[variable].isna().sum()}")

df["usable_SOM"] = ~df[VARIABLES_FISICAS].isna().any(axis=1)
datos = df[df["usable_SOM"]].copy()

print(f"\nRegistros utilizables: {len(datos):,}")
print(f"Registros excluidos del SOM: {(~df['usable_SOM']).sum():,}")

# 3. TRANSFORMAR DIRECCIONES
mwd_rad = np.deg2rad(datos["MWD [ N]"])
wind_rad = np.deg2rad(datos["winddir"])

datos["MWD_sin"] = np.sin(mwd_rad)
datos["MWD_cos"] = np.cos(mwd_rad)
datos["winddir_sin"] = np.sin(wind_rad)
datos["winddir_cos"] = np.cos(wind_rad)

# 4. ESTANDARIZAR
scaler = StandardScaler()
X = scaler.fit_transform(datos[VARIABLES_SOM])

print(f"\nMatriz SOM: {X.shape[0]:,} filas x {X.shape[1]} variables")
print("Valores faltantes:", np.isnan(X).sum())

# 5. CREAR SOM GLOBAL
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

# 6. ENTRENAMIENTO
# Se utilizan TODOS los registros, pero se cambia su orden.
rng = np.random.default_rng(SEMILLA)
indices = rng.permutation(len(X))
X_entrenamiento = X[indices]

N_ITERACIONES = len(X_entrenamiento) * EPOCAS

print("\nENTRENANDO SOM GLOBAL")
print(f"Malla: {FILAS_SOM} x {COLUMNAS_SOM}")
print(f"Nodos: {FILAS_SOM * COLUMNAS_SOM}")
print(f"Registros: {len(X_entrenamiento):,}")
print(f"Épocas: {EPOCAS}")
print(f"Actualizaciones: {N_ITERACIONES:,}")

som.train_batch(
    X_entrenamiento,
    num_iteration=N_ITERACIONES,
    verbose=True
)

print("\nEntrenamiento finalizado.")

# 7. ERROR DE CUANTIZACIÓN
error = som.quantization_error(X)
print(f"\nError de cuantización global: {error:.6f}")

# 8. ASIGNAR BMU A TODOS LOS REGISTROS
print("\nAsignando BMU a todos los registros...")

bmus = [som.winner(x) for x in X]

datos["SOM_fila"] = [bmu[0] for bmu in bmus]
datos["SOM_columna"] = [bmu[1] for bmu in bmus]
datos["SOM_nodo"] = [
    fila * COLUMNAS_SOM + columna + 1
    for fila, columna in bmus
]

# 9. FRECUENCIA POR MODELO Y ESCENARIO
frecuencia = (
    datos
    .groupby(["modelo", "escenario", "SOM_nodo"])
    .size()
    .reset_index(name="N_registros")
)

totales = (
    frecuencia
    .groupby(["modelo", "escenario"])["N_registros"]
    .transform("sum")
)

frecuencia["Porcentaje"] = (
    frecuencia["N_registros"] / totales * 100
)

# 10. FRECUENCIA GLOBAL POR ESCENARIO
frecuencia_escenario = (
    datos
    .groupby(["escenario", "SOM_nodo"])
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

# 11. PROTOTIPOS EN UNIDADES FÍSICAS
pesos = som.get_weights()

pesos_planos = pesos.reshape(
    FILAS_SOM * COLUMNAS_SOM,
    len(VARIABLES_SOM)
)

pesos_fisicos = scaler.inverse_transform(pesos_planos)

prototipos = pd.DataFrame(
    pesos_fisicos,
    columns=VARIABLES_SOM
)

filas = []
columnas = []
nodos = []

for fila in range(FILAS_SOM):
    for columna in range(COLUMNAS_SOM):
        filas.append(fila)
        columnas.append(columna)
        nodos.append(fila * COLUMNAS_SOM + columna + 1)

prototipos.insert(0, "SOM_fila", filas)
prototipos.insert(1, "SOM_columna", columnas)
prototipos.insert(2, "SOM_nodo", nodos)

prototipos["MWD_grados"] = (
    np.degrees(
        np.arctan2(
            prototipos["MWD_sin"],
            prototipos["MWD_cos"]
        )
    ) % 360
)

prototipos["winddir_grados"] = (
    np.degrees(
        np.arctan2(
            prototipos["winddir_sin"],
            prototipos["winddir_cos"]
        )
    ) % 360
)

prototipos_final = prototipos[
    [
        "SOM_fila",
        "SOM_columna",
        "SOM_nodo",
        "Hm0 [m]",
        "Tm01 [s]",
        "MWD_grados",
        "windspeed",
        "winddir_grados"
    ]
].copy()

# 12. COMPARACIÓN HISTORICAL - MID - END
tabla = frecuencia_escenario.pivot(
    index="SOM_nodo",
    columns="escenario",
    values="Porcentaje"
).fillna(0)

columnas = list(tabla.columns)

historical = next(
    (c for c in columnas if "Historical" in c),
    None
)

mid = next(
    (c for c in columnas if "Mid" in c),
    None
)

end = next(
    (c for c in columnas if "End" in c),
    None
)

cambios = tabla.reset_index()

if historical and mid:
    cambios["Delta_Mid_vs_Historical"] = (
        cambios[mid] - cambios[historical]
    )

if historical and end:
    cambios["Delta_End_vs_Historical"] = (
        cambios[end] - cambios[historical]
    )

# 13. MOSTRAR NODOS MÁS FRECUENTES POR ESCENARIO
print("\nNODOS MÁS FRECUENTES POR ESCENARIO")

for escenario in frecuencia_escenario["escenario"].unique():
    top = (
        frecuencia_escenario[
            frecuencia_escenario["escenario"] == escenario
        ]
        .sort_values("Porcentaje", ascending=False)
        .head(5)
    )

    print(f"\n{escenario}")
    print(
        top[
            ["SOM_nodo", "N_registros", "Porcentaje"]
        ].to_string(index=False)
    )

# 14. MAPAS DE FRECUENCIA POR ESCENARIO
for escenario in frecuencia_escenario["escenario"].unique():

    subset = frecuencia_escenario[
        frecuencia_escenario["escenario"] == escenario
    ]

    matriz = np.zeros((FILAS_SOM, COLUMNAS_SOM))

    for _, fila in subset.iterrows():
        nodo = int(fila["SOM_nodo"]) - 1
        f = nodo // COLUMNAS_SOM
        c = nodo % COLUMNAS_SOM
        matriz[f, c] = fila["Porcentaje"]

    plt.figure(figsize=(8, 7))
    imagen = plt.imshow(matriz)
    plt.colorbar(imagen, label="Frecuencia (%)")
    plt.title(f"Frecuencia SOM - {escenario}")
    plt.xlabel("Columna SOM")
    plt.ylabel("Fila SOM")

    for i in range(FILAS_SOM):
        for j in range(COLUMNAS_SOM):
            plt.text(
                j, i,
                f"{matriz[i, j]:.1f}",
                ha="center",
                va="center"
            )

    plt.tight_layout()

    nombre = (
        escenario
        .replace(" ", "_")
        .replace(".", "")
    )

    plt.savefig(
        CARPETA / f"18_frecuencia_{nombre}.png",
        dpi=300
    )

    plt.close()

# 15. GUARDAR RESULTADOS
np.save(
    CARPETA / "18_pesos_SOM_global_7x7.npy",
    pesos
)

datos[
    [
        "fecha",
        "modelo",
        "escenario",
        "Hm0 [m]",
        "Tm01 [s]",
        "MWD [ N]",
        "windspeed",
        "winddir",
        "SOM_fila",
        "SOM_columna",
        "SOM_nodo"
    ]
].to_csv(
    CARPETA / "18_asignacion_SOM_global.csv",
    index=False,
    encoding="utf-8-sig"
)

prototipos_final.to_csv(
    CARPETA / "18_prototipos_SOM_global.csv",
    index=False,
    encoding="utf-8-sig"
)

frecuencia.to_csv(
    CARPETA / "18_frecuencia_modelo_escenario.csv",
    index=False,
    encoding="utf-8-sig"
)

frecuencia_escenario.to_csv(
    CARPETA / "18_frecuencia_escenario_global.csv",
    index=False,
    encoding="utf-8-sig"
)

cambios.to_csv(
    CARPETA / "18_cambio_frecuencia_escenarios.csv",
    index=False,
    encoding="utf-8-sig"
)

# 16. RESUMEN
with open(
    CARPETA / "18_resumen_SOM_global.txt",
    "w",
    encoding="utf-8"
) as archivo:

    archivo.write("SOM GLOBAL - MODELOS Y ESCENARIOS\n\n")
    archivo.write(f"Registros totales base: {len(df)}\n")
    archivo.write(f"Registros utilizados: {len(datos)}\n")
    archivo.write(f"Modelos: {datos['modelo'].nunique()}\n")
    archivo.write(f"Escenarios: {datos['escenario'].nunique()}\n")
    archivo.write(f"Malla: {FILAS_SOM} x {COLUMNAS_SOM}\n")
    archivo.write(f"Nodos: {FILAS_SOM * COLUMNAS_SOM}\n")
    archivo.write(f"Épocas: {EPOCAS}\n")
    archivo.write(f"Error de cuantización: {error}\n")

print("\nARCHIVOS GENERADOS:")
print(CARPETA / "18_asignacion_SOM_global.csv")
print(CARPETA / "18_prototipos_SOM_global.csv")
print(CARPETA / "18_frecuencia_modelo_escenario.csv")
print(CARPETA / "18_frecuencia_escenario_global.csv")
print(CARPETA / "18_cambio_frecuencia_escenarios.csv")
print(CARPETA / "18_resumen_SOM_global.txt")
print("\nCÓDIGO 18 FINALIZADO")