import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# RUTAS
BASE = Path(__file__).resolve().parent.parent
ARCHIVO = BASE / "data" / "processed" / "database oleaje viento valparaiso.csv"
CARPETA = BASE / "data" / "processed" / "som" / "25"

VARIABLES_ESCALARES = [
    "Hm0 [m]",
    "Tpeak [s]",
    "Tz [s]",
    "Tm10 [s]",
    "Tm01 [s]",
    "windspeed"
]

print("\nANÁLISIS DE CORRELACIÓN DE VARIABLES SOM")

# 1. CARGAR BASE
df = pd.read_csv(ARCHIVO)

print(f"\nRegistros: {len(df):,}")

# 2. SELECCIONAR VARIABLES
datos = df[VARIABLES_ESCALARES].dropna()

print(f"Registros completos: {len(datos):,}")

# 3. MATRIZ DE CORRELACIÓN
correlacion = datos.corr(method="pearson")

print("\nMATRIZ DE CORRELACIÓN")
print(correlacion.round(3).to_string())

# 4. BUSCAR PARES FUERTEMENTE CORRELACIONADOS
pares = []

for i in range(len(VARIABLES_ESCALARES)):
    for j in range(i + 1, len(VARIABLES_ESCALARES)):

        variable1 = VARIABLES_ESCALARES[i]
        variable2 = VARIABLES_ESCALARES[j]

        r = correlacion.loc[
            variable1,
            variable2
        ]

        pares.append({
            "Variable_1": variable1,
            "Variable_2": variable2,
            "Correlacion": r,
            "Correlacion_abs": abs(r)
        })

pares = pd.DataFrame(pares).sort_values(
    "Correlacion_abs",
    ascending=False
)

print("\nPARES MÁS CORRELACIONADOS")

print(
    pares[
        ["Variable_1", "Variable_2", "Correlacion"]
    ].to_string(
        index=False,
        formatters={
            "Correlacion": "{:.4f}".format
        }
    )
)

# 5. IDENTIFICAR CORRELACIONES ALTAS
altas = pares[
    pares["Correlacion_abs"] >= 0.80
]

print("\nCORRELACIONES |r| >= 0.80")

if len(altas) == 0:
    print("No se encontraron.")
else:
    print(
        altas[
            ["Variable_1", "Variable_2", "Correlacion"]
        ].to_string(
            index=False,
            formatters={
                "Correlacion": "{:.4f}".format
            }
        )
    )

# 6. MAPA DE CORRELACIÓN
plt.figure(figsize=(8, 7))

imagen = plt.imshow(
    correlacion,
    vmin=-1,
    vmax=1
)

plt.colorbar(
    imagen,
    label="Correlación de Pearson"
)

plt.xticks(
    range(len(VARIABLES_ESCALARES)),
    VARIABLES_ESCALARES,
    rotation=45,
    ha="right"
)

plt.yticks(
    range(len(VARIABLES_ESCALARES)),
    VARIABLES_ESCALARES
)

for i in range(len(VARIABLES_ESCALARES)):
    for j in range(len(VARIABLES_ESCALARES)):

        plt.text(
            j,
            i,
            f"{correlacion.iloc[i, j]:.2f}",
            ha="center",
            va="center"
        )

plt.title("Correlación entre variables escalares")
plt.tight_layout()

plt.savefig(
    CARPETA / "25_correlacion_variables.png",
    dpi=300
)

plt.close()

# 7. GUARDAR RESULTADOS
correlacion.to_csv(
    CARPETA / "25_matriz_correlacion.csv",
    encoding="utf-8-sig"
)

pares.to_csv(
    CARPETA / "25_pares_correlacion.csv",
    index=False,
    encoding="utf-8-sig"
)

with open(
    CARPETA / "25_resumen_correlacion.txt",
    "w",
    encoding="utf-8"
) as archivo:

    archivo.write("ANÁLISIS DE CORRELACIÓN\n\n")
    archivo.write("MATRIZ DE CORRELACIÓN\n\n")
    archivo.write(correlacion.round(4).to_string())

    archivo.write("\n\nPARES MÁS CORRELACIONADOS\n\n")

    archivo.write(
        pares[
            ["Variable_1", "Variable_2", "Correlacion"]
        ].to_string(index=False)
    )

    archivo.write("\n\nCORRELACIONES |r| >= 0.80\n\n")

    if len(altas) == 0:
        archivo.write("No se encontraron.")
    else:
        archivo.write(
            altas[
                ["Variable_1", "Variable_2", "Correlacion"]
            ].to_string(index=False)
        )

print("\nARCHIVOS GENERADOS:")
print(CARPETA / "25_matriz_correlacion.csv")
print(CARPETA / "25_pares_correlacion.csv")
print(CARPETA / "25_correlacion_variables.png")
print(CARPETA / "25_resumen_correlacion.txt")

print("\nCÓDIGO 25 FINALIZADO")