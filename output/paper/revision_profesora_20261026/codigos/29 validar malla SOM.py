import pandas as pd
import numpy as np
from pathlib import Path
from minisom import MiniSom

BASE = Path(__file__).resolve().parent.parent
ARCHIVO = BASE / "data" / "processed" / "database oleaje viento valparaiso.csv"
CARPETA = BASE / "data" / "processed" / "som" / "29"

PARAMETROS = CARPETA.parent / "28" / "28_parametros_preprocesamiento.csv"
COMPONENTES = CARPETA.parent / "28" / "28_componentes_PCA.npy"
MEDIA_PCA = CARPETA.parent / "28" / "28_media_PCA.npy"

SEMILLA = 42
LEARNING_RATE = 0.5
EPOCAS = 1
BATCH = 5000

MALLAS = [
    (5, 5),
    (7, 7),
    (10, 10)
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

print("\nVALIDACIÓN DEL TAMAÑO DE MALLA SOM")

# 1. CARGAR DATOS
df = pd.read_csv(
    ARCHIVO,
    usecols=VARIABLES_FISICAS
)

datos = df.dropna(subset=VARIABLES_FISICAS).copy()

print(f"\nRegistros utilizables: {len(datos):,}")

# 2. RECONSTRUIR DIRECCIONES
pwd = np.deg2rad(datos["PWD [ N]"].to_numpy())
mwd = np.deg2rad(datos["MWD [ N]"].to_numpy())
wind = np.deg2rad(datos["winddir"].to_numpy())

X = np.column_stack([
    datos["Hm0 [m]"],
    datos["Tpeak [s]"],
    datos["Tz [s]"],
    datos["Tm10 [s]"],
    datos["Tm01 [s]"],
    datos["windspeed"],
    np.sin(pwd),
    np.cos(pwd),
    np.sin(mwd),
    np.cos(mwd),
    np.sin(wind),
    np.cos(wind)
]).astype(np.float64)

# 3. APLICAR EXACTAMENTE EL PREPROCESAMIENTO DEL CÓDIGO 28
parametros = pd.read_csv(PARAMETROS).set_index("variable")

media = parametros.loc[
    VARIABLES_MATEMATICAS,
    "media"
].to_numpy()

desviacion = parametros.loc[
    VARIABLES_MATEMATICAS,
    "desviacion"
].to_numpy()

factores = parametros.loc[
    VARIABLES_MATEMATICAS,
    "factor_peso"
].to_numpy()

X = (X - media) / desviacion
X = X * factores

componentes = np.load(COMPONENTES)
media_pca = np.load(MEDIA_PCA)

X_pca = (
    X - media_pca
) @ componentes.T

print(f"Matriz PCA reconstruida: {X_pca.shape[0]:,} x {X_pca.shape[1]}")

# 4. MISMO ORDEN DE ENTRENAMIENTO PARA TODAS LAS MALLAS
rng = np.random.default_rng(SEMILLA)
indices = rng.permutation(len(X_pca))
X_train = X_pca[indices]

# 5. FUNCIÓN DE EVALUACIÓN
def evaluar_som(som, filas, columnas):

    pesos = som.get_weights().reshape(
        filas * columnas,
        X_pca.shape[1]
    )

    suma_qe = 0.0
    errores_topograficos = 0
    ocupacion = np.zeros(
        filas * columnas,
        dtype=np.int64
    )

    for inicio in range(0, len(X_pca), BATCH):

        fin = min(
            inicio + BATCH,
            len(X_pca)
        )

        xb = X_pca[inicio:fin]

        x2 = np.sum(
            xb**2,
            axis=1,
            keepdims=True
        )

        w2 = np.sum(
            pesos**2,
            axis=1
        )

        dist2 = (
            x2
            + w2[None, :]
            - 2 * xb @ pesos.T
        )

        dist2 = np.maximum(
            dist2,
            0
        )

        bmu = np.argmin(
            dist2,
            axis=1
        )

        minimo = dist2[
            np.arange(len(xb)),
            bmu
        ]

        suma_qe += np.sqrt(minimo).sum()

        ocupacion += np.bincount(
            bmu,
            minlength=filas * columnas
        )

        dos = np.argpartition(
            dist2,
            kth=1,
            axis=1
        )[:, :2]

        nodo1 = dos[:, 0]
        nodo2 = dos[:, 1]

        f1 = nodo1 // columnas
        c1 = nodo1 % columnas
        f2 = nodo2 // columnas
        c2 = nodo2 % columnas

        vecinos = (
            (np.abs(f1 - f2) <= 1)
            & (np.abs(c1 - c2) <= 1)
        )

        errores_topograficos += (
            ~vecinos
        ).sum()

    qe = suma_qe / len(X_pca)

    te = (
        errores_topograficos
        / len(X_pca)
    )

    nodos_ocupados = (
        ocupacion > 0
    ).sum()

    nodos_vacios = (
        ocupacion == 0
    ).sum()

    porcentajes = (
        ocupacion
        / len(X_pca)
        * 100
    )

    p = ocupacion[
        ocupacion > 0
    ] / ocupacion.sum()

    entropia = (
        -np.sum(p * np.log(p))
        / np.log(filas * columnas)
    )

    return {
        "QE": qe,
        "TE": te,
        "Nodos_ocupados": nodos_ocupados,
        "Nodos_vacios": nodos_vacios,
        "Ocupacion_max_pct": porcentajes.max(),
        "Ocupacion_min_pct": porcentajes[ocupacion > 0].min(),
        "Entropia_ocupacion": entropia
    }, ocupacion

# 6. ENTRENAR Y COMPARAR MALLAS
resultados = []

for filas, columnas in MALLAS:

    nodos = filas * columnas

    # Sigma proporcional al tamaño de la malla
    sigma = max(filas, columnas) / 3

    print("\n" + "=" * 50)
    print(f"MALLA {filas} x {columnas}")
    print(f"Nodos: {nodos}")
    print(f"Sigma: {sigma:.3f}")

    som = MiniSom(
        x=filas,
        y=columnas,
        input_len=X_pca.shape[1],
        sigma=sigma,
        learning_rate=LEARNING_RATE,
        neighborhood_function="gaussian",
        random_seed=SEMILLA
    )

    som.pca_weights_init(X_pca)

    iteraciones = (
        len(X_train)
        * EPOCAS
    )

    print(
        f"Entrenando con "
        f"{iteraciones:,} actualizaciones..."
    )

    som.train_batch(
        X_train,
        num_iteration=iteraciones,
        verbose=True
    )

    print("Evaluando...")

    metricas, ocupacion = evaluar_som(
        som,
        filas,
        columnas
    )

    resultados.append({
        "Malla": f"{filas}x{columnas}",
        "Filas": filas,
        "Columnas": columnas,
        "Nodos": nodos,
        "Sigma": sigma,
        **metricas
    })

    np.save(
        CARPETA /
        f"29_pesos_SOM_{filas}x{columnas}.npy",
        som.get_weights()
    )

    tabla_ocupacion = pd.DataFrame({
        "SOM_nodo": np.arange(
            1,
            nodos + 1
        ),
        "N_registros": ocupacion
    })

    tabla_ocupacion[
        "Porcentaje"
    ] = (
        tabla_ocupacion["N_registros"]
        / len(X_pca)
        * 100
    )

    tabla_ocupacion.to_csv(
        CARPETA /
        f"29_ocupacion_{filas}x{columnas}.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print(
        f"QE: {metricas['QE']:.6f}"
    )

    print(
        f"TE: {metricas['TE']:.6f}"
    )

    print(
        f"Nodos vacíos: "
        f"{metricas['Nodos_vacios']}"
    )

    print(
        f"Ocupación máxima: "
        f"{metricas['Ocupacion_max_pct']:.2f}%"
    )

    print(
        f"Entropía ocupación: "
        f"{metricas['Entropia_ocupacion']:.4f}"
    )

# 7. TABLA COMPARATIVA
comparacion = pd.DataFrame(
    resultados
)

print("\n" + "=" * 50)
print("COMPARACIÓN FINAL DE MALLAS")

print(
    comparacion.to_string(
        index=False,
        formatters={
            "QE": "{:.6f}".format,
            "TE": "{:.6f}".format,
            "Ocupacion_max_pct": "{:.3f}".format,
            "Ocupacion_min_pct": "{:.3f}".format,
            "Entropia_ocupacion": "{:.4f}".format
        }
    )
)

comparacion.to_csv(
    CARPETA /
    "29_comparacion_mallas_SOM.csv",
    index=False,
    encoding="utf-8-sig"
)

# 8. RESUMEN
with open(
    CARPETA /
    "29_resumen_validacion_malla.txt",
    "w",
    encoding="utf-8"
) as archivo:

    archivo.write(
        "VALIDACIÓN DEL TAMAÑO DE MALLA SOM\n\n"
    )

    archivo.write(
        f"Registros evaluados: "
        f"{len(X_pca)}\n"
    )

    archivo.write(
        "Espacio de análisis: "
        "8 componentes PCA\n\n"
    )

    archivo.write(
        comparacion.to_string(
            index=False
        )
    )

    archivo.write(
        "\n\nCRITERIOS:\n"
        "- QE menor = mejor representación de los datos.\n"
        "- TE menor = mejor preservación topológica.\n"
        "- Menos nodos vacíos = mejor utilización de la malla.\n"
        "- Entropía cercana a 1 = ocupación más distribuida.\n"
    )

print("\nARCHIVOS GENERADOS:")
print(
    CARPETA /
    "29_comparacion_mallas_SOM.csv"
)
print(
    CARPETA /
    "29_resumen_validacion_malla.txt"
)

print("\nCÓDIGO 29 FINALIZADO")