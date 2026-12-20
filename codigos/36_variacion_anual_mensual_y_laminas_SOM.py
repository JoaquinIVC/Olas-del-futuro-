"""Variación anual/mensual y láminas del SOM global, sin recalcular PCA, SOM o BMU.

Entradas validadas: asignaciones y prototipos 30, frecuencias anuales 31,
frecuencias/cambios/acuerdo 33 y pesos de la malla 29. Salidas: som/36/.
"""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import patches

BASE = Path(__file__).resolve().parent.parent
SOM = BASE / "data" / "processed" / "som"
SALIDA = SOM / "36"
MODELOS = ["Access1.0", "CMCC-CM", "EC-EARTH", "MIROC5", "MRI-CGCM3"]
ESCENARIOS = ["Historical", "Mid RCP8.5", "End RCP8.5"]
ANIOS = {"Historical": range(1985, 2005), "Mid RCP8.5": range(2026, 2046),
         "End RCP8.5": range(2081, 2101)}
NODOS = [5, 71, 100]
AZUL = "#17365d"
COLORES = {"Historical": "#2864a0", "Mid RCP8.5": "#e6a23d",
           "End RCP8.5": "#ba4052"}


def exigir(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)


def huella(ruta):
    h = hashlib.sha256()
    with ruta.open("rb") as archivo:
        for bloque in iter(lambda: archivo.read(1024 * 1024), b""):
            h.update(bloque)
    return h.hexdigest()


def guardar(fig, nombre):
    fig.savefig(SALIDA / nombre, dpi=200, facecolor="white")
    plt.close(fig)


def mapa(ax, valores, titulo, cmap, vmin=None, vmax=None, etiquetas=False):
    matriz = np.asarray(valores).reshape(10, 10)
    im = ax.imshow(matriz, origin="upper", cmap=cmap, vmin=vmin, vmax=vmax)
    ax.set_title(titulo, color=AZUL, fontsize=12, fontweight="bold", pad=9)
    ax.set_xticks([])
    ax.set_yticks([])
    if etiquetas:
        for fila in range(10):
            for columna in range(10):
                ax.text(columna, fila, str(fila * 10 + columna + 1),
                        ha="center", va="center", fontsize=5.5, color="white"
                        if np.mean(im.cmap(im.norm(matriz[fila, columna]))[:3]) < .47
                        else "#142a43")
    return im


def calcular_u(pesos):
    exigir(pesos.shape[:2] == (10, 10), "Pesos de la malla incompatibles.")
    u = np.empty((10, 10))
    for fila in range(10):
        for columna in range(10):
            vecinos = [np.linalg.norm(pesos[fila, columna] - pesos[i, j])
                       for i in range(max(0, fila-1), min(10, fila+2))
                       for j in range(max(0, columna-1), min(10, columna+2))
                       if (i, j) != (fila, columna)]
            u[fila, columna] = np.mean(vecinos)
    return u


def resumen_anual(anual, frecuencia):
    claves = ["modelo", "escenario", "SOM_nodo"]
    exigir(len(anual) == 30000 and not anual.duplicated(claves + ["Ano"]).any(),
           "La tabla anual 31 debe contener 30.000 combinaciones únicas.")
    exigir(anual.groupby(["modelo", "escenario", "Ano"]).size().eq(100).all(),
           "Faltan nodos en algún año.")
    exigir(anual.groupby(["modelo", "escenario"]).Ano.nunique().eq(20).all(),
           "Se esperaban 20 años por modelo y escenario.")
    exigir(np.allclose(anual.Porcentaje, 100*anual.N_registros/anual.N_total),
           "Porcentajes anuales inconsistentes.")
    for escenario, anios in ANIOS.items():
        exigir(set(anual.loc[anual.escenario == escenario, "Ano"]) == set(anios),
               f"Años inesperados en {escenario}.")
    agrupado = anual.groupby(claves, sort=False).agg(
        media_anual_pct=("Porcentaje", "mean"),
        sd_interanual_pp=("Porcentaje", "std"),
        minimo_anual_pct=("Porcentaje", "min"),
        maximo_anual_pct=("Porcentaje", "max"),
        N_registros=("N_registros", "sum"),
        N_total=("N_total", "sum")).reset_index()
    agrupado["frecuencia_ventana_pct"] = 100*agrupado.N_registros/agrupado.N_total
    cotejo = agrupado.merge(frecuencia[claves+["N_registros", "N_total", "Porcentaje"]],
                            on=claves, validate="one_to_one", suffixes=("_36", "_33"))
    exigir(len(cotejo) == 1500 and
           (cotejo.N_registros_36 == cotejo.N_registros_33).all() and
           (cotejo.N_total_36 == cotejo.N_total_33).all() and
           np.allclose(cotejo.frecuencia_ventana_pct, cotejo.Porcentaje, atol=1e-10),
           "Los conteos anuales no reproducen la frecuencia validada del código 33.")
    return agrupado


