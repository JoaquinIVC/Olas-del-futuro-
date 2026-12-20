"""Sintesis entre mallas sin equiparar numeros de nodo distintos.

Reutiliza frecuencias del codigo 41 y resultados temporales del codigo 44.
Solo usa la referencia Historical comun para contrastes multimodelo por nodo.
No entrena SOM ni modifica productos anteriores.
"""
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
OUT = SOM / "45"
MODELS = ["Access1.0", "CMCC-CM", "EC-EARTH", "MIROC5", "MRI-CGCM3"]
SCENARIOS = ["Historical", "Mid RCP8.5", "End RCP8.5"]
FUTURES = SCENARIOS[1:]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def save(name, table):
    table.to_csv(OUT / f"45_{name}.csv", index=False, encoding="utf-8-sig")


def read(size, relative):
    path = SOM / relative.format(size=size)
    require(path.exists(), f"Falta entrada: {path}")
    return path, pd.read_csv(path)


def redistribution(size, changes):
    require(len(changes) == 10 * size * size, "Cambios por modelo incompletos.")
    require(np.allclose(changes.groupby(["modelo", "escenario"]).Delta_pp.sum(), 0,
                        atol=1e-10), "Los cambios no suman cero.")
    rows = []
    for (model, scenario), data in changes.groupby(["modelo", "escenario"]):
        rows.append({"malla": f"{size}x{size}", "modelo": model, "escenario": scenario,
                     # En puntos porcentuales: mitad de la suma absoluta de cambios.
                     "redistribucion_pp": .5 * data.Delta_pp.abs().sum(),
                     "N_nodos_aumento": int((data.Delta_pp > 1e-10).sum()),
                     "N_nodos_disminucion": int((data.Delta_pp < -1e-10).sum())})
    return pd.DataFrame(rows)


def persistence(size, summary):
    require(len(summary) == 15 * size * size, "Persistencia incompleta.")
    rows = (summary.groupby(["modelo", "escenario"], as_index=False)
            .agg(N_periodos=("N_periodos", "sum"),
                 N_registros=("registros_total", "sum")))
    require((rows.N_registros.sum() == 876551).all(), "Conteo de registros inesperado.")
    rows.insert(0, "malla", f"{size}x{size}")
    rows["horas_validas"] = 3 * rows.N_registros
    rows["duracion_media_global_h"] = rows.horas_validas / rows.N_periodos
    rows["periodos_anio_global"] = rows.N_periodos / 20
    return rows


def monthly_redistribution(size, monthly):
    require(len(monthly) == 10 * 12 * size * size,
            "Contrastes mensuales incompletos.")
    require(np.allclose(monthly.groupby(["modelo", "escenario", "Mes"])
                        .Delta_pp.sum(), 0, atol=1e-10),
            "Los cambios de cada mes no suman cero.")
    result = (monthly.assign(absoluto=monthly.Delta_pp.abs())
              .groupby(["modelo", "escenario", "Mes"], as_index=False)
              .absoluto.sum())
    result.insert(0, "malla", f"{size}x{size}")
    result["redistribucion_mensual_pp"] = .5 * result.absoluto
    return result.drop(columns="absoluto")


def annual_distance(size, annual, historical_frequency):
    require(len(annual) == 15 * 20 * size * size,
            "Frecuencias anuales incompletas.")
    baseline = (historical_frequency[historical_frequency.escenario == "Historical"]
                [["modelo", "SOM_nodo", "Porcentaje"]]
                .rename(columns={"Porcentaje": "Historico_20_anios_pct"}))
    joined = annual.merge(baseline, on=["modelo", "SOM_nodo"], validate="many_to_one")
    require(len(joined) == len(annual), "Falta frecuencia Historical de referencia.")
    joined["distancia_abs"] = (joined.Porcentaje - joined.Historico_20_anios_pct).abs()
    result = (joined.groupby(["modelo", "escenario", "Ano"], as_index=False)
              .distancia_abs.sum())
    result.insert(0, "malla", f"{size}x{size}")
    result["distancia_anual_hist_pp"] = .5 * result.distancia_abs
    return result.drop(columns="distancia_abs")


def plot_redistribution(table):
    fig, ax = plt.subplots(figsize=(8.4, 5.2))
    grids = ["5x5", "7x7", "10x10"]
    colors = {"Mid RCP8.5": "#d48a23", "End RCP8.5": "#b53e56"}
    offsets = {"Mid RCP8.5": -.17, "End RCP8.5": .17}
    for scenario in FUTURES:
        means = []
        for i, grid in enumerate(grids):
            values = (table[(table.malla == grid) & (table.escenario == scenario)]
                      .set_index("modelo").loc[MODELS, "redistribucion_pp"].to_numpy())
            x = i + offsets[scenario]
            ax.scatter(x + np.linspace(-.055, .055, len(values)), values,
                       color=colors[scenario], alpha=.45, s=24, zorder=3)
            means.append(values.mean())
        ax.plot(np.arange(3) + offsets[scenario], means, color=colors[scenario],
                marker="D", markersize=8, linewidth=2.2, label=scenario)
    ax.set(xticks=np.arange(3), xticklabels=["5×5", "7×7", "10×10"],
           xlabel="Malla de la referencia Historical común",
           ylabel="Redistribución de frecuencia (pp)",
           title="Cambio de la distribución de estados respecto de Historical")
    ax.set_ylim(0, None)
    ax.grid(axis="y", alpha=.25)
    ax.legend(title="Escenario")
    fig.text(.5, .01,
             "Puntos: modelos; rombos: media de cinco modelos. Las magnitudes dependen de la resolución.",
             ha="center", fontsize=9)
    fig.tight_layout(rect=(0, .04, 1, 1))
    fig.savefig(OUT / "45_redistribucion_entre_mallas.png", dpi=200)
    plt.close(fig)


