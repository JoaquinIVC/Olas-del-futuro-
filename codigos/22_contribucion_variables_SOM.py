import pandas as pd
import numpy as np
from pathlib import Path

# RUTAS
BASE = Path(__file__).resolve().parent.parent
CARPETA = BASE / "data" / "processed" / "som" / "22"

ARCHIVO_DATOS = CARPETA.parent / "20" / "20_asignacion_SOM_todas_variables.csv"
ARCHIVO_PESOS = CARPETA.parent / "20" / "20_pesos_SOM_todas_variables.npy"
ARCHIVO_PARAMETROS = CARPETA.parent / "20" / "20_parametros_estandarizacion.csv"

print("\nCONTRIBUCIÓN DE VARIABLES A LA DISTANCIA SOM")

# 1. CARGAR DATOS
datos = pd.read_csv(ARCHIVO_DATOS)
pesos = np.load(ARCHIVO_PESOS)
parametros = pd.read_csv(ARCHIVO_PARAMETROS)

print(f"\nRegistros: {len(datos):,}")
print("Forma pesos:", pesos.shape)

# 2. RECONSTRUIR VARIABLES DIRECCIONALES
pwd = np.deg2rad(datos["PWD [ N]"].to_numpy())
mwd = np.deg2rad(datos["MWD [ N]"].to_numpy())
winddir = np.deg2rad(datos["winddir"].to_numpy())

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
    np.sin(winddir),
    np.cos(winddir)
]).astype(np.float64)

VARIABLES = [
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

# 3. ESTANDARIZAR CON LOS MISMOS PARÁMETROS DEL CÓDIGO 20
params = parametros.set_index("variable")

media = params.loc[VARIABLES, "media"].to_numpy()
desviacion = params.loc[VARIABLES, "desviacion"].to_numpy()

X_std = (X - media) / desviacion

# 4. OBTENER PROTOTIPO GANADOR DE CADA REGISTRO
pesos_planos = pesos.reshape(49, 12)

indices_nodo = datos["SOM_nodo"].to_numpy(dtype=int) - 1
prototipo_bmu = pesos_planos[indices_nodo]

# 5. DIFERENCIA CUADRÁTICA
diferencia2 = (X_std - prototipo_bmu) ** 2

# 6. AGRUPAR POR VARIABLE FÍSICA
contribuciones = {
    "Hm0": diferencia2[:, 0],
    "Tpeak": diferencia2[:, 1],
    "Tz": diferencia2[:, 2],
    "Tm10": diferencia2[:, 3],
    "Tm01": diferencia2[:, 4],
    "windspeed": diferencia2[:, 5],
    "PWD": diferencia2[:, 6] + diferencia2[:, 7],
    "MWD": diferencia2[:, 8] + diferencia2[:, 9],
    "winddir": diferencia2[:, 10] + diferencia2[:, 11]
}

promedios = {
    variable: valores.mean()
    for variable, valores in contribuciones.items()
}

total = sum(promedios.values())

resultado = pd.DataFrame({
    "Variable": promedios.keys(),
    "Contribucion_media": promedios.values()
})

resultado["Porcentaje_distancia"] = (
    resultado["Contribucion_media"] / total * 100
)

resultado = resultado.sort_values(
    "Porcentaje_distancia",
    ascending=False
).reset_index(drop=True)

# 7. MOSTRAR RESULTADOS
print("\nCONTRIBUCIÓN MEDIA A LA DISTANCIA")

print(
    resultado.to_string(
        index=False,
        formatters={
            "Contribucion_media": "{:.6f}".format,
            "Porcentaje_distancia": "{:.2f}%".format
        }
    )
)

print(
    "\nSuma porcentajes:",
    resultado["Porcentaje_distancia"].sum()
)

# 8. PROMEDIOS POR TIPO
escalares = ["Hm0", "Tpeak", "Tz", "Tm10", "Tm01", "windspeed"]
direccionales = ["PWD", "MWD", "winddir"]

media_escalar = resultado[
    resultado["Variable"].isin(escalares)
]["Porcentaje_distancia"].mean()

media_direccional = resultado[
    resultado["Variable"].isin(direccionales)
]["Porcentaje_distancia"].mean()

print(f"\nContribución promedio variable escalar: {media_escalar:.2f}%")
print(f"Contribución promedio variable direccional: {media_direccional:.2f}%")

# 9. GUARDAR
resultado.to_csv(
    CARPETA / "22_contribucion_variables_SOM.csv",
    index=False,
    encoding="utf-8-sig"
)

with open(
    CARPETA / "22_resumen_contribucion.txt",
    "w",
    encoding="utf-8"
) as archivo:

    archivo.write("CONTRIBUCIÓN DE VARIABLES A LA DISTANCIA SOM\n\n")
    archivo.write(resultado.to_string(index=False))

    archivo.write(
        f"\n\nContribución promedio escalar: "
        f"{media_escalar:.4f}%"
    )

    archivo.write(
        f"\nContribución promedio direccional: "
        f"{media_direccional:.4f}%"
    )

print("\nARCHIVOS GENERADOS:")
print(CARPETA / "22_contribucion_variables_SOM.csv")
print(CARPETA / "22_resumen_contribucion.txt")

print("\nCÓDIGO 22 FINALIZADO")