def resumen_mensual(asignaciones, frecuencia):
    claves = ["modelo", "escenario", "SOM_nodo"]
    exigir(len(asignaciones) == 876551 and not asignaciones.isna().any().any(),
           "Asignaciones incompletas o de tamaño inesperado.")
    exigir(set(asignaciones.modelo) == set(MODELOS) and
           set(asignaciones.escenario) == set(ESCENARIOS) and
           set(asignaciones.SOM_nodo) == set(range(1, 101)),
           "Modelos, escenarios o nodos inesperados.")
    asignaciones["Ano"] = asignaciones.fecha.dt.year
    asignaciones["Mes"] = asignaciones.fecha.dt.month
    for escenario, anios in ANIOS.items():
        exigir(asignaciones.loc[asignaciones.escenario == escenario, "Ano"].isin(anios).all(),
               f"Fechas fuera de ventana: {escenario}.")
    base = ["modelo", "escenario", "Ano", "Mes"]
    denominadores = asignaciones.groupby(base).size().rename("N_total")
    exigir(len(denominadores) == 3600 and denominadores.gt(0).all(),
           "Faltan meses modelo/escenario/año.")
    conteos = asignaciones.groupby(base+["SOM_nodo"]).size().rename("N_registros")
    indice = pd.MultiIndex.from_tuples(
        [(modelo, escenario, anio, mes, nodo)
         for modelo in MODELOS for escenario in ESCENARIOS
         for anio in ANIOS[escenario] for mes in range(1, 13)
         for nodo in range(1, 101)], names=base+["SOM_nodo"])
    por_anio = conteos.reindex(indice, fill_value=0).reset_index()
    por_anio = por_anio.merge(denominadores.reset_index(), on=base, validate="many_to_one")
    por_anio["Porcentaje"] = 100*por_anio.N_registros/por_anio.N_total
    exigir(np.allclose(por_anio.groupby(base).Porcentaje.sum(), 100, atol=1e-10),
           "Los porcentajes mensuales no suman 100 %.")
    mensual = por_anio.groupby(["modelo", "escenario", "Mes", "SOM_nodo"], sort=False).agg(
        N_registros=("N_registros", "sum"), N_total=("N_total", "sum"),
        media_20_anios_pct=("Porcentaje", "mean"),
        sd_interanual_pp=("Porcentaje", "std"),
        minimo_anual_pct=("Porcentaje", "min"),
        maximo_anual_pct=("Porcentaje", "max")).reset_index()
    mensual["frecuencia_mensual_pct"] = 100*mensual.N_registros/mensual.N_total
    cotejo = mensual.groupby(claves)[["N_registros", "N_total"]].sum().reset_index().merge(
        frecuencia[claves+["N_registros", "N_total"]], on=claves,
        validate="one_to_one", suffixes=("_36", "_33"))
    exigir(len(mensual) == 18000 and len(cotejo) == 1500 and
           (cotejo.N_registros_36 == cotejo.N_registros_33).all() and
           (cotejo.N_total_36 == cotejo.N_total_33).all(),
           "La agregación mensual no reproduce el código 33.")
    return mensual


