"""Temporal and persistence analysis for previously trained 5x5, 7x7, 10x10 SOMs.

Uses code-37 BMU assignments. Reconstructs consecutive 3-hour runs within each
model/scenario, then calculates persistence, annual and monthly node frequencies.
The 10x10 reconstruction is checked against codes 31, 35 and 36. No PCA or SOM
is fitted. Results go only to data/processed/som/39/.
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
OUT = SOM / "39"
MODELS = ["Access1.0", "CMCC-CM", "EC-EARTH", "MIROC5", "MRI-CGCM3"]
SCENARIOS = ["Historical", "Mid RCP8.5", "End RCP8.5"]
YEARS = {"Historical": range(1985, 2005), "Mid RCP8.5": range(2026, 2046),
         "End RCP8.5": range(2081, 2101)}
COLORS = {"Historical": "#2864a0", "Mid RCP8.5": "#e6a23d",
          "End RCP8.5": "#ba4052"}
KEY = ["modelo", "escenario", "SOM_nodo"]
METRICS = ["periodos_anio", "persistencia_media_h", "persistencia_mediana_h",
           "frecuencia_pct"]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_assignments(size):
    path = SOM / "37" / f"{size}x{size}" / f"37_assignments_{size}x{size}.csv"
    data = pd.read_csv(path, parse_dates=["fecha"])
    require(len(data) == 876551 and not data.isna().any().any(),
            f"Incomplete assignments for {size}x{size}.")
    require(set(data.modelo) == set(MODELS) and set(data.escenario) == set(SCENARIOS),
            "Unexpected model/scenario labels.")
    require(data.SOM_nodo.between(1, size * size).all(), "Node out of grid.")
    require(not data.duplicated(["modelo", "escenario", "fecha"]).any(),
            "Duplicated timestamps.")
    for scenario, years in YEARS.items():
        actual = data.loc[data.escenario == scenario, "fecha"].dt.year
        require(actual.isin(years).all(), "Date outside scenario window.")
    return path, data.sort_values(["modelo", "escenario", "fecha"]).reset_index(drop=True)


def reconstruct_periods(data):
    data = data.copy()
    group = data.groupby(["modelo", "escenario"], sort=False)
    gap_h = group.fecha.diff().dt.total_seconds() / 3600
    prior_node = group.SOM_nodo.shift()
    new_period = prior_node.isna() | data.SOM_nodo.ne(prior_node) | gap_h.ne(3)
    data["periodo_id"] = new_period.groupby([data.modelo, data.escenario]).cumsum().astype(int)
    periods = (data.groupby(["modelo", "escenario", "periodo_id", "SOM_nodo"],
                            as_index=False)
               .agg(inicio=("fecha", "min"), fin=("fecha", "max"),
                    N_registros=("fecha", "size")))
    periods["horas_representadas"] = periods.N_registros * 3
    periods["duracion_intervalo_h"] = (periods.fin - periods.inicio).dt.total_seconds() / 3600
    require(periods.N_registros.sum() == len(data), "Period counts do not cover assignments.")
    require(np.allclose(periods.duracion_intervalo_h + 3, periods.horas_representadas),
            "Period duration inconsistent with 3-hour spacing.")
    return periods


def persistence_tables(periods, freq, size):
    nodes = range(1, size * size + 1)
    expected = pd.MultiIndex.from_product([MODELS, SCENARIOS, nodes], names=KEY)
    summary = (periods.groupby(KEY).agg(
        N_periodos=("periodo_id", "size"),
        registros_total=("N_registros", "sum"),
        persistencia_media_h=("horas_representadas", "mean"),
        persistencia_mediana_h=("horas_representadas", "median"),
        persistencia_max_h=("horas_representadas", "max")))
    require(summary.index.equals(expected) or set(summary.index) == set(expected),
            "A model/scenario/node has no observed periods.")
    summary = summary.reindex(expected).reset_index()
    summary = summary.merge(freq[KEY + ["N_registros", "N_total", "Porcentaje"]],
                            on=KEY, validate="one_to_one")
    require((summary.registros_total == summary.N_registros).all(),
            "Period and frequency record counts differ.")
    summary["periodos_anio"] = summary.N_periodos / 20
    summary["frecuencia_pct"] = summary.Porcentaje
    require(np.allclose(100 * summary.N_periodos * summary.persistencia_media_h /
                        (summary.N_total * 3), summary.frecuencia_pct, atol=1e-10),
            "Frequency–period count–duration identity failed.")
    hist = summary[summary.escenario == "Historical"].set_index(["modelo", "SOM_nodo"])
    parts = []
    for future in SCENARIOS[1:]:
        fut = summary[summary.escenario == future].set_index(["modelo", "SOM_nodo"]).loc[hist.index]
        part = pd.DataFrame(index=hist.index)
        part["escenario"] = future
        for metric in METRICS:
            part[f"{metric}_Historical"] = hist[metric]
            part[f"{metric}_futuro"] = fut[metric]
            part[f"Delta_{metric}"] = fut[metric] - hist[metric]
        parts.append(part.reset_index())
    changes = pd.concat(parts, ignore_index=True)
    rows = []
    for metric in METRICS:
        grouped = changes.groupby(["escenario", "SOM_nodo"])[f"Delta_{metric}"]
        table = grouped.agg(N_modelos="count", Delta_media="mean",
                            Desviacion_modelos="std", Delta_min="min", Delta_max="max")
        table["N_aumento"] = grouped.apply(lambda x: int((x > 1e-10).sum()))
        table["N_disminucion"] = grouped.apply(lambda x: int((x < -1e-10).sum()))
        table["N_sin_cambio"] = 5 - table.N_aumento - table.N_disminucion
        table["N_mismo_signo_media"] = np.where(
            table.Delta_media > 1e-10, table.N_aumento,
            np.where(table.Delta_media < -1e-10, table.N_disminucion, table.N_sin_cambio))
        table["metrica"] = metric
        rows.append(table.reset_index())
    ensemble = pd.concat(rows, ignore_index=True)
    require((ensemble.N_modelos == 5).all() and
            (ensemble[["N_aumento", "N_disminucion", "N_sin_cambio"]].sum(axis=1) == 5).all(),
            "Incomplete persistence ensemble.")
    return summary, changes, ensemble


def annual_tables(data, freq, size):
    data = data.assign(Ano=data.fecha.dt.year)
    index = pd.MultiIndex.from_tuples(
        [(m, s, y, n) for m in MODELS for s in SCENARIOS
         for y in YEARS[s] for n in range(1, size * size + 1)],
        names=["modelo", "escenario", "Ano", "SOM_nodo"])
    counts = (data.groupby(index.names).size().reindex(index, fill_value=0)
              .rename("N_registros").reset_index())
    totals = data.groupby(["modelo", "escenario", "Ano"]).size().rename("N_total").reset_index()
    annual = counts.merge(totals, on=["modelo", "escenario", "Ano"], validate="many_to_one")
    annual["Porcentaje"] = 100 * annual.N_registros / annual.N_total
    require(np.allclose(annual.groupby(["modelo", "escenario", "Ano"]).Porcentaje.sum(), 100),
            "Annual frequencies do not sum to 100%.")
    summary = (annual.groupby(KEY).agg(
        media_anual_pct=("Porcentaje", "mean"), sd_interanual_pp=("Porcentaje", "std"),
        minimo_anual_pct=("Porcentaje", "min"), maximo_anual_pct=("Porcentaje", "max"),
        N_registros=("N_registros", "sum"), N_total=("N_total", "sum")).reset_index())
    summary["frecuencia_ventana_pct"] = 100 * summary.N_registros / summary.N_total
    check = summary.merge(freq[KEY + ["N_registros", "N_total", "Porcentaje"]], on=KEY,
                          validate="one_to_one", suffixes=("_annual", "_37"))
    require((check.N_registros_annual == check.N_registros_37).all() and
            (check.N_total_annual == check.N_total_37).all() and
            np.allclose(check.frecuencia_ventana_pct, check.Porcentaje, atol=1e-10),
            "Annual totals do not reproduce code 37.")
    return annual, summary


def monthly_tables(data, freq, size):
    data = data.assign(Ano=data.fecha.dt.year, Mes=data.fecha.dt.month)
    index = pd.MultiIndex.from_tuples(
        [(m, s, y, month, n) for m in MODELS for s in SCENARIOS
         for y in YEARS[s] for month in range(1, 13)
         for n in range(1, size * size + 1)],
        names=["modelo", "escenario", "Ano", "Mes", "SOM_nodo"])
    counts = (data.groupby(index.names).size().reindex(index, fill_value=0)
              .rename("N_registros").reset_index())
    totals = (data.groupby(["modelo", "escenario", "Ano", "Mes"]).size()
              .rename("N_total").reset_index())
    by_year = counts.merge(totals, on=["modelo", "escenario", "Ano", "Mes"],
                           validate="many_to_one")
    by_year["Porcentaje"] = 100 * by_year.N_registros / by_year.N_total
    require(np.allclose(by_year.groupby(["modelo", "escenario", "Ano", "Mes"])
                            .Porcentaje.sum(), 100),
            "Monthly frequencies do not sum to 100%.")
    monthly = (by_year.groupby(["modelo", "escenario", "Mes", "SOM_nodo"])
               .agg(N_registros=("N_registros", "sum"), N_total=("N_total", "sum"),
                    media_20_anios_pct=("Porcentaje", "mean"),
                    sd_interanual_pp=("Porcentaje", "std"),
                    minimo_anual_pct=("Porcentaje", "min"),
                    maximo_anual_pct=("Porcentaje", "max")).reset_index())
    monthly["frecuencia_mensual_pct"] = 100 * monthly.N_registros / monthly.N_total
    summed = (monthly.groupby(KEY)[["N_registros", "N_total"]].sum().reset_index()
              .merge(freq[KEY + ["N_registros", "N_total"]], on=KEY,
                     validate="one_to_one", suffixes=("_monthly", "_37")))
    require((summed.N_registros_monthly == summed.N_registros_37).all() and
            (summed.N_total_monthly == summed.N_total_37).all(),
            "Monthly totals do not reproduce code 37.")
    hist = monthly[monthly.escenario == "Historical"].set_index(["modelo", "Mes", "SOM_nodo"])
    parts = []
    for future in SCENARIOS[1:]:
        fut = monthly[monthly.escenario == future].set_index(["modelo", "Mes", "SOM_nodo"]).loc[hist.index]
        part = pd.DataFrame(index=hist.index)
        part["escenario"] = future
        part["Historical_pct"] = hist.frecuencia_mensual_pct
        part["Futuro_pct"] = fut.frecuencia_mensual_pct
        part["Delta_pp"] = part.Futuro_pct - part.Historical_pct
        parts.append(part.reset_index())
    changes = pd.concat(parts, ignore_index=True)
    require(np.allclose(changes.groupby(["modelo", "escenario", "Mes"]).Delta_pp.sum(),
                            0, atol=1e-10), "Monthly changes do not sum to zero.")
    grouped = changes.groupby(["escenario", "Mes", "SOM_nodo"]).Delta_pp
    ensemble = grouped.agg(Delta_media_pp="mean", Desviacion_modelos_pp="std",
                           Delta_min_pp="min", Delta_max_pp="max",
                           N_aumento=lambda x: int((x > 1e-12).sum()),
                           N_disminucion=lambda x: int((x < -1e-12).sum())).reset_index()
    return monthly, changes, ensemble


def validate_10(periods, persistence, annual, monthly, persistence_ensemble):
    require(len(periods) == 392497, "10x10 period count differs from code 31.")
    old = pd.read_csv(SOM / "31" / "31_persistencia_modelo_nodo.csv")
    merged = persistence.merge(old[KEY + ["N_periodos", "registros_total",
                                          "persistencia_media_h", "persistencia_mediana_h"]],
                               on=KEY, suffixes=("_39", "_31"), validate="one_to_one")
    require(len(merged) == 1500, "Incomplete comparison with code 31 persistence.")
    for field in ["N_periodos", "registros_total", "persistencia_media_h",
                  "persistencia_mediana_h"]:
        require(np.allclose(merged[f"{field}_39"], merged[f"{field}_31"], atol=1e-10),
                f"10x10 persistence differs: {field}.")
    for current, old_path, keys, fields in [
        (annual, SOM / "31" / "31_frecuencia_anual_nodos.csv",
         KEY + ["Ano"], ["N_registros", "N_total", "Porcentaje"]),
        (monthly, SOM / "36" / "36_resumen_mensual_modelo_nodo.csv",
         KEY + ["Mes"], ["N_registros", "N_total", "frecuencia_mensual_pct"]),
    ]:
        previous = pd.read_csv(old_path)
        test = current.merge(previous[keys + fields], on=keys, suffixes=("_39", "_prior"),
                             validate="one_to_one")
        require(len(test) == len(current), f"Incomplete comparison with {old_path.name}.")
        for field in fields:
            require(np.allclose(test[f"{field}_39"], test[f"{field}_prior"], atol=1e-10),
                    f"10x10 differs from {old_path.name}: {field}.")
    old_ensemble = pd.read_csv(SOM / "35" / "35_ensamble_acuerdo.csv")
    test = persistence_ensemble.merge(old_ensemble,
                                      on=["escenario", "SOM_nodo", "metrica"],
                                      suffixes=("_39", "_35"), validate="one_to_one")
    require(len(test) == 800 and
            np.allclose(test.Delta_media_39, test.Delta_media_35, atol=1e-10) and
            np.array_equal(test.N_mismo_signo_media_39, test.N_mismo_signo_media_35),
            "10x10 persistence ensemble differs from code 35.")


def selected_nodes(ensemble, size):
    end = ensemble[ensemble.escenario == "End RCP8.5"].copy()
    positive = int(end.loc[end.Delta_media_pp.idxmax(), "SOM_nodo"])
    negative = int(end.loc[end.Delta_media_pp.idxmin(), "SOM_nodo"])
    third = int(end[~end.SOM_nodo.isin([positive, negative])]
                .sort_values("Delta_media_pp", key=lambda s: s.abs(), ascending=False)
                .iloc[0].SOM_nodo)
    return [positive, negative, third]


def temporal_figures(annual, monthly, nodes, size, folder):
    fig, axes = plt.subplots(3, 3, figsize=(14, 8.6))
    fig.subplots_adjust(left=.07, right=.98, top=.88, bottom=.10, hspace=.32, wspace=.18)
    for i, node in enumerate(nodes):
        for j, scenario in enumerate(SCENARIOS):
            ax = axes[i, j]
            sub = annual[(annual.SOM_nodo == node) & (annual.escenario == scenario)]
            for model in MODELS:
                one = sub[sub.modelo == model].sort_values("Ano")
                ax.plot(one.Ano, one.Porcentaje, color=COLORS[scenario], alpha=.25, lw=1)
            mean = sub.groupby("Ano").Porcentaje.mean().sort_index()
            ax.plot(mean.index, mean, color=COLORS[scenario], lw=2.3)
            ax.set(title=f"Node {node} | {scenario}",
                   ylabel="Annual frequency (%)" if j == 0 else "",
                   xlabel="Year" if i == 2 else "")
            years = YEARS[scenario]
            ax.set_xlim(min(years), max(years))
            ax.set_xticks([min(years), min(years)+5, min(years)+10,
                           min(years)+15, max(years)])
            ax.tick_params(axis="x", labelbottom=(i == 2))
            ax.grid(alpha=.2)
        upper = max(axes[i, j].get_ylim()[1] for j in range(3))
        for j in range(3):
            axes[i, j].set_ylim(0, upper)
    fig.suptitle(f"Annual frequency of selected SOM states | {size} x {size} grid\n"
                 "Thin lines: models; thick line: five-model mean")
    fig.savefig(folder / f"39_annual_selected_{size}x{size}.png", dpi=220)
    plt.close(fig)

    fig, axes = plt.subplots(3, 1, figsize=(11, 8.5), sharex=True)
    fig.subplots_adjust(left=.10, right=.98, top=.88, bottom=.10, hspace=.25)
    for ax, node in zip(axes, nodes):
        for scenario in SCENARIOS:
            sub = monthly[(monthly.SOM_nodo == node) & (monthly.escenario == scenario)]
            matrix = sub.pivot(index="Mes", columns="modelo", values="frecuencia_mensual_pct")
            ax.plot(matrix.index, matrix.mean(axis=1), marker="o", ms=3, lw=2,
                    color=COLORS[scenario], label=scenario)
            ax.fill_between(matrix.index, matrix.min(axis=1), matrix.max(axis=1),
                            color=COLORS[scenario], alpha=.1)
        ax.set(title=f"Node {node}", ylabel="Monthly frequency (%)", ylim=(0, None))
        ax.grid(alpha=.2)
    axes[0].legend(ncol=3, fontsize=9)
    axes[-1].set_xticks(range(1, 13),
                        ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                         "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
    fig.suptitle(f"Monthly frequency of selected SOM states | {size} x {size} grid\n"
                 "Line: five-model mean; band: model range (not a confidence interval)")
    fig.savefig(folder / f"39_monthly_selected_{size}x{size}.png", dpi=220)
    plt.close(fig)


def main():
    require(not OUT.exists(), "Code 39 output exists; review it before rerunning.")
    OUT.mkdir(parents=True)
    trace = {"script_sha256": sha256(Path(__file__)), "trained_new_soms": False,
             "period_definition": "same node at consecutive 3-hour timestamps within model/scenario",
             "duration_definition": "N_records times 3 hours", "grids": {}}
    for size in [5, 7, 10]:
        print(f"Reconstructing temporal behavior for {size}x{size}...", flush=True)
        path, data = read_assignments(size)
        folder = OUT / f"{size}x{size}"
        folder.mkdir()
        freq = pd.read_csv(SOM / "37" / f"{size}x{size}" /
                           f"37_frequencies_{size}x{size}.csv")
        ensemble37 = pd.read_csv(SOM / "37" / f"{size}x{size}" /
                                 f"37_ensemble_changes_{size}x{size}.csv")
        periods = reconstruct_periods(data)
        persistence, changes, persistence_ensemble = persistence_tables(periods, freq, size)
        annual, annual_summary = annual_tables(data, freq, size)
        monthly, monthly_changes, monthly_ensemble = monthly_tables(data, freq, size)
        if size == 10:
            validate_10(periods, persistence, annual, monthly, persistence_ensemble)
        nodes = selected_nodes(ensemble37, size)
        temporal_figures(annual, monthly, nodes, size, folder)
        for label, table in [
            ("periods", periods), ("persistence", persistence),
            ("persistence_changes", changes), ("persistence_ensemble", persistence_ensemble),
            ("annual_frequency", annual), ("annual_summary", annual_summary),
            ("monthly_summary", monthly), ("monthly_changes", monthly_changes),
            ("monthly_ensemble", monthly_ensemble),
        ]:
            table.to_csv(folder / f"39_{label}_{size}x{size}.csv", index=False,
                         encoding="utf-8-sig")
        trace["grids"][f"{size}x{size}"] = {
            "assignments_sha256": sha256(path), "periods": len(periods),
            "annual_rows": len(annual), "monthly_rows": len(monthly),
            "selected_nodes": nodes,
            "validation": "matches codes 31, 35, 36" if size == 10 else "internal identities and code 37",
        }
        print(f"Completed {size}x{size}: {len(periods):,} periods.", flush=True)
    (OUT / "39_traceability.json").write_text(json.dumps(trace, indent=2), encoding="utf-8")
    print(f"All temporal results saved to {OUT}")


if __name__ == "__main__":
    main()
