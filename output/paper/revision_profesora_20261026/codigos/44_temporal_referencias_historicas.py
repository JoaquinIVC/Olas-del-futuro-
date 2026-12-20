"""Persistencia y variacion anual/mensual sobre referencias Historical del codigo 41.

No ajusta PCA ni entrena SOM. Los nodos de referencias por modelo solo se
comparan dentro del mismo modelo. El acuerdo entre modelos usa exclusivamente
la referencia Historical multimodelo comun.
"""
from pathlib import Path
import hashlib
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
SOM = BASE / "data" / "processed" / "som"
SOURCE = SOM / "41"
OUT = SOM / "44"
MODELS = ["Access1.0", "CMCC-CM", "EC-EARTH", "MIROC5", "MRI-CGCM3"]
SCENARIOS = ["Historical", "Mid RCP8.5", "End RCP8.5"]
YEARS = {"Historical": range(1985, 2005), "Mid RCP8.5": range(2026, 2046),
         "End RCP8.5": range(2081, 2101)}
KEY = ["modelo", "escenario", "SOM_nodo"]
COLORS = {"Historical": "#2864a0", "Mid RCP8.5": "#dc8d22",
          "End RCP8.5": "#b43c52"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_inputs(size, reference):
    folder = SOURCE / f"{size}x{size}" / "comparaciones"
    assignment_path = folder / f"41_asignaciones_referencia_{reference}.csv"
    frequency_path = folder / f"41_frecuencias_referencia_{reference}.csv"
    data = pd.read_csv(assignment_path, parse_dates=["fecha"])
    freq = pd.read_csv(frequency_path)
    require(len(data) == 876551 and len(freq) == 15 * size * size,
            "Faltan registros o nodos en el codigo 41.")
    require(not data[["fecha", *KEY]].isna().any().any(), "Asignaciones incompletas.")
    require(not data.duplicated(["modelo", "escenario", "fecha"]).any(),
            "Hay fechas duplicadas en un modelo/escenario.")
    require(set(data.modelo) == set(MODELS) and set(data.escenario) == set(SCENARIOS),
            "Modelos o escenarios inesperados.")
    require(data.SOM_nodo.between(1, size * size).all(), "Nodo fuera de la malla.")
    for scenario, years in YEARS.items():
        require(data.loc[data.escenario == scenario, "fecha"].dt.year.isin(years).all(),
                "Fecha fuera de la ventana del escenario.")
    counts = data.groupby(KEY).size().rename("observado").reset_index()
    check = freq.merge(counts, on=KEY, how="left", validate="one_to_one")
    require((check.N_registros == check.observado.fillna(0)).all(),
            "Las asignaciones no reproducen las frecuencias del codigo 41.")
    return (assignment_path, frequency_path,
            data.sort_values(["modelo", "escenario", "fecha"]).reset_index(drop=True), freq)


def periods_and_persistence(data, freq, size):
    group = data.groupby(["modelo", "escenario"], sort=False)
    gap = group.fecha.diff().dt.total_seconds().div(3600)
    previous = group.SOM_nodo.shift()
    start = previous.isna() | data.SOM_nodo.ne(previous) | gap.ne(3)
    data = data.copy()
    data["periodo_id"] = start.groupby([data.modelo, data.escenario]).cumsum()
    periods = (data.groupby([*KEY, "periodo_id"], as_index=False)
               .agg(inicio=("fecha", "min"), fin=("fecha", "max"),
                    N_registros=("fecha", "size")))
    periods["horas_representadas"] = 3 * periods.N_registros
    require(periods.N_registros.sum() == len(data), "Los periodos no cubren la serie.")
    require(np.allclose((periods.fin - periods.inicio).dt.total_seconds() / 3600 + 3,
                        periods.horas_representadas), "Periodo con salto temporal.")
    index = pd.MultiIndex.from_product(
        [MODELS, SCENARIOS, range(1, size * size + 1)], names=KEY)
    summary = (periods.groupby(KEY).agg(
        N_periodos=("periodo_id", "size"),
        registros_total=("N_registros", "sum"),
        persistencia_media_h=("horas_representadas", "mean"),
        persistencia_mediana_h=("horas_representadas", "median"),
        persistencia_p90_h=("horas_representadas", lambda x: x.quantile(.9)),
        persistencia_max_h=("horas_representadas", "max"))
        .reindex(index).reset_index())
    require(summary.N_periodos.notna().all(), "Un nodo no tiene periodos observados.")
    summary = summary.merge(freq[KEY + ["N_registros", "N_total", "Porcentaje"]],
                            on=KEY, validate="one_to_one")
    require((summary.registros_total == summary.N_registros).all(),
            "Persistencia y frecuencia no concuerdan.")
    summary["periodos_anio"] = summary.N_periodos / 20
    summary["frecuencia_pct"] = summary.Porcentaje
    require(np.allclose(100 * summary.N_periodos * summary.persistencia_media_h /
                        (summary.N_total * 3), summary.frecuencia_pct, atol=1e-10),
            "Fallo en la identidad frecuencia-periodos-duracion.")
    return periods, summary


def annual_and_monthly(data, freq, size):
    data = data.assign(Ano=data.fecha.dt.year, Mes=data.fecha.dt.month)
    annual_index = pd.MultiIndex.from_tuples(
        [(m, s, y, n) for m in MODELS for s in SCENARIOS
         for y in YEARS[s] for n in range(1, size * size + 1)],
        names=["modelo", "escenario", "Ano", "SOM_nodo"])
    annual = (data.groupby(annual_index.names).size().reindex(annual_index, fill_value=0)
              .rename("N_registros").reset_index())
    annual_total = (data.groupby(["modelo", "escenario", "Ano"]).size()
                    .rename("N_total").reset_index())
    annual = annual.merge(annual_total, on=["modelo", "escenario", "Ano"],
                          validate="many_to_one")
    annual["Porcentaje"] = 100 * annual.N_registros / annual.N_total
    require(np.allclose(annual.groupby(["modelo", "escenario", "Ano"])
                        .Porcentaje.sum(), 100), "Frecuencia anual no suma 100%.")
    annual_summary = (annual.groupby(KEY).agg(
        media_anual_pct=("Porcentaje", "mean"), sd_interanual_pp=("Porcentaje", "std"),
        minimo_anual_pct=("Porcentaje", "min"),
        maximo_anual_pct=("Porcentaje", "max"),
        N_registros=("N_registros", "sum"), N_total=("N_total", "sum")).reset_index())
    annual_check = annual_summary.merge(freq[KEY + ["N_registros"]], on=KEY,
                                        suffixes=("_anual", "_41"), validate="one_to_one")
    require((annual_check.N_registros_anual == annual_check.N_registros_41).all(),
            "El conteo anual no reproduce el codigo 41.")

    monthly_index = pd.MultiIndex.from_tuples(
        [(m, s, y, month, n) for m in MODELS for s in SCENARIOS
         for y in YEARS[s] for month in range(1, 13)
         for n in range(1, size * size + 1)],
        names=["modelo", "escenario", "Ano", "Mes", "SOM_nodo"])
    by_year = (data.groupby(monthly_index.names).size().reindex(monthly_index, fill_value=0)
               .rename("N_registros").reset_index())
    month_total = (data.groupby(["modelo", "escenario", "Ano", "Mes"]).size()
                   .rename("N_total").reset_index())
    by_year = by_year.merge(month_total,
                            on=["modelo", "escenario", "Ano", "Mes"],
                            validate="many_to_one")
    by_year["Porcentaje"] = 100 * by_year.N_registros / by_year.N_total
    require(np.allclose(by_year.groupby(["modelo", "escenario", "Ano", "Mes"])
                        .Porcentaje.sum(), 100), "Frecuencia mensual no suma 100%.")
    monthly = (by_year.groupby([*KEY, "Mes"]).agg(
        N_registros=("N_registros", "sum"), N_total=("N_total", "sum"),
        media_20_anios_pct=("Porcentaje", "mean"),
        sd_interanual_pp=("Porcentaje", "std"),
        minimo_anual_pct=("Porcentaje", "min"),
        maximo_anual_pct=("Porcentaje", "max")).reset_index())
    monthly["frecuencia_mensual_pct"] = 100 * monthly.N_registros / monthly.N_total
    month_sum = monthly.groupby(KEY)["N_registros"].sum().reset_index()
    month_check = month_sum.merge(freq[KEY + ["N_registros"]], on=KEY,
                                  suffixes=("_mensual", "_41"), validate="one_to_one")
    require((month_check.N_registros_mensual == month_check.N_registros_41).all(),
            "El conteo mensual no reproduce el codigo 41.")
    return annual, annual_summary, monthly


def contrasts(persistence, monthly):
    metrics = ["periodos_anio", "persistencia_media_h", "persistencia_mediana_h",
               "persistencia_p90_h", "frecuencia_pct"]
    historical = persistence[persistence.escenario == "Historical"].set_index(
        ["modelo", "SOM_nodo"])
    parts = []
    for scenario in SCENARIOS[1:]:
        future = persistence[persistence.escenario == scenario].set_index(
            ["modelo", "SOM_nodo"]).loc[historical.index]
        result = pd.DataFrame(index=historical.index)
        result["escenario"] = scenario
        for metric in metrics:
            result[f"{metric}_Historical"] = historical[metric]
            result[f"{metric}_futuro"] = future[metric]
            result[f"Delta_{metric}"] = future[metric] - historical[metric]
        parts.append(result.reset_index())
    persistence_changes = pd.concat(parts, ignore_index=True)
    historical_month = monthly[monthly.escenario == "Historical"].set_index(
        ["modelo", "Mes", "SOM_nodo"])
    month_parts = []
    for scenario in SCENARIOS[1:]:
        future = monthly[monthly.escenario == scenario].set_index(
            ["modelo", "Mes", "SOM_nodo"]).loc[historical_month.index]
        result = pd.DataFrame(index=historical_month.index)
        result["escenario"] = scenario
        result["Historical_pct"] = historical_month.frecuencia_mensual_pct
        result["Futuro_pct"] = future.frecuencia_mensual_pct
        result["Delta_pp"] = result.Futuro_pct - result.Historical_pct
        month_parts.append(result.reset_index())
    monthly_changes = pd.concat(month_parts, ignore_index=True)
    require(np.allclose(monthly_changes.groupby(["modelo", "escenario", "Mes"])
                        .Delta_pp.sum(), 0, atol=1e-10),
            "Los cambios mensuales no suman cero.")
    return persistence_changes, monthly_changes


def model_agreement(changes, group, value):
    grouped = changes.groupby(group)[value]
    result = grouped.agg(N_modelos="count", Delta_media="mean", sd_modelos="std",
                         Delta_min="min", Delta_max="max").reset_index()
    signs = grouped.agg(N_aumento=lambda x: int((x > 1e-10).sum()),
                        N_disminucion=lambda x: int((x < -1e-10).sum()))
    result = result.merge(signs.reset_index(), on=group, validate="one_to_one")
    result["N_sin_cambio"] = 5 - result.N_aumento - result.N_disminucion
    require((result.N_modelos == 5).all() and (result.N_sin_cambio >= 0).all(),
            "Acuerdo incompleto.")
    return result


def selected_figures(annual, monthly, changes, size, folder):
    end = changes[changes.escenario == "End RCP8.5"]
    mean = end.groupby("SOM_nodo").Delta_pp.mean().sort_values()
    nodes = [int(mean.index[-1]), int(mean.index[0])]
    third = mean.abs().sort_values(ascending=False).index.difference(nodes, sort=False)[0]
    nodes.append(int(third))
    fig, axes = plt.subplots(3, 3, figsize=(14, 8.5), constrained_layout=True)
    for row, node in enumerate(nodes):
        for col, scenario in enumerate(SCENARIOS):
            ax = axes[row, col]
            sub = annual[(annual.SOM_nodo == node) & (annual.escenario == scenario)]
            for model in MODELS:
                one = sub[sub.modelo == model].sort_values("Ano")
                ax.plot(one.Ano, one.Porcentaje, color=COLORS[scenario], alpha=.25)
            average = sub.groupby("Ano").Porcentaje.mean().sort_index()
            ax.plot(average.index, average, color=COLORS[scenario], linewidth=2.2)
            ax.set(title=f"Nodo {node} | {scenario}", ylabel="Frecuencia (%)" if col == 0 else "",
                   xlabel="Año" if row == 2 else "")
            years = YEARS[scenario]
            ax.set_xlim(min(years), max(years))
            ax.set_xticks([min(years), min(years) + 5, min(years) + 10,
                           min(years) + 15, max(years)])
            ax.grid(alpha=.2)
        upper = max(axes[row, col].get_ylim()[1] for col in range(3))
        for col in range(3):
            axes[row, col].set_ylim(0, upper)
    fig.suptitle(f"Frecuencia anual | referencia Historical común | {size}×{size}\n"
                 "Líneas finas: modelos; línea gruesa: media de cinco modelos")
    fig.savefig(folder / "44_frecuencia_anual_seleccionados.png", dpi=180)
    plt.close(fig)

    fig, axes = plt.subplots(3, 1, figsize=(11, 8), sharex=True, constrained_layout=True)
    for ax, node in zip(axes, nodes):
        for scenario in SCENARIOS:
            sub = monthly[(monthly.SOM_nodo == node) & (monthly.escenario == scenario)]
            values = sub.pivot(index="Mes", columns="modelo", values="frecuencia_mensual_pct")
            ax.plot(values.index, values.mean(axis=1), marker="o", markersize=3,
                    color=COLORS[scenario], label=scenario)
            ax.fill_between(values.index, values.min(axis=1), values.max(axis=1),
                            color=COLORS[scenario], alpha=.12)
        ax.set(title=f"Nodo {node}", ylabel="Frecuencia (%)", ylim=(0, None))
        ax.grid(alpha=.2)
    axes[0].legend(ncol=3)
    axes[-1].set_xticks(range(1, 13),
                        ["Ene", "Feb", "Mar", "Abr", "May", "Jun",
                         "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"])
    fig.suptitle(f"Ciclo mensual | referencia Historical común | {size}×{size}\n"
                 "Línea: media de modelos; banda: rango entre modelos (no intervalo de confianza)")
    fig.savefig(folder / "44_ciclo_mensual_seleccionados.png", dpi=180)
    plt.close(fig)
    return nodes


def save(folder, name, table):
    table.to_csv(folder / f"44_{name}.csv", index=False, encoding="utf-8-sig")


def main():
    require(not OUT.exists(), "La carpeta 44 ya existe; revisar antes de repetir.")
    OUT.mkdir(parents=True)
    trace = {"script_sha256": sha256(Path(__file__)), "trained_new_soms": False,
             "period_definition": "same node at consecutive 3-hour timestamps per model/scenario",
             "duration_definition": "N_records * 3 hours",
             "reference_models_are_not_node_aligned": True, "grids": {}}
    for size in [5, 7, 10]:
        for reference in ["por_modelo", "multimodelo"]:
            name = f"{size}x{size}/{reference}"
            print(f"Calculando {name}...", flush=True)
            folder = OUT / f"{size}x{size}" / reference
            folder.mkdir(parents=True)
            assignment_path, frequency_path, data, freq = read_inputs(size, reference)
            periods, persistence = periods_and_persistence(data, freq, size)
            annual, annual_summary, monthly = annual_and_monthly(data, freq, size)
            persistence_changes, monthly_changes = contrasts(persistence, monthly)
            for label, table in [
                ("periodos", periods), ("persistencia", persistence),
                ("cambios_persistencia", persistence_changes),
                ("frecuencia_anual", annual), ("resumen_anual", annual_summary),
                ("resumen_mensual", monthly), ("cambios_mensuales", monthly_changes),
            ]:
                save(folder, label, table)
            detail = {"asignaciones_sha256": sha256(assignment_path),
                      "frecuencias_sha256": sha256(frequency_path),
                      "periodos": len(periods), "filas_anuales": len(annual),
                      "filas_mensuales": len(monthly),
                      "periodos_por_escenario": periods.groupby("escenario").size().to_dict()}
            if reference == "multimodelo":
                monthly_agreement = model_agreement(
                    monthly_changes, ["escenario", "Mes", "SOM_nodo"], "Delta_pp")
                save(folder, "acuerdo_mensual", monthly_agreement)
                ensemble_parts = []
                for metric in ["periodos_anio", "persistencia_media_h",
                               "persistencia_mediana_h", "persistencia_p90_h", "frecuencia_pct"]:
                    part = model_agreement(
                        persistence_changes, ["escenario", "SOM_nodo"], f"Delta_{metric}")
                    part["metrica"] = metric
                    ensemble_parts.append(part)
                save(folder, "acuerdo_persistencia", pd.concat(ensemble_parts, ignore_index=True))
                window_changes = pd.read_csv(
                    SOURCE / f"{size}x{size}" / "comparaciones" /
                    "41_cambios_referencia_multimodelo.csv")
                detail["nodos_figuras"] = selected_figures(
                    annual, monthly, window_changes, size, folder)
            trace["grids"][name] = detail
            print(f"Terminado {name}: {len(periods):,} periodos.", flush=True)
    (OUT / "44_trazabilidad.json").write_text(json.dumps(trace, indent=2, ensure_ascii=False),
                                               encoding="utf-8")
    print(f"Resultados en {OUT}", flush=True)


if __name__ == "__main__":
    main()
