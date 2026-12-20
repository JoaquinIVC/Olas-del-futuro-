"""Codigo 33: cambios de frecuencia del SOM global, sin PCA ni entrenamiento.

Ejecutar con Python desde cualquier carpeta. Los productos se guardan en
 data/processed/som/33_cambio_climatico/. Para regenerar SOLO esos productos,
 usar --sobrescribir. Las entradas y los productos 27-32 nunca se modifican.
"""
from pathlib import Path
import argparse
import hashlib
import re

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm

BASE = Path(__file__).resolve().parent.parent
CARPETA = BASE / "data" / "processed" / "som"
SALIDA = CARPETA / "33_cambio_climatico"
MODELOS = ["Access1.0", "CMCC-CM", "EC-EARTH", "MIROC5", "MRI-CGCM3"]
ESCENARIOS = ["Historical", "Mid RCP8.5", "End RCP8.5"]
NODOS = np.arange(1, 101)
# Solo tolerancia numerica en puntos porcentuales; no umbral fisico.
TOL = 1e-12


def exigir(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)


def huella(ruta):
    h = hashlib.sha256()
    with ruta.open("rb") as archivo:
        for bloque in iter(lambda: archivo.read(1024 * 1024), b""):
            h.update(bloque)
    return h.hexdigest()


def panel(ax, valores, titulo, cmap, vmin=None, vmax=None, norm=None):
    """Misma orientacion de 30/32: nodo = fila*10 + columna + 1."""
    matriz = np.asarray(valores).reshape(10, 10)
    im = ax.imshow(matriz, origin="upper", cmap=cmap,
                   vmin=vmin, vmax=vmax, norm=norm)
    for fila in range(10):
        for columna in range(10):
            rgba = im.cmap(im.norm(matriz[fila, columna]))
            luz = np.dot(rgba[:3], [0.2126, 0.7152, 0.0722])
            ax.text(columna, fila, str(fila * 10 + columna + 1),
                    ha="center", va="center", fontsize=7,
                    color="black" if luz > 0.5 else "white")
    ax.set(title=titulo, xlabel="Columna SOM", ylabel="Fila SOM",
           xticks=range(10), yticks=range(10))
    return im