def cambios_mensuales(mensual):
    indice = ["modelo", "Mes", "SOM_nodo"]
    hist = mensual[mensual.escenario == "Historical"].set_index(indice)
    partes = []
    for escenario in ESCENARIOS[1:]:
        futuro = mensual[mensual.escenario == escenario].set_index(indice).loc[hist.index]
        tabla = pd.DataFrame({"Historical_pct": hist.frecuencia_mensual_pct,
                              "Futuro_pct": futuro.frecuencia_mensual_pct})
        tabla["Delta_pp"] = tabla.Futuro_pct-tabla.Historical_pct
        tabla["escenario"] = escenario
        partes.append(tabla.reset_index())
    cambios = pd.concat(partes, ignore_index=True)
    exigir(len(cambios) == 12000 and
           np.allclose(cambios.groupby(["modelo", "escenario", "Mes"]).Delta_pp.sum(),
                       0, atol=1e-10), "Cambios mensuales inconsistentes.")
    ensamble = cambios.groupby(["escenario", "Mes", "SOM_nodo"]).Delta_pp.agg(
        Delta_media_pp="mean", Desviacion_modelos_pp="std",
        Delta_min_pp="min", Delta_max_pp="max",
        N_aumento=lambda v: int((v > 1e-12).sum()),
        N_disminucion=lambda v: int((v < -1e-12).sum())).reset_index()
    exigir(len(ensamble) == 2400 and
           (ensamble.N_aumento+ensamble.N_disminucion).le(5).all(),
           "Acuerdo mensual incompleto.")
    return cambios, ensamble


def figura_anual(anual):
    fig, ejes = plt.subplots(3, 3, figsize=(15, 9), sharex=False)
    fig.subplots_adjust(left=.075, right=.98, top=.88, bottom=.12,
                        wspace=.16, hspace=.32)
    for i, nodo in enumerate(NODOS):
        for j, escenario in enumerate(ESCENARIOS):
            ax = ejes[i, j]
            sub = anual[(anual.SOM_nodo == nodo) & (anual.escenario == escenario)]
            for modelo in MODELOS:
                s = sub[sub.modelo == modelo].sort_values("Ano")
                ax.plot(s.Ano, s.Porcentaje, color=COLORES[escenario],
                        alpha=.26, lw=1)
            promedio = sub.groupby("Ano").Porcentaje.mean().sort_index()
            ax.plot(promedio.index, promedio, color=COLORES[escenario], lw=2.5)
            ax.set_title(f"Nodo {nodo} · {escenario}", fontsize=11, color=AZUL)
            ax.set_xlim(min(ANIOS[escenario]), max(ANIOS[escenario]))
            inicio, fin = min(ANIOS[escenario]), max(ANIOS[escenario])
            ax.set_xticks([inicio, inicio+5, inicio+10, inicio+15, fin])
            ax.set_ylabel("Frecuencia anual [%]" if j == 0 else "")
            ax.set_xlabel("Año" if i == 2 else "")
            ax.grid(alpha=.2)
        limite = max(ejes[i, j].get_ylim()[1] for j in range(3))
        for j in range(3):
            ejes[i, j].set_ylim(0, limite)
    fig.suptitle("Variación anual de tres estados SOM | líneas tenues: modelos; línea gruesa: media de 5 modelos",
                 fontsize=15, color=AZUL)
    fig.text(.5, .025, "Cada panel usa sus años calendario; las ventanas se comparan por distribución, no como una serie continua.",
             ha="center", fontsize=9, color="#566579")
    guardar(fig, "36_variacion_anual_nodos_5_71_100.png")


def figura_mensual(mensual):
    fig, ejes = plt.subplots(3, 1, figsize=(12, 9), sharex=True)
    fig.subplots_adjust(left=.09, right=.97, top=.9, bottom=.1, hspace=.22)
    for ax, nodo in zip(ejes, NODOS):
        for escenario in ESCENARIOS:
            s = mensual[(mensual.escenario == escenario) & (mensual.SOM_nodo == nodo)]
            pivote = s.pivot(index="Mes", columns="modelo", values="frecuencia_mensual_pct")
            ax.plot(pivote.index, pivote.mean(axis=1), marker="o", ms=3.5,
                    lw=2.2, color=COLORES[escenario], label=escenario)
            ax.fill_between(pivote.index, pivote.min(axis=1), pivote.max(axis=1),
                            color=COLORES[escenario], alpha=.10)
        ax.set_title(f"Nodo {nodo}", color=AZUL, loc="left", fontsize=12)
        ax.set_ylabel("Frecuencia mensual [%]")
        ax.set_ylim(bottom=0)
        ax.grid(alpha=.2)
    ejes[0].legend(ncol=3, loc="upper right", fontsize=9)
    ejes[-1].set_xticks(range(1, 13), ["Ene", "Feb", "Mar", "Abr", "May", "Jun",
                                         "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"])
    fig.suptitle("Ciclo mensual de ocupación | línea: media de modelos; banda: mínimo–máximo entre modelos",
                 fontsize=15, color=AZUL)
    fig.text(.5, .025, "Frecuencia de cada nodo dentro de cada mes y escenario; bandas descriptivas, no intervalos de confianza.",
             ha="center", fontsize=9, color="#566579")
    guardar(fig, "36_ciclo_mensual_nodos_5_71_100.png")