def main():
    require(not OUT.exists(), "La carpeta 45 ya existe; revisar antes de repetir.")
    OUT.mkdir(parents=True)
    all_redistribution, all_persistence = [], []
    all_monthly, all_annual = [], []
    inputs = {}
    for size in [5, 7, 10]:
        files = {
            "cambios": f"41/{{size}}x{{size}}/comparaciones/41_cambios_referencia_multimodelo.csv",
            "frecuencias": f"41/{{size}}x{{size}}/comparaciones/41_frecuencias_referencia_multimodelo.csv",
            "persistencia": f"44/{{size}}x{{size}}/multimodelo/44_persistencia.csv",
            "mensual": f"44/{{size}}x{{size}}/multimodelo/44_cambios_mensuales.csv",
            "anual": f"44/{{size}}x{{size}}/multimodelo/44_frecuencia_anual.csv",
        }
        tables = {}
        for label, relative in files.items():
            path, tables[label] = read(size, relative)
            inputs[str(path.relative_to(BASE))] = sha256(path)
        all_redistribution.append(redistribution(size, tables["cambios"]))
        all_persistence.append(persistence(size, tables["persistencia"]))
        all_monthly.append(monthly_redistribution(size, tables["mensual"]))
        all_annual.append(annual_distance(size, tables["anual"], tables["frecuencias"]))

    redist = pd.concat(all_redistribution, ignore_index=True)
    persistence_table = pd.concat(all_persistence, ignore_index=True)
    monthly = pd.concat(all_monthly, ignore_index=True)
    annual = pd.concat(all_annual, ignore_index=True)
    require(len(redist) == 30 and len(persistence_table) == 45 and
            len(monthly) == 360 and len(annual) == 900,
            "Dimensiones finales inesperadas.")
    save("redistribucion_modelo", redist)
    plot_redistribution(redist)
    save("persistencia_global_modelo", persistence_table)
    save("redistribucion_mensual_modelo", monthly)
    save("distancia_anual_historico_modelo", annual)

    summary = (redist.groupby(["malla", "escenario"]).redistribucion_pp
               .agg(media_modelos_pp="mean", minimo_modelos_pp="min",
                    maximo_modelos_pp="max").reset_index())
    wide = redist.pivot(index=["malla", "modelo"], columns="escenario",
                        values="redistribucion_pp")
    by_grid = (wide["End RCP8.5"].gt(wide["Mid RCP8.5"])
               .groupby(level="malla").sum().astype(int))
    summary["modelos_End_mayor_que_Mid"] = summary.malla.map(by_grid)
    save("resumen_redistribucion_mallas", summary)

    wide_persistence = persistence_table.pivot(
        index=["malla", "modelo"], columns="escenario",
        values=["periodos_anio_global", "duracion_media_global_h"])
    parts = []
    for scenario in FUTURES:
        result = wide_persistence.xs(scenario, axis=1, level=1).subtract(
            wide_persistence.xs("Historical", axis=1, level=1)).reset_index()
        result["escenario"] = scenario
        result = result.rename(columns={"periodos_anio_global": "Delta_periodos_anio",
                                        "duracion_media_global_h": "Delta_duracion_media_h"})
        parts.append(result)
    persistence_changes = pd.concat(parts, ignore_index=True)
    save("cambios_persistencia_global_modelo", persistence_changes)
    persistence_summary = (persistence_changes.groupby(["malla", "escenario"])
                           .agg(Delta_periodos_media=("Delta_periodos_anio", "mean"),
                                N_modelos_mas_periodos=("Delta_periodos_anio",
                                                        lambda x: int((x > 0).sum())),
                                Delta_duracion_media_h=("Delta_duracion_media_h", "mean"),
                                N_modelos_mayor_duracion=("Delta_duracion_media_h",
                                                          lambda x: int((x > 0).sum())))
                           .reset_index())
    save("resumen_persistencia_mallas", persistence_summary)

    monthly_summary = (monthly.groupby(["malla", "escenario", "Mes"])
                       .redistribucion_mensual_pp
                       .agg(media_modelos_pp="mean", minimo_modelos_pp="min",
                            maximo_modelos_pp="max").reset_index())
    save("resumen_mensual_mallas", monthly_summary)
    annual_summary = (annual.groupby(["malla", "modelo", "escenario"])
                      .distancia_anual_hist_pp
                      .agg(media_20_anios_pp="mean", sd_interanual_pp="std",
                           minimo_anual_pp="min", maximo_anual_pp="max")
                      .reset_index())
    save("resumen_anual_modelo", annual_summary)

    trace = {"script_sha256": sha256(Path(__file__)), "input_sha256": inputs,
             "trained_new_soms": False,
             "metric": "half sum of absolute node-frequency differences, in percentage points",
             "reference": "common Historical SOM within each grid",
             "node_ids_across_grids_equivalent": False,
             "annual_distance": "each year's node distribution vs same model's Historical 20-year distribution",
             "warning": "TVD and global episode duration depend on grid resolution; compare scenario contrasts within each grid"}
    (OUT / "45_trazabilidad.json").write_text(
        json.dumps(trace, ensure_ascii=False, indent=2), encoding="utf-8")
    print(summary.to_string(index=False), flush=True)
    print(persistence_summary.to_string(index=False), flush=True)
    print(f"Resultados en {OUT}", flush=True)


if __name__ == "__main__":
    main()
