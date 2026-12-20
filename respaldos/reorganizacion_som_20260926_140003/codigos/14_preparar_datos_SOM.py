import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.preprocessing import StandardScaler

# Rutas
BASE = Path(__file__).resolve().parent.parent

ARCHIVO = (
    BASE
    / "data"
    / "processed"
    / "database oleaje viento valparaiso.csv"
)

SALIDA = (
    BASE
    / "data"
    / "processed"
    / "som"
)

SALIDA.mkdir(parents=True, exist_ok=True)

# Configuracion de primera prueba
MODELO = "Access1.0"
ESCENARIO = "Historical"

VARIABLES_FISICAS = [
    "Hm0 [m]",
    "Tm01 [s]",
    "MWD [ N]",
    "windspeed",
    "winddir"
]

# 1. Cargar database
print("\nPREPARACIÓN DE DATOS PARA SOM")

df = pd.read_csv(
    ARCHIVO,
    parse_dates=["fecha"]
)

print(f"\nRegistros totales database: {len(df):,}")


# 2. Seleccionar modelo y escenario
serie = df[
    (df["modelo"] == MODELO) &
    (df["escenario"] == ESCENARIO)
].copy()

serie = serie.sort_values("fecha").reset_index(drop=True)

print(f"\nModelo: {MODELO}")
print(f"Escenario: {ESCENARIO}")
print(f"Registros encontrados: {len(serie):,}")

print("\nRango temporal:")
print("Inicio:", serie["fecha"].min())
print("Fin:   ", serie["fecha"].max())

# 3. Revisar continuedad temporal
diferencias = serie["fecha"].diff()

saltos = diferencias[
    diferencias.notna() &
    (diferencias != pd.Timedelta(hours=3))
]

print("\nREVISIÓN TEMPORAL")
print(f"Saltos distintos de 3 horas: {len(saltos)}")

if len(saltos) > 0:
    print("\nSaltos detectados:")
    for indice in saltos.index:
        print(
            serie.loc[indice - 1, "fecha"],
            "->",
            serie.loc[indice, "fecha"]
        )


# 4. Revisar valores faltantes
print("\nVALORES FALTANTES EN VARIABLES SOM")

for variable in VARIABLES_FISICAS:
    print(
        f"{variable}: "
        f"{serie[variable].isna().sum()}"
    )

# Mantener la serie original completa.
# Solo se excluyen filas incompletas para la matriz matemática
# que será utilizada posteriormente por SOM.

serie["usable_SOM"] = ~serie[VARIABLES_FISICAS].isna().any(axis=1)

datos = serie[
    serie["usable_SOM"]
].copy()

print(
    f"\nRegistros utilizables para SOM: "
    f"{len(datos):,}"
)

print(
    f"Registros conservados pero no utilizables: "
    f"{(~serie['usable_SOM']).sum():,}"
)


# 5. Transformar variables direccionales

# Convertir grados a radianes
mwd_rad = np.deg2rad(datos["MWD [ N]"])
wind_rad = np.deg2rad(datos["winddir"])

# Dirección del oleaje

datos["MWD_sin"] = np.sin(mwd_rad)
datos["MWD_cos"] = np.cos(mwd_rad)

# Dirección del viento

datos["winddir_sin"] = np.sin(wind_rad)
datos["winddir_cos"] = np.cos(wind_rad)


# 6. Matriz numerica para SOM
VARIABLES_SOM = [
    "Hm0 [m]",
    "Tm01 [s]",
    "windspeed",
    "MWD_sin",
    "MWD_cos",
    "winddir_sin",
    "winddir_cos"
]

X_original = datos[VARIABLES_SOM].copy()

print("\nVARIABLES MATEMÁTICAS USADAS POR SOM")

for variable in VARIABLES_SOM:
    print("-", variable)

# 7. Estandarizacion
scaler = StandardScaler()

X_estandarizado = scaler.fit_transform(
    X_original
)

X_som = pd.DataFrame(
    X_estandarizado,
    columns=VARIABLES_SOM
)

# Conservar fecha para poder reconstruir la serie temporal
X_som.insert(
    0,
    "fecha",
    datos["fecha"].values
)

# 8. Mostar parametros de estandarizacion
print("\nPROMEDIOS UTILIZADOS")

for variable, media in zip(
    VARIABLES_SOM,
    scaler.mean_
):
    print(
        f"{variable}: {media:.6f}"
    )

print("\nDESVIACIONES ESTÁNDAR UTILIZADAS")

for variable, desviacion in zip(
    VARIABLES_SOM,
    scaler.scale_
):
    print(
        f"{variable}: {desviacion:.6f}"
    )

# 9. Comparaciones finales
print("\nCOMPROBACIÓN MATRIZ SOM")

print(
    "Filas:",
    len(X_som)
)

print(
    "Variables matemáticas:",
    len(VARIABLES_SOM)
)

print(
    "Valores faltantes:",
    X_som[VARIABLES_SOM].isna().sum().sum()
)

print("\nPrimeras 5 filas estandarizadas:")

print(
    X_som.head().to_string(index=False)
)

# 10. Guardar resultados
serie.to_csv(
    SALIDA / "14_serie_completa_access_historical.csv",
    index=False,
    encoding="utf-8-sig"
)

datos.to_csv(
    SALIDA / "14_datos_fisicos_SOM.csv",
    index=False,
    encoding="utf-8-sig"
)

X_som.to_csv(
    SALIDA / "14_matriz_estandarizada_SOM.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nARCHIVOS GUARDADOS EN:")
print(SALIDA.resolve())

print("\nPREPARACIÓN SOM FINALIZADA")