def figura_lamina_general(prototipos, frecuencia, ensamble33, acuerdo33, pesos, mensual):
    fig, ejes = plt.subplots(2, 3, figsize=(20, 11.25))
    fig.subplots_adjust(left=.06, right=.96, top=.68, bottom=.08,
                        wspace=.21, hspace=.36)
    fig.patch.set_facecolor("#f3f7fb")
    fig.text(.05, .965, "DEL DATO AL CAMBIO CLIMÁTICO", color=AZUL,
             fontsize=24, fontweight="bold", va="top")
    fig.text(.05, .919, "SOM global del oleaje y viento offshore de Valparaíso · resultados calculados",
             color="#4b6179", fontsize=12)
    pasos = [
        ("1 · Datos", "5 modelos · 3 escenarios\n876.551 registros válidos\n1 punto · paso de 3 h", "#dceaf8"),
        ("2 · Preparación", "9 variables físicas\n3 direcciones → sen/cos\nponderación 1/√2", "#def1e7"),
        ("3 · PCA", "12 dimensiones → 8 CP\n96,40 % de varianza\ndel espacio ponderado", "#fff0c9"),
        ("4 · SOM común", "Malla 10 × 10\n100 nodos ocupados\nQE 1,446 · TE 0,033", "#f8dfe4"),
        ("5 · Comparación", "BMU cada 3 h\nfrecuencia y persistencia\nacuerdo entre modelos", "#e9e2fa")]
    for k, (titulo, cuerpo, color) in enumerate(pasos):
        x = .05 + k*.188
        caja = patches.FancyBboxPatch((x, .739), .173, .145,
            boxstyle="round,pad=0.012,rounding_size=0.015",
            transform=fig.transFigure, facecolor=color, edgecolor="white")
        fig.add_artist(caja)
        fig.text(x+.012, .856, titulo, color=AZUL, fontsize=12, weight="bold")
        fig.text(x+.012, .826, cuerpo, color="#27435d", fontsize=10,
                 va="top", linespacing=1.5)
        if k < 4:
            fig.text(x+.176, .8, "→", fontsize=19, color="#4b738d", weight="bold")
    u = calcular_u(pesos)
    proto = prototipos.set_index("SOM_nodo").loc[range(1,101)]
    freq = frecuencia[frecuencia.escenario == "Historical"].groupby("SOM_nodo").Porcentaje.mean().loc[range(1,101)]
    delta = ensamble33[ensamble33.escenario == "End RCP8.5"].set_index("SOM_nodo").loc[range(1,101), "Delta_media_pp"]
    acuerdo = acuerdo33[acuerdo33.escenario == "End RCP8.5"].set_index("SOM_nodo").loc[range(1,101), "N_mismo_signo_ensamble"]
    paneles = [
        (u.ravel(), "Estructura · U-Matrix", "viridis", None, None, "Distancia vecinal"),
        (proto["Hm0 [m]"], "Estado físico · Hm0", "YlGnBu", None, None, "m, prototipo"),
        (freq, "Ocupación · Historical", "YlOrRd", 0, None, "% medio de 5 modelos"),
        (delta, "Cambio · End − Historical", "RdBu_r", -max(abs(delta)), max(abs(delta)), "puntos porcentuales"),
        (acuerdo, "Acuerdo con signo del cambio", "YlGnBu", 0, 5, "modelos de 5")]
    for ax, (datos, titulo, cmap, vmin, vmax, unidad) in zip(ejes.flat[:5], paneles):
        im = mapa(ax, datos, titulo, cmap, vmin, vmax)
        fig.colorbar(im, ax=ax, orientation="vertical", fraction=.048, pad=.025, label=unidad)
    ax = ejes.flat[5]
    for escenario in ESCENARIOS:
        s = mensual[(mensual.SOM_nodo == 71) & (mensual.escenario == escenario)]
        media = s.groupby("Mes").frecuencia_mensual_pct.mean()
        ax.plot(media.index, media, marker="o", ms=3, lw=2.2,
                color=COLORES[escenario], label=escenario)
    ax.set_title("Nuevo · ciclo mensual del nodo 71", color=AZUL,
                 fontsize=12, weight="bold", pad=9)
    ax.set(xlabel="Mes", ylabel="Frecuencia media [%]", xticks=range(1,13))
    ax.grid(alpha=.2)
    ax.legend(fontsize=8, loc="best")
    fig.text(.5, .035, "Las diferencias muestran redistribución entre estados; acuerdo de signo ≠ significancia estadística.",
             ha="center", fontsize=10, color="#4b6179")
    guardar(fig, "36_lamina_1_metodo_y_resultados.png")


