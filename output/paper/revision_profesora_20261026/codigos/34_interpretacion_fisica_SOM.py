"""Cruce descriptivo de prototipos 30 y cambios 33; no entrena ni reasigna SOM."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parent.parent
SOM = BASE / "data" / "processed" / "som"
SALIDA = SOM / "34"
ESCENARIOS = ["Mid RCP8.5", "End RCP8.5"]
MODELOS = ["Access1.0", "CMCC-CM", "EC-EARTH", "MIROC5", "MRI-CGCM3"]
TOL = 1e-12


def exigir(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)


def signo(valores):
    return np.where(np.abs(valores) <= TOL, 0, np.sign(valores)).astype(int)


def tabla_md(df):
    """Markdown sin dependencia opcional tabulate."""
    encabezado = "| " + " | ".join(map(str, df.columns)) + " |"
    separador = "| " + " | ".join(["---"] * len(df.columns)) + " |"
    filas = []
    for fila in df.itertuples(index=False, name=None):
        valores = [f"{x:.3f}" if isinstance(x, (float, np.floating)) else str(x) for x in fila]
        filas.append("| " + " | ".join(valores) + " |")
    return "\n".join([encabezado, separador, *filas])


def main():
    exigir(not SALIDA.exists() or not list(SALIDA.iterdir()),
           "La carpeta 34 ya contiene productos: revisarlos antes de regenerar.")
    entradas = {
        "prototipos": SOM / "30" / "30_prototipos_SOM_definitivo.csv",
        "ensamble": SOM / "33" / "33_ensemble_cambios.csv",
        "acuerdo": SOM / "33" / "33_acuerdo_multimodelo.csv",
        "frecuencias": SOM / "33" / "33_frecuencia_modelo_escenario.csv",
        "cambios": SOM / "33" / "33_cambios_por_modelo.csv",
    }
    datos = {k: pd.read_csv(p) for k, p in entradas.items()}
    proto, ens, acuerdo, frec, cambios = [datos[k] for k in entradas]
    exigir(len(proto) == 100 and set(proto.SOM_nodo) == set(range(1, 101)), "Prototipos incompletos.")
    exigir(len(ens) == len(acuerdo) == 200 and len(cambios) == 1000 and len(frec) == 1500, "Tablas incompletas.")
    exigir(all(not d.isna().any().any() for d in datos.values()), "Entradas con valores faltantes.")
    exigir(set(cambios.modelo) == set(MODELOS), "Modelos inesperados.")
    exigir(set(ens.escenario) == set(acuerdo.escenario) == set(ESCENARIOS), "Escenarios inesperados.")
    claves = ["escenario", "SOM_nodo"]
    contraste = ens.merge(acuerdo, on=claves, validate="one_to_one", suffixes=("", "_acuerdo"))
    exigir(np.allclose(contraste.Delta_media_pp, contraste.Delta_media_pp_acuerdo, atol=TOL, rtol=0), "Ensamble y acuerdo difieren.")
    tabla = contraste.drop(columns="Delta_media_pp_acuerdo").merge(proto, on="SOM_nodo", validate="many_to_one")
    frecuencia_media = frec.groupby(claves).Porcentaje.agg(["mean", "count"]).reset_index()
    exigir((frecuencia_media['count'] == 5).all(), "Frecuencias sin cinco modelos.")
    frecuencia_media = frecuencia_media.pivot(index="SOM_nodo", columns="escenario", values="mean")
    frecuencia_media = frecuencia_media.rename(columns={"Historical": "Frecuencia_Historical_pct", "Mid RCP8.5": "Frecuencia_Mid_pct", "End RCP8.5": "Frecuencia_End_pct"})
    tabla = tabla.merge(frecuencia_media, on="SOM_nodo", validate="many_to_one")
    for escenario, corto in zip(ESCENARIOS, ["Mid", "End"]):
        sub = tabla[tabla.escenario == escenario]
        exigir(np.allclose(sub[f"Frecuencia_{corto}_pct"] - sub.Frecuencia_Historical_pct, sub.Delta_media_pp, atol=TOL, rtol=0), "Cambios y frecuencias incompatibles.")
    tabla["Descripcion_acuerdo"] = np.select(
        [tabla.N_mismo_signo_ensamble == 5, tabla.N_mismo_signo_ensamble == 4],
        ["5/5: unanimidad de signo", "4/5: un modelo discrepa"],
        default="3/5 o menos: concordancia limitada")
    # Verificar directamente los signos publicados por el codigo 33.
    signos = cambios.assign(N_aumento=(cambios.Delta_pp > TOL).astype(int),
                            N_disminucion=(cambios.Delta_pp < -TOL).astype(int),
                            N_sin_cambio=(cambios.Delta_pp.abs() <= TOL).astype(int))
    columnas_signo = ["N_aumento", "N_disminucion", "N_sin_cambio"]
    recomputado = signos.groupby(claves)[columnas_signo].sum().sort_index()
    exigir(recomputado.equals(acuerdo.set_index(claves)[columnas_signo].sort_index()), "Conteos de signo incompatibles.")

    # Comparacion entre ventanas; no constituye una tendencia temporal continua.
    comparacion = proto.copy()
    for escenario, corto in zip(ESCENARIOS, ["Mid", "End"]):
        sub = tabla[tabla.escenario == escenario][["SOM_nodo", "Delta_media_pp", "N_mismo_signo_ensamble", "Desviacion_modelos_pp"]]
        sub = sub.rename(columns={c: f"{c}_{corto}" for c in sub.columns if c != "SOM_nodo"})
        comparacion = comparacion.merge(sub, on="SOM_nodo", validate="one_to_one")
    comparacion["Mismo_signo_Mid_End"] = signo(comparacion.Delta_media_pp_Mid) == signo(comparacion.Delta_media_pp_End)
    comparacion["Mismo_signo_y_mayor_magnitud_End"] = comparacion.Mismo_signo_Mid_End & (comparacion.Delta_media_pp_End.abs() > comparacion.Delta_media_pp_Mid.abs() + TOL)
    comparacion["Cambio_acuerdo_End_menos_Mid"] = comparacion.N_mismo_signo_ensamble_End - comparacion.N_mismo_signo_ensamble_Mid
    comparacion["Delta_End_menos_Mid_pp"] = comparacion.Delta_media_pp_End - comparacion.Delta_media_pp_Mid

    # Seleccion reproducible y descriptiva; conservar tabla completa para evitar ocultar nodos.
    motivos = {}
    for escenario, corto in zip(ESCENARIOS, ["Mid", "End"]):
        sub = tabla[tabla.escenario == escenario]
        grupos = [(sub[sub.Delta_media_pp > TOL].nlargest(5, "Delta_media_pp"), "cinco mayores aumentos"),
                  (sub[sub.Delta_media_pp < -TOL].nsmallest(5, "Delta_media_pp"), "cinco mayores disminuciones"),
                  (sub[sub.N_mismo_signo_ensamble <= 3].assign(magnitud=lambda d: d.Delta_media_pp.abs()).nlargest(3, "magnitud"), "tres mayores magnitudes con acuerdo <=3/5")]
        for frame, criterio in grupos:
            for nodo in frame.SOM_nodo:
                motivos.setdefault(int(nodo), []).append(f"{corto}: {criterio}")
    seleccion = comparacion[comparacion.SOM_nodo.isin(motivos)].copy()
    seleccion["Motivo_seleccion"] = seleccion.SOM_nodo.map(lambda n: "; ".join(motivos[n]))

    SALIDA.mkdir(parents=True, exist_ok=True)
    for nombre, frame in [("tabla_fisica_cambios", tabla), ("comparacion_Mid_End", comparacion), ("nodos_seleccionados", seleccion)]:
        frame.to_csv(SALIDA / f"34_{nombre}.csv", index=False, encoding="utf-8-sig")

    end = tabla[tabla.escenario == ESCENARIOS[1]].set_index("SOM_nodo")
    mid = tabla[tabla.escenario == ESCENARIOS[0]].set_index("SOM_nodo")
    top_end = list(end.nlargest(5, "Delta_media_pp").index) + list(end.nsmallest(5, "Delta_media_pp").index)
    contraste_mid = int(mid[mid.N_mismo_signo_ensamble <= 3].Delta_media_pp.abs().idxmax())
    contraste_end = int(end[end.N_mismo_signo_ensamble <= 3].Delta_media_pp.abs().idxmax())
    nodos_fig = list(dict.fromkeys(top_end + [contraste_mid, contraste_end]))
    fig, axes = plt.subplots(1, 2, figsize=(14, 8.5), sharex=True, sharey=True, layout="constrained")
    colores = plt.get_cmap("tab10").colors
    y = np.arange(len(nodos_fig))
    for ax, escenario, resumen in zip(axes, ESCENARIOS, [mid, end]):
        resumen = resumen.loc[nodos_fig]
        ax.hlines(y, resumen.Delta_min_pp, resumen.Delta_max_pp, color="0.65", linewidth=2, zorder=1)
        for i, modelo in enumerate(MODELOS):
            vals = cambios[(cambios.escenario == escenario) & (cambios.modelo == modelo)].set_index("SOM_nodo").loc[nodos_fig, "Delta_pp"]
            ax.scatter(vals, y + (i-2)*0.075, color=colores[i], s=30, label=modelo, zorder=3)
        ax.scatter(resumen.Delta_media_pp, y, color="black", marker="D", s=35, label="Media de cinco modelos", zorder=4)
        for pos, n in enumerate(resumen.N_mismo_signo_ensamble):
            ax.text(1.01, pos, f"{int(n)}/5", transform=ax.get_yaxis_transform(), va="center", fontsize=10)
        ax.axvline(0, color="0.3", linestyle="--", linewidth=1)
        ax.set(title=f"{escenario} - Historical", xlabel="Cambio de frecuencia [puntos porcentuales]", yticks=y, yticklabels=[f"Nodo {n}" for n in nodos_fig])
        ax.grid(axis="x", alpha=0.2)
        ax.set_axisbelow(True)
    axes[0].invert_yaxis()
    axes[1].tick_params(labelleft=True)
    fig.suptitle("Cambios por modelo y características del ensamble\nLínea gris: mínimo–máximo; fracción a la derecha: acuerdo con el signo de la media", fontsize=13)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=3, fontsize=10)
    fig.savefig(SALIDA / "34_cambios_nodos_seleccionados.png", dpi=220)
    plt.close(fig)

    # Texto de resultados reproducible: valores del SOM comun, no medias observadas por escenario.
    filas_clima = []
    for n in top_end:
        filas_clima.append({"Nodo": n, "Historical (%)": end.loc[n, "Frecuencia_Historical_pct"],
            "Mid (%)": end.loc[n, "Frecuencia_Mid_pct"], "End (%)": end.loc[n, "Frecuencia_End_pct"],
            "Delta Mid (pp)": mid.loc[n, "Delta_media_pp"], "Acuerdo Mid": f"{int(mid.loc[n, 'N_mismo_signo_ensamble'])}/5",
            "Delta End (pp)": end.loc[n, "Delta_media_pp"], "Acuerdo End": f"{int(end.loc[n, 'N_mismo_signo_ensamble'])}/5"})
    fisica = end.loc[top_end, ["Hm0 [m]", "Tpeak [s]", "Tm01 [s]", "PWD_grados", "MWD_grados", "windspeed", "winddir_grados"]].reset_index().rename(columns={"SOM_nodo": "Nodo"})
    def rango(nodos, columna, dec=2):
        vals=end.loc[nodos, columna]
        return f"{vals.min():.{dec}f}–{vals.max():.{dec}f}"
    def detalle(nodo, escenario):
        sub=cambios[(cambios.SOM_nodo==nodo)&(cambios.escenario==escenario)].set_index("modelo").loc[MODELOS]
        return "; ".join(f"{m}: {sub.loc[m, 'Delta_pp']:+.3f} pp" for m in MODELOS)
    texto = ["# Interpretación física de los cambios de frecuencia del SOM", "",
        "## Alcance y método", "",
        "Se cruzan los prototipos físicos del código 30 con las frecuencias, cambios y acuerdo del código 33 mediante SOM_nodo. El SOM global 10×10 se mantiene fijo. No se recalculan PCA, BMU ni prototipos.", "",
        "Historical: 1985–2004; Mid RCP8.5: 2026–2045; End RCP8.5: 2081–2100. Las frecuencias del ensamble son medias con igual peso para los cinco modelos. Los cambios se expresan en puntos porcentuales (pp).", "",
        "Los valores físicos son prototipos reconstruidos del SOM común, no medias observadas de los registros de cada escenario ni umbrales de eventos extremos. Tz y Tm10, junto con las otras variables físicas, se conservan en las tablas CSV completas.", "",
        "Se seleccionan cinco aumentos y cinco disminuciones principales por horizonte, más los tres cambios de mayor magnitud con acuerdo de tres modelos o menos. La unión se entrega en 34_nodos_seleccionados.csv; las tablas completas incluyen los 100 nodos. Esta selección es descriptiva y no constituye un criterio de significancia.", "",
        "## Resultados calculados: principales cambios en End y su comparación con Mid", "", tabla_md(pd.DataFrame(filas_clima)), "",
        "## Prototipos físicos de esos mismos nodos", "", tabla_md(fisica), "",
        "Las direcciones se conservan en grados según los archivos originales; no se interpreta procedencia o destino. La unidad de windspeed no está confirmada en el proyecto y se conserva la escala original (nota explícita del código 10). No se promedian ángulos linealmente.", "",
        "## Interpretación de los estados que ganan frecuencia", "",
        f"Los nodos 3, 4 y 5 aumentan en los cinco modelos en End. Sus prototipos tienen Hm0 de {rango([3,4,5], 'Hm0 [m]')} m, Tpeak de {rango([3,4,5], 'Tpeak [s]')} s y Tm01 de {rango([3,4,5], 'Tm01 [s]')} s. Sus ángulos MWD se sitúan entre {rango([3,4,5], 'MWD_grados',1)}° y winddir entre {rango([3,4,5], 'winddir_grados',1)}°. El aumento del nodo 5 ya es unánime en Mid.", "",
        f"Los nodos 61 y 71 también ganan frecuencia media, pero representan otra combinación: Hm0 de {rango([61,71], 'Hm0 [m]')} m, Tpeak de {rango([61,71], 'Tpeak [s]')} s, Tm01 de {rango([61,71], 'Tm01 [s]')} s y windspeed de {rango([61,71], 'windspeed')} en la escala original. Tienen períodos más cortos y windspeed más alto que los nodos 3–5. Por tanto, los aumentos no se concentran en un único tipo de período.", "",
        f"El nodo 71 presenta el mayor aumento medio en End ({end.loc[71, 'Delta_media_pp']:+.3f} pp), con acuerdo 4/5. Su rango entre modelos es [{end.loc[71, 'Delta_min_pp']:+.3f}, {end.loc[71, 'Delta_max_pp']:+.3f}] pp. Detalle: {detalle(71, ESCENARIOS[1])}. MIROC5 también discrepa en el nodo 61; el promedio no representa una respuesta idéntica de todos los modelos.", "",
        "## Interpretación de los estados que pierden frecuencia", "",
        f"Los nodos 100, 80, 99, 70 y 98 presentan las cinco mayores disminuciones medias en End, todas con acuerdo 5/5. Sus prototipos abarcan Hm0 de {rango([100,80,99,70,98], 'Hm0 [m]')} m y Tm01 de {rango([100,80,99,70,98], 'Tm01 [s]')} s. En este subconjunto, winddir se sitúa en {rango([100,80,99,70,98], 'winddir_grados',1)}° y MWD en {rango([100,80,99,70,98], 'MWD_grados',1)}°. Es una diferencia angular respecto de los principales aumentos, sin inferir procedencia ni una causa atmosférica.", "",
        f"El nodo 100 disminuye {end.loc[100, 'Delta_media_pp']:.3f} pp en End y {mid.loc[100, 'Delta_media_pp']:.3f} pp en Mid. Su prototipo tiene Hm0={end.loc[100, 'Hm0 [m]']:.2f} m y windspeed={end.loc[100, 'windspeed']:.2f}, el mayor valor de windspeed entre los 100 prototipos. Esto describe menor frecuencia de esa combinación multivariada; no demuestra una reducción de todos los episodios de viento intenso.", "",
        "Los intervalos de Hm0 de los principales aumentos y disminuciones se solapan. La altura por sí sola no permite explicar la redistribución: también cambian las frecuencias de combinaciones de períodos, ángulos y viento.", "",
        "## Comparación entre horizontes y discrepancias", "",
        f"De 100 nodos, {int(comparacion.Mismo_signo_Mid_End.sum())} mantienen el signo del cambio medio entre Mid y End. De ellos, {int(comparacion.Mismo_signo_y_mayor_magnitud_End.sum())} muestran mayor magnitud absoluta en End. Los otros {int((~comparacion.Mismo_signo_Mid_End).sum())} cambian de signo. Son comparaciones entre ventanas, no una tendencia temporal continua demostrada; algunos cambios son próximos a cero.", "",
        f"La unanimidad pasa de {int((mid.N_mismo_signo_ensamble==5).sum())} nodos en Mid a {int((end.N_mismo_signo_ensamble==5).sum())} en End; el acuerdo de al menos cuatro modelos pasa de {int((mid.N_mismo_signo_ensamble>=4).sum())} a {int((end.N_mismo_signo_ensamble>=4).sum())}. Este aumento agregado no implica que el acuerdo mejore en todos los nodos.", "",
        f"Como contraste, el nodo {contraste_mid} en Mid tiene cambio medio {mid.loc[contraste_mid,'Delta_media_pp']:+.3f} pp y acuerdo {int(mid.loc[contraste_mid,'N_mismo_signo_ensamble'])}/5. Detalle: {detalle(contraste_mid,ESCENARIOS[0])}. El nodo {contraste_end} en End cambia {end.loc[contraste_end,'Delta_media_pp']:+.3f} pp con acuerdo {int(end.loc[contraste_end,'N_mismo_signo_ensamble'])}/5. Ambos ilustran por qué debe acompañarse la media con los resultados por modelo.", "",
        "## Texto breve para incorporar al informe", "",
        "> La comparación de las frecuencias de los prototipos del SOM global muestra una redistribución de los estados meteo-oceanográficos proyectados bajo RCP8.5. Hacia finales de siglo, los nodos 3–5 aumentan su frecuencia en los cinco modelos, mientras que los nodos 61 y 71 aumentan en cuatro de ellos. Estos grupos representan combinaciones distintas de períodos y viento, por lo que no se identifica un único patrón de períodos asociado a todos los aumentos. Las mayores disminuciones corresponden a los nodos 100, 80, 99, 70 y 98, con coincidencia de signo en los cinco modelos. El solapamiento de las alturas de ola de los estados que ganan y pierden frecuencia indica que los resultados deben interpretarse en el espacio multivariado y no como un aumento o disminución uniforme del oleaje. La mayor concordancia agregada en End complementa la magnitud del cambio, aunque no constituye una prueba de significancia estadística.", "",
        "## Alcances pendientes", "",
        "El acuerdo de signo no supone independencia estadística de los modelos ni significancia; la dispersión entre modelos no es un intervalo de confianza. No se estimó incertidumbre por variabilidad interanual ni se atribuyó causalidad. No se asignan etiquetas de tormenta, swell o marejada. La persistencia y los extremos requieren análisis separados.", "",
        "El siguiente paso es contrastar la persistencia por modelo y escenario usando los productos existentes del código 31, manteniendo los mismos nodos. Después corresponde estudiar variación anual/mensual y confirmar metadatos de unidades y direcciones.", "",
        "![Cambios por modelo de nodos seleccionados](34_cambios_nodos_seleccionados.png)", ""]
    (SALIDA / "34_interpretacion_para_informe.md").write_text("\n".join(texto), encoding="utf-8")
    manifiesto = {"entradas_sha256": {str(p.relative_to(BASE)): hashlib.sha256(p.read_bytes()).hexdigest() for p in entradas.values()},
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "tolerancia_signo_pp": TOL, "filas": {"tabla_fisica_cambios": len(tabla), "comparacion_Mid_End": len(comparacion), "nodos_seleccionados": len(seleccion)},
        "validaciones": "Claves unicas, 100 nodos, 5 modelos, 2 contrastes, ausencia de nulos, frecuencias compatibles y conteos de signo contrastados con codigo 33."}
    (SALIDA / "34_trazabilidad.json").write_text(json.dumps(manifiesto, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(manifiesto['filas'], ensure_ascii=False))
    print('Mismo signo Mid-End:', int(comparacion.Mismo_signo_Mid_End.sum()))
    print('Mismo signo y mayor magnitud en End:', int(comparacion.Mismo_signo_y_mayor_magnitud_End.sum()))
    print('Productos:', SALIDA)


if __name__ == '__main__':
    main()
