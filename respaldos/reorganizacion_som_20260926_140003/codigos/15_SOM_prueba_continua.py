import pandas as pd
import numpy as np
from pathlib import Path
from minisom import MiniSom


# Rutas
BASE = Path(__file__).resolve().parent.parent

CARPETA_SOM = (
    BASE
    / "data"
    / "processed"
    / "som"
)

ARCHIVO = (
    CARPETA_SOM
    / "14_matriz_estandarizada_SOM.csv"
)

# Configuracion del SOM
FILAS_SOM = 7
COLUMNAS_SOM = 7

SIGMA = 2.0
LEARNING_RATE = 0.5

SEMILLA = 42

# Número de veces que recorreremos aproximadamente
# la serie completa durante el entrenamiento.
EPOCAS = 3

# 1. Cargar matriz preparada por el código 14
print("\nENTRENAMIENTO SOM - PRUEBA CONTINUA")

df = pd.read_csv(
    ARCHIVO,
    parse_dates=["fecha"]
)

print(f"\nRegistros cargados: {len(df):,}")
print("Inicio:", df["fecha"].min())
print("Fin:   ", df["fecha"].max())


# 2. Definir variables matemáticas
VARIABLES_SOM = [
    "Hm0 [m]",
    "Tm01 [s]",
    "windspeed",
    "MWD_sin",
    "MWD_cos",
    "winddir_sin",
    "winddir_cos"
]

X = df[VARIABLES_SOM].to_numpy(
    dtype=np.float64
)

print(
    f"\nMatriz de entrada: "
    f"{X.shape[0]:,} filas x {X.shape[1]} variables"
)

print(
    "Valores faltantes:",
    np.isnan(X).sum()
)

# 3. Crear el SOM
print("\nCONFIGURACIÓN DEL SOM")

print(
    f"Malla: {FILAS_SOM} x {COLUMNAS_SOM}"
)

print(
    f"Número de nodos: "
    f"{FILAS_SOM * COLUMNAS_SOM}"
)

print(
    f"Sigma inicial: {SIGMA}"
)

print(
    f"Tasa de aprendizaje inicial: "
    f"{LEARNING_RATE}"
)

som = MiniSom(
    x=FILAS_SOM,
    y=COLUMNAS_SOM,
    input_len=X.shape[1],
    sigma=SIGMA,
    learning_rate=LEARNING_RATE,
    neighborhood_function="gaussian",
    random_seed=SEMILLA
)


# 4. Inicializar los prototipos

# Se utiliza inicialización PCA para distribuir los
# prototipos inicialmente de acuerdo con la estructura
# principal de los datos.

print("\nInicializando prototipos mediante PCA...")

som.pca_weights_init(X)

print("Inicialización terminada.")


# 5. Entrenar SOM
N_ITERACIONES = len(X) * EPOCAS

print("\nENTRENANDO SOM")
print(f"Épocas aproximadas: {EPOCAS}")
print(f"Actualizaciones totales: {N_ITERACIONES:,}")

# train_batch recorre los registros de forma secuencial.
# La serie utilizada proviene del período continuo
# Access1.0 - Historical preparado en el código 14.

som.train_batch(
    data=X,
    num_iteration=N_ITERACIONES,
    verbose=True
)

print("\nEntrenamiento finalizado.")

# 6. Obtener BMU de cada registro 
print("\nAsignando cada observación a su BMU...")

bmus = [
    som.winner(registro)
    for registro in X
]

fila_bmu = [
    posicion[0]
    for posicion in bmus
]

columna_bmu = [
    posicion[1]
    for posicion in bmus
]

# Número único para facilitar análisis posteriores:
# fila 0, columna 0 -> nodo 1
# fila 0, columna 1 -> nodo 2
# fila 6, columna 6 -> nodo 49

nodo_bmu = [
    fila * COLUMNAS_SOM + columna + 1
    for fila, columna in bmus
]

asignacion = pd.DataFrame({
    "fecha": df["fecha"],
    "SOM_fila": fila_bmu,
    "SOM_columna": columna_bmu,
    "SOM_nodo": nodo_bmu
})

# 7. Contar cuantos registros quedaron en cada nodo
conteo = (
    asignacion
    .groupby(
        [
            "SOM_fila",
            "SOM_columna",
            "SOM_nodo"
        ]
    )
    .size()
    .reset_index(
        name="N_registros"
    )
)

conteo["Porcentaje"] = (
    conteo["N_registros"]
    / len(asignacion)
    * 100
)

# Agregar nodos sin observaciones, si existieran

todos_nodos = []

for fila in range(FILAS_SOM):
    for columna in range(COLUMNAS_SOM):

        nodo = (
            fila * COLUMNAS_SOM
            + columna
            + 1
        )

        todos_nodos.append({
            "SOM_fila": fila,
            "SOM_columna": columna,
            "SOM_nodo": nodo
        })

