import pandas as pd
import numpy as np
from pathlib import Path

# RUTAS
BASE = Path(__file__).resolve().parent.parent
CARPETA = BASE / "data" / "processed" / "som" / "21"

ARCHIVO_ASIGNACION = CARPETA.parent / "20" / "20_asignacion_SOM_todas_variables.csv"
ARCHIVO_PESOS = CARPETA.parent / "20" / "20_pesos_SOM_todas_variables.npy"
ARCHIVO_PARAMETROS = CARPETA.parent / "20" / "20_parametros_estandarizacion.csv"

FILAS = 7
COLUMNAS = 7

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

print("\nVALIDACIÓN SOM - TODAS LAS VARIABLES")

# 1. CARGAR RESULTADOS
datos = pd.read_csv(ARCHIVO_ASIGNACION, parse_dates=["fecha"])
pesos = np.load(ARCHIVO_PESOS)
parametros = pd.read_csv(ARCHIVO_PARAMETROS)

print(f"\nRegistros: {len(datos):,}")
print("Forma de pesos:", pesos.shape)

# 2. RECONSTRUIR PROTOTIPOS EN ESCALA ORIGINAL
medias = parametros.set_index("variable").loc[VARIABLES_SOM, "media"].to_numpy()
desviaciones = parametros.set_index("variable").loc[VARIABLES_SOM, "desviacion"].to_numpy()

pesos_planos = pesos.reshape(FILAS * COLUMNAS, len(VARIABLES_SOM))
pesos_originales = pesos_planos * desviaciones + medias

prototipos = pd.DataFrame(pesos_originales, columns=VARIABLES_SOM)

prototipos.insert(0, "SOM_nodo", np.arange(1, FILAS * COLUMNAS + 1))
prototipos.insert(0, "SOM_columna", np.tile(np.arange(COLUMNAS), FILAS))
prototipos.insert(0, "SOM_fila", np.repeat(np.arange(FILAS), COLUMNAS))

# 3. RECUPERAR DIRECCIONES
def recuperar_direccion(seno, coseno):
    return np.degrees(np.arctan2(seno, coseno)) % 360

prototipos["PWD_grados"] = recuperar_direccion(
    prototipos["PWD_sin"],
    prototipos["PWD_cos"]
)

prototipos["MWD_grados"] = recuperar_direccion(
    prototipos["MWD_sin"],
    prototipos["MWD_cos"]
)

prototipos["winddir_grados"] = recuperar_direccion(
    prototipos["winddir_sin"],
    prototipos["winddir_cos"]
)

# 4. MAGNITUD RESULTANTE DE LAS DIRECCIONES
prototipos["PWD_R"] = np.sqrt(
    prototipos["PWD_sin"]**2 + prototipos["PWD_cos"]**2
)

prototipos["MWD_R"] = np.sqrt(
    prototipos["MWD_sin"]**2 + prototipos["MWD_cos"]**2
)

prototipos["winddir_R"] = np.sqrt(
    prototipos["winddir_sin"]**2 + prototipos["winddir_cos"]**2
)

# 5. OCUPACIÓN DE NODOS
ocupacion = (
    datos.groupby("SOM_nodo")
    .size()
    .reindex(range(1, FILAS * COLUMNAS + 1), fill_value=0)
    .reset_index(name="N_registros")
)

ocupacion["Porcentaje"] = (
    ocupacion["N_registros"] / len(datos) * 100
)

prototipos = prototipos.merge(
    ocupacion,
    on="SOM_nodo",
    how="left"
)

print("\nNodos ocupados:", (ocupacion["N_registros"] > 0).sum())
print("Nodos vacíos:", (ocupacion["N_registros"] == 0).sum())

# 6. EXTREMOS FÍSICOS
variables = [
    "Hm0 [m]",
    "Tpeak [s]",
    "Tz [s]",
    "Tm10 [s]",
    "Tm01 [s]",
    "windspeed"
]

print("\nNODOS CON MÁXIMOS")

for variable in variables:
    fila = prototipos.loc[prototipos[variable].idxmax()]
    print(
        f"{variable}: nodo {int(fila['SOM_nodo'])} "
        f"= {fila[variable]:.4f}"
    )

# 7. REVISIÓN DEL PESO MATEMÁTICO
print("\nDIMENSIONES MATEMÁTICAS POR VARIABLE FÍSICA")
print("Hm0: 1")
print("Tpeak: 1")
print("Tz: 1")
print("Tm10: 1")
print("Tm01: 1")
print("windspeed: 1")
print("PWD: 2")
print("MWD: 2")
print("winddir: 2")

print("\nTotal variables físicas: 9")
print("Total dimensiones matemáticas: 12")

print(
    "\nIMPORTANTE: las direcciones están representadas "
    "por dos dimensiones cada una."
)

# 8. TABLA FINAL
columnas_finales = [
    "SOM_fila",
    "SOM_columna",
    "SOM_nodo",
    "Hm0 [m]",
    "Tpeak [s]",
    "Tz [s]",
    "Tm10 [s]",
    "Tm01 [s]",
    "PWD_grados",
    "MWD_grados",
    "windspeed",
    "winddir_grados",
    "PWD_R",
    "MWD_R",
    "winddir_R",
    "N_registros",
    "Porcentaje"
]

resumen = prototipos[columnas_finales]

resumen.to_csv(
    CARPETA / "21_prototipos_validacion.csv",
    index=False,
    encoding="utf-8-sig"
)

ocupacion.to_csv(
    CARPETA / "21_ocupacion_SOM.csv",
    index=False,
    encoding="utf-8-sig"
)

with open(
    CARPETA / "21_resumen_validacion.txt",
    "w",
    encoding="utf-8"
) as archivo:

    archivo.write("VALIDACIÓN SOM - TODAS LAS VARIABLES\n\n")
    archivo.write(f"Registros: {len(datos)}\n")
    archivo.write(f"Nodos ocupados: {(ocupacion['N_registros'] > 0).sum()}\n")
    archivo.write(f"Nodos vacíos: {(ocupacion['N_registros'] == 0).sum()}\n")
    archivo.write("Variables físicas: 9\n")
    archivo.write("Dimensiones matemáticas: 12\n\n")

    for variable in variables:
        fila = prototipos.loc[prototipos[variable].idxmax()]
        archivo.write(
            f"Máximo {variable}: "
            f"Nodo {int(fila['SOM_nodo'])}, "
            f"{fila[variable]:.6f}\n"
        )

    archivo.write(
        "\nLas variables PWD, MWD y winddir están "
        "representadas mediante seno y coseno.\n"
    )

print("\nARCHIVOS GENERADOS:")
print(CARPETA / "21_prototipos_validacion.csv")
print(CARPETA / "21_ocupacion_SOM.csv")
print(CARPETA / "21_resumen_validacion.txt")

print("\nCÓDIGO 21 FINALIZADO")