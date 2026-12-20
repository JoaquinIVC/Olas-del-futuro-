import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# RUTAS
BASE = Path(__file__).resolve().parent.parent
CARPETA = BASE / "data" / "processed" / "som" / "19"

ARCHIVO_PROTOTIPOS = CARPETA.parent / "18" / "18_prototipos_SOM_global.csv"
ARCHIVO_CAMBIOS = CARPETA.parent / "18" / "18_cambio_frecuencia_escenarios.csv"

print("\nINTERPRETACIÓN DE CAMBIOS SOM")

# 1. CARGAR DATOS
prototipos = pd.read_csv(ARCHIVO_PROTOTIPOS)
cambios = pd.read_csv(ARCHIVO_CAMBIOS)

print(f"\nPrototipos: {len(prototipos)}")
print(f"Nodos con frecuencias: {len(cambios)}")

print("\nColumnas de frecuencias:")
print(cambios.columns.tolist())

# 2. UNIR PROTOTIPOS Y CAMBIOS
resultado = prototipos.merge(
    cambios,
    on="SOM_nodo",
    how="left"
)

print(f"\nNodos después de unir: {len(resultado)}")

# 3. IDENTIFICAR COLUMNAS DE CAMBIO
DELTA_MID = "Delta_Mid_vs_Historical"
DELTA_END = "Delta_End_vs_Historical"

# 4. MAYORES CAMBIOS HACIA MID
print("\n5 MAYORES AUMENTOS - MID VS HISTORICAL")

aumento_mid = resultado.sort_values(
    DELTA_MID,
    ascending=False
).head(5)

print(
    aumento_mid[
        [
            "SOM_nodo",
            "Hm0 [m]",
            "Tm01 [s]",
            "MWD_grados",
            "windspeed",
            "winddir_grados",
            DELTA_MID
        ]
    ].to_string(index=False)
)

print("\n5 MAYORES DISMINUCIONES - MID VS HISTORICAL")

disminucion_mid = resultado.sort_values(
    DELTA_MID
).head(5)

print(
    disminucion_mid[
        [
            "SOM_nodo",
            "Hm0 [m]",
            "Tm01 [s]",
            "MWD_grados",
            "windspeed",
            "winddir_grados",
            DELTA_MID
        ]
    ].to_string(index=False)
)

# 5. MAYORES CAMBIOS HACIA END
print("\n5 MAYORES AUMENTOS - END VS HISTORICAL")

aumento_end = resultado.sort_values(
    DELTA_END,
    ascending=False
).head(5)

print(
    aumento_end[
        [
            "SOM_nodo",
            "Hm0 [m]",
            "Tm01 [s]",
            "MWD_grados",
            "windspeed",
            "winddir_grados",
            DELTA_END
        ]
    ].to_string(index=False)
)

print("\n5 MAYORES DISMINUCIONES - END VS HISTORICAL")

disminucion_end = resultado.sort_values(
    DELTA_END
).head(5)

print(
    disminucion_end[
        [
            "SOM_nodo",
            "Hm0 [m]",
            "Tm01 [s]",
            "MWD_grados",
            "windspeed",
            "winddir_grados",
            DELTA_END
        ]
    ].to_string(index=False)
)

# 6. FUNCIÓN PARA MAPA DE CAMBIO
def mapa_delta(variable, titulo, archivo):

    matriz = (
        resultado
        .pivot(
            index="SOM_fila",
            columns="SOM_columna",
            values=variable
        )
        .sort_index()
        .sort_index(axis=1)
        .to_numpy()
    )

    limite = np.nanmax(np.abs(matriz))

    plt.figure(figsize=(8, 7))

    imagen = plt.imshow(
        matriz,
        vmin=-limite,
        vmax=limite
    )

    plt.colorbar(
        imagen,
        label="Cambio de frecuencia [puntos porcentuales]"
    )

    plt.title(titulo)
    plt.xlabel("Columna SOM")
    plt.ylabel("Fila SOM")

    for i in range(matriz.shape[0]):
        for j in range(matriz.shape[1]):
            plt.text(
                j,
                i,
                f"{matriz[i, j]:+.2f}",
                ha="center",
                va="center"
            )

    plt.tight_layout()
    plt.savefig(
        CARPETA / archivo,
        dpi=300
    )
    plt.close()

# 7. MAPAS DE CAMBIO
mapa_delta(
    DELTA_MID,
    "Cambio de frecuencia SOM - Mid vs Historical",
    "19_delta_Mid_vs_Historical.png"
)

mapa_delta(
    DELTA_END,
    "Cambio de frecuencia SOM - End vs Historical",
    "19_delta_End_vs_Historical.png"
)

# 8. MAPAS FÍSICOS DEL SOM GLOBAL
def mapa_fisico(variable, titulo, archivo):

    matriz = (
        resultado
        .pivot(
            index="SOM_fila",
            columns="SOM_columna",
            values=variable
        )
        .sort_index()
        .sort_index(axis=1)
        .to_numpy()
    )

    plt.figure(figsize=(8, 7))
    imagen = plt.imshow(matriz)
    plt.colorbar(imagen, label=variable)

    plt.title(titulo)
    plt.xlabel("Columna SOM")
    plt.ylabel("Fila SOM")

    for i in range(matriz.shape[0]):
        for j in range(matriz.shape[1]):
            plt.text(
                j,
                i,
                f"{matriz[i, j]:.2f}",
                ha="center",
                va="center"
            )

    plt.tight_layout()
    plt.savefig(
        CARPETA / archivo,
        dpi=300
    )
    plt.close()

mapa_fisico(
    "Hm0 [m]",
    "SOM global - Hm0",
    "19_global_Hm0.png"
)

mapa_fisico(
    "Tm01 [s]",
    "SOM global - Tm01",
    "19_global_Tm01.png"
)

mapa_fisico(
    "windspeed",
    "SOM global - Windspeed",
    "19_global_windspeed.png"
)

# 9. GUARDAR TABLA COMPLETA
resultado.to_csv(
    CARPETA / "19_cambios_con_prototipos.csv",
    index=False,
    encoding="utf-8-sig"
)

# 10. GUARDAR RESUMEN
with open(
    CARPETA / "19_resumen_cambios.txt",
    "w",
    encoding="utf-8"
) as archivo:

    archivo.write("CAMBIOS DE FRECUENCIA SOM\n\n")

    archivo.write("5 MAYORES AUMENTOS - MID\n")
    archivo.write(aumento_mid.to_string(index=False))

    archivo.write("\n\n5 MAYORES DISMINUCIONES - MID\n")
    archivo.write(disminucion_mid.to_string(index=False))

    archivo.write("\n\n5 MAYORES AUMENTOS - END\n")
    archivo.write(aumento_end.to_string(index=False))

    archivo.write("\n\n5 MAYORES DISMINUCIONES - END\n")
    archivo.write(disminucion_end.to_string(index=False))

print("\nARCHIVOS GENERADOS:")
print(CARPETA / "19_cambios_con_prototipos.csv")
print(CARPETA / "19_resumen_cambios.txt")
print(CARPETA / "19_delta_Mid_vs_Historical.png")
print(CARPETA / "19_delta_End_vs_Historical.png")
print(CARPETA / "19_global_Hm0.png")
print(CARPETA / "19_global_Tm01.png")
print(CARPETA / "19_global_windspeed.png")

print("\nCÓDIGO 19 FINALIZADO")