todos_nodos = pd.DataFrame(
    todos_nodos
)

conteo = todos_nodos.merge(
    conteo,
    on=[
        "SOM_fila",
        "SOM_columna",
        "SOM_nodo"
    ],
    how="left"
)

conteo["N_registros"] = (
    conteo["N_registros"]
    .fillna(0)
    .astype(int)
)

conteo["Porcentaje"] = (
    conteo["Porcentaje"]
    .fillna(0)
)


# 8. Calcular error de cuantizacion
error_cuantizacion = (
    som.quantization_error(X)
)

print(
    "\nError de cuantización:",
    round(error_cuantizacion, 6)
)


# 9. Mostrar resumen
nodos_ocupados = (
    conteo["N_registros"] > 0
).sum()

nodos_vacios = (
    conteo["N_registros"] == 0
).sum()

print("\nRESUMEN SOM")

print(
    f"Nodos totales: "
    f"{FILAS_SOM * COLUMNAS_SOM}"
)

print(
    f"Nodos ocupados: {nodos_ocupados}"
)

print(
    f"Nodos vacíos: {nodos_vacios}"
)

print("\n10 nodos con mayor cantidad de registros:")

top10 = (
    conteo
    .sort_values(
        "N_registros",
        ascending=False
    )
    .head(10)
)

print(
    top10.to_string(
        index=False
    )
)


# 10. Guardar prototipos
pesos = som.get_weights()

np.save(
    CARPETA_SOM
    / "15_pesos_SOM_7x7.npy",
    pesos
)

# También guardaremos los pesos como tabla CSV
# para poder revisarlos manualmente.

filas_pesos = []

for fila in range(FILAS_SOM):

    for columna in range(COLUMNAS_SOM):

        nodo = (
            fila * COLUMNAS_SOM
            + columna
            + 1
        )

        registro = {
            "SOM_fila": fila,
            "SOM_columna": columna,
            "SOM_nodo": nodo
        }

        for i, variable in enumerate(
            VARIABLES_SOM
        ):
            registro[variable] = (
                pesos[fila, columna, i]
            )

        filas_pesos.append(
            registro
        )

tabla_pesos = pd.DataFrame(
    filas_pesos
)


# 11. Guardar resultados


asignacion.to_csv(
    CARPETA_SOM
    / "15_asignacion_BMU.csv",
    index=False,
    encoding="utf-8-sig"
)

conteo.to_csv(
    CARPETA_SOM
    / "15_ocupacion_nodos.csv",
    index=False,
    encoding="utf-8-sig"
)

tabla_pesos.to_csv(
    CARPETA_SOM
    / "15_prototipos_estandarizados.csv",
    index=False,
    encoding="utf-8-sig"
)

# Guardar configuración y error

with open(
    CARPETA_SOM
    / "15_resumen_entrenamiento.txt",
    "w",
    encoding="utf-8"
) as archivo_resumen:
    archivo_resumen.write(
        "ENTRENAMIENTO SOM\n\n"
    )
    archivo_resumen.write(
        f"Registros: {len(X)}\n"
    )
    archivo_resumen.write(
        f"Variables matemáticas: "
        f"{len(VARIABLES_SOM)}\n"
    )
    archivo_resumen.write(
        f"Malla: "
        f"{FILAS_SOM} x {COLUMNAS_SOM}\n"
    )
    archivo_resumen.write(
        f"Nodos: "
        f"{FILAS_SOM * COLUMNAS_SOM}\n"
    )
    archivo_resumen.write(
        f"Épocas: {EPOCAS}\n"
    )
    archivo_resumen.write(
        f"Actualizaciones: "
        f"{N_ITERACIONES}\n"
    )
    archivo_resumen.write(
        f"Sigma inicial: {SIGMA}\n"
    )
    archivo_resumen.write(
        f"Learning rate inicial: "
        f"{LEARNING_RATE}\n"
    )
    archivo_resumen.write(
        f"Error de cuantización: "
        f"{error_cuantizacion}\n"
    )
    archivo_resumen.write(
        f"Nodos ocupados: "
        f"{nodos_ocupados}\n"
    )
    archivo_resumen.write(
        f"Nodos vacíos: "
        f"{nodos_vacios}\n"
    )


# Final
print("\nARCHIVOS GENERADOS:")

print(
    CARPETA_SOM
    / "15_pesos_SOM_7x7.npy"
)
print(
    CARPETA_SOM
    / "15_asignacion_BMU.csv"
)
print(
    CARPETA_SOM
    / "15_ocupacion_nodos.csv"
)
print(
    CARPETA_SOM
    / "15_prototipos_estandarizados.csv"
)
print(
    CARPETA_SOM
    / "15_resumen_entrenamiento.txt"
)
print(
    "\nCÓDIGO 15 FINALIZADO"
)