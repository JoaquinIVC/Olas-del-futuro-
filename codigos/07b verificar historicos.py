import pandas as pd
import numpy as np
from pathlib import Path
from itertools import combinations


# ============================================================
# CONFIGURACIÓN
# ============================================================

BASE = Path(__file__).resolve().parent

ARCHIVO = (
    BASE
    / "data"
    / "processed"
    / "valparaiso_maestro.parquet"
)


# ============================================================
# CARGAR DATOS
# ============================================================

print("=" * 80)
print("VERIFICACIÓN DE SERIES HISTÓRICAS")
print("=" * 80)

df = pd.read_parquet(
    ARCHIVO,
    columns=[
        "fecha",
        "modelo",
        "escenario",
        "Hm0 [m]"
    ]
)


# ============================================================
# FILTRAR HISTÓRICO
# ============================================================

hist = df[
    df["escenario"] == "Historical"
].copy()


modelos = sorted(
    hist["modelo"]
    .unique()
)


print("\nModelos encontrados:")

for modelo in modelos:
    print(f" - {modelo}")


# ============================================================
# CREAR TABLA FECHA × MODELO
# ============================================================

tabla = hist.pivot(
    index="fecha",
    columns="modelo",
    values="Hm0 [m]"
)


print("\nDimensiones tabla histórica:")
print(tabla.shape)


# ============================================================
# COMPARAR PARES DE MODELOS
# ============================================================

resultados = []


for modelo_a, modelo_b in combinations(
    modelos,
    2
):

    datos = tabla[
        [
            modelo_a,
            modelo_b
        ]
    ].dropna()


    diferencia = (
        datos[modelo_a]
        -
        datos[modelo_b]
    )


    mae = (
        np.abs(diferencia)
        .mean()
    )


    max_diff = (
        np.abs(diferencia)
        .max()
    )


    correlacion = (
        datos[modelo_a]
        .corr(
            datos[modelo_b]
        )
    )


    iguales = np.allclose(
        datos[modelo_a],
        datos[modelo_b],
        rtol=1e-10,
        atol=1e-10
    )


    resultados.append(
        {
            "Modelo_A": modelo_a,
            "Modelo_B": modelo_b,
            "N_comun": len(datos),
            "MAE_m": mae,
            "Diferencia_max_m": max_diff,
            "Correlacion": correlacion,
            "Series_iguales": iguales
        }
    )


resultados = pd.DataFrame(
    resultados
)


# ============================================================
# MOSTRAR RESULTADOS
# ============================================================

print("\n" + "=" * 80)
print("COMPARACIÓN ENTRE SERIES HISTÓRICAS")
print("=" * 80)


print(
    resultados
    .to_string(index=False)
)


# ============================================================
# RESUMEN
# ============================================================

print("\n" + "=" * 80)
print("RESUMEN")
print("=" * 80)


print(
    "\nCantidad de pares comparados:",
    len(resultados)
)


print(
    "\nPares exactamente iguales:",
    resultados["Series_iguales"].sum()
)


print(
    "\nMAE mínimo:",
    resultados["MAE_m"].min()
)


print(
    "\nMAE máximo:",
    resultados["MAE_m"].max()
)


print(
    "\nCorrelación mínima:",
    resultados["Correlacion"].min()
)


print(
    "\nCorrelación máxima:",
    resultados["Correlacion"].max()
)


# ============================================================
# GUARDAR
# ============================================================

SALIDA = (
    BASE
    / "data"
    / "processed"
    / "objetivo1_hm0"
    / "07b_comparacion_series_historicas.csv"
)


resultados.to_csv(
    SALIDA,
    index=False
)


print("\nArchivo guardado:")
print(SALIDA.resolve())


print("\n" + "=" * 80)
print("VERIFICACIÓN FINALIZADA")
print("=" * 80)