def caja_texto(ax, titulo, cuerpo, color):
    ax.set_facecolor(color)
    for borde in ax.spines.values():
        borde.set_visible(False)
    ax.set_xticks([]); ax.set_yticks([])
    ax.text(.04, .95, titulo, transform=ax.transAxes, va="top",
            fontsize=14, fontweight="bold", color=AZUL)
    ax.text(.05, .82, cuerpo, transform=ax.transAxes, va="top",
            fontsize=11, color="#25415d", linespacing=1.65)


def figura_lamina_nodos(prototipos, asignaciones, frecuencia):
    proto = prototipos.set_index("SOM_nodo").loc[71]
    obs = asignaciones[(asignaciones.modelo == "Access1.0") &
                       (asignaciones.escenario == "Historical") &
                       (asignaciones.SOM_nodo == 71)].sort_values("fecha").iloc[0]
    fig = plt.figure(figsize=(20, 11.25), facecolor="#f3f7fb")
    fig.text(.04, .965, "¿QUÉ REPRESENTA UN NODO SOM?", fontsize=24,
             color=AZUL, weight="bold", va="top")
    fig.text(.04, .91, "Un nodo es un prototipo de estado meteo-oceanográfico; el punto offshore es la ubicación física de las observaciones.",
             fontsize=12, color="#4b6179")
    ax_malla = fig.add_axes([.04, .39, .32, .45], facecolor="#e1effb")
    for i in range(10):
        for j in range(10):
            nodo = i*10+j+1
            ax_malla.scatter(j, i, s=570, color="#f1a963" if nodo == 71 else "#8fbddd",
                             edgecolor="white", linewidth=1.2)
            ax_malla.text(j, i, str(nodo), ha="center", va="center",
                          fontsize=8, weight="bold" if nodo == 71 else "normal", color=AZUL)
    ax_malla.set_xlim(-.8, 9.8); ax_malla.set_ylim(9.8, -.8)
    ax_malla.set_aspect("equal"); ax_malla.set_xticks([]); ax_malla.set_yticks([])
    ax_malla.set_title("1 · Malla global 10 × 10", color=AZUL, weight="bold", fontsize=14)
    for borde in ax_malla.spines.values(): borde.set_visible(False)
    ax_proto = fig.add_axes([.38, .39, .27, .45])
    filas = [
        ("Hm0", f'{proto["Hm0 [m]"]:.2f} m'),
        ("Tpeak", f'{proto["Tpeak [s]"]:.2f} s'),
        ("Tz", f'{proto["Tz [s]"]:.2f} s'),
        ("Tm10", f'{proto["Tm10 [s]"]:.2f} s'),
        ("Tm01", f'{proto["Tm01 [s]"]:.2f} s'),
        ("PWD", f'{proto["PWD_grados"]:.0f}°'),
        ("MWD", f'{proto["MWD_grados"]:.0f}°'),
        ("windspeed", f'{proto["windspeed"]:.2f}'),
        ("winddir", f'{proto["winddir_grados"]:.0f}°')]
    ax_proto.axis("off")
    ax_proto.set_title("2 · Prototipo real del nodo 71", color=AZUL,
                       weight="bold", fontsize=14, pad=10)
    tabla = ax_proto.table(cellText=filas, colLabels=["Variable", "Valor"],
                           cellLoc="center", loc="center", bbox=[0, 0, 1, .94])
    tabla.auto_set_font_size(False); tabla.set_fontsize(10)
    for (i, j), celda in tabla.get_celld().items():
        celda.set_facecolor("#dbeaf8" if i == 0 else ("#f1f6fb" if i % 2 else "white"))
        celda.set_edgecolor("#ccdbea")
    ax_obs = fig.add_axes([.68, .39, .28, .45])
    fecha = obs.fecha.strftime("%d-%m-%Y %H:%M")
    caja_texto(ax_obs, "3 · Registro → BMU",
        f"Ejemplo observado:\n{fecha}\nAccess1.0 · Historical\n\n"
        f'Hm0 = {obs["Hm0 [m]"]:.2f} m\nTpeak = {obs["Tpeak [s]"]:.2f} s\n'
        f'windspeed = {obs["windspeed"]:.2f}\n\n'
        "Su BMU ya asignado es 71.\nCada registro de 3 h tiene su propio BMU.", "#fbe9e9")
    ax_vecinos = fig.add_axes([.04, .08, .32, .24])
    caja_texto(ax_vecinos, "4 · Vecindad de la malla",
               "Nodo 61: arriba   ·   nodo 72: derecha\nNodo 81: abajo\n"
               "El 71 está en la primera columna;\nno tiene vecino a la izquierda.", "#fff0d5")
    ax_freq = fig.add_axes([.38, .08, .27, .24], facecolor="#e2f2eb")
    vals = frecuencia[frecuencia.SOM_nodo == 71].groupby("escenario").Porcentaje.mean().reindex(ESCENARIOS)
    ax_freq.bar(["Historical", "Mid", "End"], vals, color=[COLORES[e] for e in ESCENARIOS])
    ax_freq.set_title("5 · Frecuencia del nodo 71", color=AZUL,
                      fontsize=14, weight="bold")
    ax_freq.set_ylabel("Media de 5 modelos [%]")
    ax_freq.set_ylim(0, max(vals)*1.26)
    for k, valor in enumerate(vals):
        ax_freq.text(k, valor, f"{valor:.2f}%", ha="center", va="bottom", fontsize=10)
    ax_freq.spines[["top", "right"]].set_visible(False)
    ax_cierre = fig.add_axes([.68, .08, .28, .24])
    caja_texto(ax_cierre, "6 · Lectura correcta",
               "Un punto físico → muchos estados temporales.\n"
               "Cada nodo conserva el mismo prototipo\n"
               "en Historical, Mid y End.\n"
               "Comparamos su frecuencia y persistencia,\n"
               "sin cambiar el significado del nodo.", "#e9e4f8")
    fig.text(.5, .025, "Valores del prototipo 30; ejemplo de asignación 30; frecuencias 33. Unidad de windspeed y convención direccional pendientes de verificar.",
             ha="center", fontsize=9, color="#566579")
    guardar(fig, "36_lamina_2_que_son_los_nodos.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sobrescribir", action="store_true",
                        help="Regenerar únicamente los productos del código 36")
    args = parser.parse_args()
    exigir(args.sobrescribir or not SALIDA.exists() or not list(SALIDA.iterdir()),
           "La carpeta 36 ya contiene productos; revisarlos antes de usar --sobrescribir.")
    rutas = {
        "anual": SOM / "31/31_frecuencia_anual_nodos.csv",
        "asignacion": SOM / "30/30_asignacion_SOM_definitivo.csv",
        "prototipos": SOM / "30/30_prototipos_SOM_definitivo.csv",
        "pesos": SOM / "29/29_pesos_SOM_10x10.npy",
        "frecuencia": SOM / "33/33_frecuencia_modelo_escenario.csv",
        "ensamble": SOM / "33/33_ensemble_cambios.csv",
        "acuerdo": SOM / "33/33_acuerdo_multimodelo.csv"}
    exigir(all(p.is_file() for p in rutas.values()), "Falta alguna entrada validada.")
    anual = pd.read_csv(rutas["anual"])
    frecuencia = pd.read_csv(rutas["frecuencia"])
    asignaciones = pd.read_csv(rutas["asignacion"], usecols=["fecha", "modelo", "escenario",
                    "SOM_nodo", "Hm0 [m]", "Tpeak [s]", "windspeed"], parse_dates=["fecha"])
    prototipos = pd.read_csv(rutas["prototipos"])
    ensamble33 = pd.read_csv(rutas["ensamble"])
    acuerdo33 = pd.read_csv(rutas["acuerdo"])
    pesos = np.load(rutas["pesos"])
    anual_res = resumen_anual(anual, frecuencia)
    mensual = resumen_mensual(asignaciones, frecuencia)
    cambios_mes, ensamble_mes = cambios_mensuales(mensual)
    SALIDA.mkdir(parents=True, exist_ok=True)
    anual_res.to_csv(SALIDA / "36_resumen_anual_modelo_nodo.csv", index=False, encoding="utf-8-sig")
    mensual.to_csv(SALIDA / "36_resumen_mensual_modelo_nodo.csv", index=False, encoding="utf-8-sig")
    cambios_mes.to_csv(SALIDA / "36_cambios_mensuales_por_modelo.csv", index=False, encoding="utf-8-sig")
    ensamble_mes.to_csv(SALIDA / "36_cambios_mensuales_ensamble.csv", index=False, encoding="utf-8-sig")
    figura_anual(anual)
    figura_mensual(mensual)
    figura_lamina_general(prototipos, frecuencia, ensamble33, acuerdo33, pesos, mensual)
    figura_lamina_nodos(prototipos, asignaciones, frecuencia)
    lineas = ["# Variación anual y mensual de estados SOM", "",
        "Se reutilizó el SOM global 10×10. No se recalculó PCA, entrenamiento, BMU ni prototipos.",
        "Frecuencia anual: 100 × registros del nodo / registros válidos del modelo y año (tabla 31).",
        "Frecuencia mensual: 100 × registros del nodo / registros válidos del modelo, año y mes.",
        "La climatología mensual combina los 20 años de cada ventana por mes calendario. La media anual simple y la frecuencia de ventana pueden diferir levemente por sus denominadores (años bisiestos y faltantes).",
        "La desviación entre años y el rango entre modelos son descriptivos; no son intervalos de confianza ni pruebas de significancia.",
        "",
        "## Nodos ilustrados", ""]
    for nodo in NODOS:
        lineas.append(f"### Nodo {nodo}")
        for escenario in ESCENARIOS:
            s = anual_res[(anual_res.SOM_nodo == nodo) & (anual_res.escenario == escenario)]
            v = s.frecuencia_ventana_pct.mean()
            sd = s.sd_interanual_pp.mean()
            lineas.append(f"- {escenario}: frecuencia media de modelos {v:.3f} %; desviación interanual media de los cinco modelos {sd:.3f} pp.")
        lineas.append("")
    lineas += ["## Contrastes mensuales destacados en End frente a Historical", ""]
    for nodo in NODOS:
        s = ensamble_mes[(ensamble_mes.escenario == "End RCP8.5") &
                         (ensamble_mes.SOM_nodo == nodo)]
        r = s.loc[s.Delta_media_pp.abs().idxmax()]
        lineas.append(f"- Nodo {nodo}, mes {int(r.Mes)}: cambio medio {r.Delta_media_pp:+.3f} pp; "
                      f"{int(r.N_aumento)} modelos aumentan y {int(r.N_disminucion)} disminuyen.")
    lineas.append("")
    lineas += ["Los cambios mensuales permiten observar estacionalidad de la redistribución; cada mes se compara con el mismo mes de Historical dentro de cada modelo. No deben sumarse directamente los cambios mensuales en pp para reproducir el cambio de ventana.",
        "La lámina del nodo 71 usa valores del prototipo real y un registro observado. No se asignan etiquetas automáticas como tormenta o marejada.", ""]
    (SALIDA / "36_interpretacion_anual_mensual.md").write_text("\n".join(lineas), encoding="utf-8")
    trazabilidad = {"entradas_sha256": {str(p.relative_to(BASE)): huella(p) for p in rutas.values()},
        "script_sha256": huella(Path(__file__)), "registros": len(asignaciones),
        "filas_anuales": len(anual), "filas_resumen_mensual": len(mensual),
        "faltantes_hm0_excluidos_previamente": 9,
        "nota": "Variabilidad descriptiva; sin inferencia de significancia."}
    (SALIDA / "36_trazabilidad.json").write_text(json.dumps(trazabilidad, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Código 36 completo:", SALIDA)
    print("Registros:", len(asignaciones), "| años:", anual.groupby(["modelo", "escenario"]).Ano.nunique().unique())
    print("Filas de resumen anual/mensual:", len(anual_res), len(mensual))


if __name__ == "__main__":
    main()