def guardar(fig, nombre):
    fig.savefig(SALIDA / nombre, dpi=220)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sobrescribir", action="store_true",
                        help="Regenerar unicamente los productos del codigo 33")
    args = parser.parse_args()
    exigir(args.sobrescribir or not (SALIDA.exists() and list(SALIDA.glob("33_*"))),
           "Ya hay resultados 33. Revisarlos antes de usar --sobrescribir.")
    entrada = CARPETA / "30_asignacion_SOM_definitivo.csv"
    columnas = ["fecha", "modelo", "escenario", "SOM_nodo", "SOM_fila", "SOM_columna"]
    datos = pd.read_csv(entrada, usecols=columnas, parse_dates=["fecha"])
    exigir(len(datos) == 876551, "Numero inesperado de registros validos.")
    exigir(not datos.isna().any().any(), "Hay valores nulos en las asignaciones.")
    exigir(set(datos.modelo) == set(MODELOS), "Modelos inesperados.")
    exigir(set(datos.escenario) == set(ESCENARIOS), "Escenarios inesperados.")
    exigir(set(datos.SOM_nodo) == set(NODOS), "Nodos distintos de 1-100.")
    exigir(datos.SOM_fila.isin(range(10)).all() and
           datos.SOM_columna.isin(range(10)).all(), "Coordenadas fuera de la malla.")
    exigir((datos.SOM_nodo == datos.SOM_fila * 10 + datos.SOM_columna + 1).all(),
           "La numeracion no corresponde a la orientacion de los mapas existentes.")
    exigir(not datos.duplicated(["modelo", "escenario", "fecha"]).any(),
           "Registros temporales duplicados.")
    for escenario, (inicio, fin) in zip(ESCENARIOS, [(1985, 2004), (2026, 2045), (2081, 2100)]):
        anios = datos.loc[datos.escenario == escenario, "fecha"].dt.year
        exigir(anios.between(inicio, fin).all(), "Fechas fuera del periodo esperado.")

    # Denominador propio por modelo/escenario; nodos ausentes reciben frecuencia 0.
    indice = pd.MultiIndex.from_product([MODELOS, ESCENARIOS, NODOS], names=["modelo", "escenario", "SOM_nodo"])
    frecuencia = datos.groupby(indice.names).size().reindex(indice, fill_value=0).rename("N_registros").reset_index()
    frecuencia["N_total"] = frecuencia.groupby(["modelo", "escenario"]).N_registros.transform("sum")
    exigir((frecuencia.N_total > 0).all(), "Falta una combinacion modelo/escenario.")
    frecuencia["Porcentaje"] = 100 * frecuencia.N_registros / frecuencia.N_total
    exigir(np.allclose(frecuencia.groupby(["modelo", "escenario"]).Porcentaje.sum(), 100, rtol=0, atol=1e-10), "Las frecuencias no suman 100%.")
    tabla = frecuencia.pivot(index=["modelo", "SOM_nodo"], columns="escenario", values="Porcentaje")
    partes = []
    for escenario in ESCENARIOS[1:]:
        parte = tabla[["Historical", escenario]].reset_index()
        parte = parte.rename(columns={"Historical": "Frecuencia_Historical_pct", escenario: "Frecuencia_futura_pct"})
        parte["escenario"] = escenario
        parte["Delta_pp"] = parte.Frecuencia_futura_pct - parte.Frecuencia_Historical_pct
        partes.append(parte)
    cambios = pd.concat(partes, ignore_index=True)
    exigir(np.allclose(cambios.groupby(["modelo", "escenario"]).Delta_pp.sum(), 0, rtol=0, atol=1e-10), "Los cambios no conservan la suma de frecuencias.")

    grupo = cambios.groupby(["escenario", "SOM_nodo"], sort=False)
    ensamble = grupo.Delta_pp.agg(N_modelos="count", Delta_media_pp="mean", Delta_mediana_pp="median", Desviacion_modelos_pp="std", Delta_min_pp="min", Delta_max_pp="max").reset_index()
    exigir((ensamble.N_modelos == 5).all(), "Ensamble incompleto.")
    cambios["aumento"] = (cambios.Delta_pp > TOL).astype(int)
    cambios["disminucion"] = (cambios.Delta_pp < -TOL).astype(int)
    cambios["sin_cambio"] = (cambios.Delta_pp.abs() <= TOL).astype(int)
    acuerdo = cambios.groupby(["escenario", "SOM_nodo"], sort=False)[["aumento", "disminucion", "sin_cambio"]].sum().reset_index().rename(columns={"aumento": "N_aumento", "disminucion": "N_disminucion", "sin_cambio": "N_sin_cambio"})
    acuerdo = acuerdo.merge(ensamble[["escenario", "SOM_nodo", "Delta_media_pp"]], on=["escenario", "SOM_nodo"], validate="one_to_one")
    acuerdo["N_mismo_signo_ensamble"] = np.where(acuerdo.Delta_media_pp > TOL, acuerdo.N_aumento, np.where(acuerdo.Delta_media_pp < -TOL, acuerdo.N_disminucion, acuerdo.N_sin_cambio))
    acuerdo["Acuerdo_signo_ensamble_pct"] = 100 * acuerdo.N_mismo_signo_ensamble / 5
    exigir((acuerdo[["N_aumento", "N_disminucion", "N_sin_cambio"]].sum(axis=1) == 5).all(), "Conteos de acuerdo inconsistentes.")
    cambios = cambios.drop(columns=["aumento", "disminucion", "sin_cambio"])

    # Contraste con productos validados: detenerse si aparece una discrepancia.
    referencia = pd.read_csv(CARPETA / "31_frecuencia_modelo_escenario.csv")
    comparacion = frecuencia.merge(referencia, on=["modelo", "escenario", "SOM_nodo"], suffixes=("_33", "_31"), validate="one_to_one", how="outer")
    exigir(len(comparacion) == 1500 and np.allclose(comparacion.Porcentaje_33, comparacion.Porcentaje_31, rtol=0, atol=1e-10), "Diferencia con frecuencias del codigo 31.")
    exigir((comparacion.N_registros_33 == comparacion.N_registros_31).all(), "Diferencia en conteos del codigo 31.")
    previo = pd.read_csv(CARPETA / "30_cambios_por_modelo.csv").set_index(["modelo", "SOM_nodo"])
    previo_ens = pd.read_csv(CARPETA / "31_cambio_frecuencia_ensamble.csv").set_index("SOM_nodo")
    for escenario, corto in zip(ESCENARIOS[1:], ["Mid", "End"]):
        actual = cambios[cambios.escenario == escenario].set_index(["modelo", "SOM_nodo"])
        exigir(np.allclose(actual.Delta_pp, previo.loc[actual.index, f"Delta_{corto}_vs_Historical"], rtol=0, atol=1e-10), "Diferencia con cambios del codigo 30.")
        actual_ens = ensamble[ensamble.escenario == escenario].set_index("SOM_nodo")
        exigir(np.allclose(actual_ens.Delta_media_pp, previo_ens.loc[actual_ens.index, f"Delta_{corto}_vs_Historical"], rtol=0, atol=1e-10), "Diferencia con ensamble del codigo 31.")

    SALIDA.mkdir(parents=True, exist_ok=True)
    for nombre, frame in [("frecuencia_modelo_escenario", frecuencia), ("cambios_por_modelo", cambios), ("ensemble_cambios", ensamble), ("acuerdo_multimodelo", acuerdo)]:
        frame.to_csv(SALIDA / f"33_{nombre}.csv", index=False, encoding="utf-8-sig")

    max_freq = frecuencia.Porcentaje.max()
    max_delta = max(cambios.Delta_pp.abs().max(), TOL)
    for modelo in MODELOS:
        slug = re.sub(r"[^A-Za-z0-9_-]", "_", modelo)
        fig, axes = plt.subplots(1, 3, figsize=(17, 5.5), layout="constrained")
        for ax, escenario in zip(axes, ESCENARIOS):
            valores = frecuencia[(frecuencia.modelo == modelo) & (frecuencia.escenario == escenario)].set_index("SOM_nodo").loc[NODOS, "Porcentaje"]
            im = panel(ax, valores, escenario, "YlGnBu", 0, max_freq)
        fig.colorbar(im, ax=axes, shrink=0.8, label="Frecuencia [% de registros del modelo/escenario]")
        fig.suptitle(f"{modelo} | SOM global 10 x 10 | Numeros: nodos")
        guardar(fig, f"33_frecuencias_{slug}.png")
        fig, axes = plt.subplots(1, 2, figsize=(12, 5.7), layout="constrained")
        for ax, escenario in zip(axes, ESCENARIOS[1:]):
            valores = cambios[(cambios.modelo == modelo) & (cambios.escenario == escenario)].set_index("SOM_nodo").loc[NODOS, "Delta_pp"]
            im = panel(ax, valores, f"{escenario} - Historical", "RdBu_r", -max_delta, max_delta)
        fig.colorbar(im, ax=axes, shrink=0.8, label="Cambio de frecuencia [puntos porcentuales]")
        fig.suptitle(f"{modelo} | Escala comun a los cinco modelos | Numeros: nodos")
        guardar(fig, f"33_cambios_{slug}.png")

    limite = max(ensamble.Delta_media_pp.abs().max(), TOL)
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.7), layout="constrained")
    for ax, escenario in zip(axes, ESCENARIOS[1:]):
        sub = ensamble[ensamble.escenario == escenario].set_index("SOM_nodo").loc[NODOS]
        im = panel(ax, sub.Delta_media_pp, f"{escenario} - Historical", "RdBu_r", -limite, limite)
    fig.colorbar(im, ax=axes, shrink=0.8, label="Cambio medio de los cinco modelos [pp]")
    fig.suptitle("Ensamble: igual peso por modelo | Numeros: nodos")
    guardar(fig, "33_ensemble_cambio_climatico.png")
    cmap = plt.get_cmap("YlGnBu", 6)
    norma = BoundaryNorm(np.arange(-0.5, 6, 1), cmap.N)
    for escenario, corto in zip(ESCENARIOS[1:], ["Mid", "End"]):
        sub = acuerdo[acuerdo.escenario == escenario].set_index("SOM_nodo").loc[NODOS]
        fig, axes = plt.subplots(1, 3, figsize=(17, 5.5), layout="constrained")
        for ax, columna, titulo in zip(axes, ["N_aumento", "N_disminucion", "N_mismo_signo_ensamble"], ["Modelos con aumento", "Modelos con disminucion", "Modelos con el signo del ensamble"]):
            im = panel(ax, sub[columna], titulo, cmap, norm=norma)
        fig.colorbar(im, ax=axes, shrink=0.8, ticks=range(6), label="Numero de modelos (de 5)")
        fig.suptitle(f"{escenario} - Historical | Acuerdo de signo, no significancia estadistica | Numeros: nodos")
        guardar(fig, f"33_acuerdo_multimodelo_{corto}.png")

    resumen = ["CODIGO 33 - CAMBIO CLIMATICO DEL SOM GLOBAL", "",
               f"Entrada: {entrada.relative_to(BASE)}", f"SHA256 entrada: {huella(entrada)}",
               f"SHA256 script: {huella(Path(__file__))}", "Registros validos: 876551; cinco modelos; tres escenarios; nodos 1-100.",
               "No se recalcula PCA, SOM, BMU ni prototipos. No se interpolan faltantes.",
               "Frecuencia = 100 * N_nodo / N_validos del modelo/escenario.",
               "Cambio = futuro - Historical, en puntos porcentuales (pp).",
               "Ensamble = media aritmetica de los cinco cambios; no frecuencia pooled.",
               "Dispersion = desviacion estandar muestral (ddof=1), minimo y maximo entre modelos; no intervalo de confianza.",
               f"Acuerdo: conteo de signos con tolerancia numerica {TOL} pp; no umbral fisico ni prueba de significancia.",
               "Los modelos no se presuponen estadisticamente independientes.",
               "Frecuencias suman 100%; cambios suman 0 pp; conteos de acuerdo suman 5.",
               "Contrastes con frecuencias 31, cambios 30 y ensamble 31: OK (atol=1e-10 pp).",
               "Mapas: origen superior, fila/columna 0-9; nodo = fila*10 + columna + 1.",
               "Escalas comunes entre los 15 mapas de frecuencia y entre los 10 mapas de cambios por modelo.",
               "Los dos mapas del ensamble comparten una escala propia; consultar sus barras.", "",
               "REGISTROS POR MODELO/ESCENARIO", frecuencia.groupby(["modelo", "escenario"]).N_registros.sum().to_string()]
    conjunto = ensamble.merge(acuerdo.drop(columns="Delta_media_pp"), on=["escenario", "SOM_nodo"], validate="one_to_one")
    for escenario in ESCENARIOS[1:]:
        sub = conjunto[conjunto.escenario == escenario]
        resumen += ["", escenario, f"Nodos con acuerdo 5/5 en el signo del ensamble: {(sub.N_mismo_signo_ensamble == 5).sum()}",
                    f"Nodos con acuerdo al menos 4/5: {(sub.N_mismo_signo_ensamble >= 4).sum()}"]
        campos = ["SOM_nodo", "Delta_media_pp", "Desviacion_modelos_pp", "Delta_min_pp", "Delta_max_pp", "N_aumento", "N_disminucion", "N_sin_cambio"]
        resumen += ["Mayores aumentos:", sub.nlargest(5, "Delta_media_pp")[campos].to_string(index=False),
                    "Mayores disminuciones:", sub.nsmallest(5, "Delta_media_pp")[campos].to_string(index=False)]
    resumen += ["", "Interpretacion: redistribucion de frecuencia entre estados multivariados fijos.",
                "Frecuencia no equivale a intensidad ni persistencia. No se asignan etiquetas de tormenta/swell/marejada."]
    texto = "\n".join(resumen) + "\n"
    (SALIDA / "33_resumen_resultados.txt").write_text(texto, encoding="utf-8")
    print(texto)
    print(f"Productos guardados en: {SALIDA}")


if __name__ == "__main__":
    main()
