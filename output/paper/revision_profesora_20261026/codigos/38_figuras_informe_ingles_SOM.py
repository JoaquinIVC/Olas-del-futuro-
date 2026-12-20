"""English replacements for the quantitative figures used by the local report.

Reads existing code-25/27/29/30/31/33/35/36 products only. No model fitting.
Outputs to output/paper/report_figures_en/ without changing the Spanish report.
"""
from pathlib import Path
import argparse

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
SOM = BASE / "data" / "processed" / "som"
OUT = BASE / "output" / "paper" / "report_figures_en"
SCENARIOS = ["Historical", "Mid RCP8.5", "End RCP8.5"]
MODELS = ["Access1.0", "CMCC-CM", "EC-EARTH", "MIROC5", "MRI-CGCM3"]
COLORS = {"Historical": "#1f4e79", "Mid RCP8.5": "#d5942f", "End RCP8.5": "#b14943"}


def save(fig, name):
    fig.savefig(OUT / name, dpi=250, bbox_inches="tight")
    plt.close(fig)


def simple_map(values, title, label, name, cmap="viridis", vmin=None, vmax=None,
               norm=None, ticks=None, annotate_values=False):
    grid = np.asarray(values).reshape(10, 10)
    fig, ax = plt.subplots(figsize=(6.5, 5.5), layout="constrained")
    image = ax.imshow(grid, origin="upper", cmap=cmap, vmin=vmin, vmax=vmax, norm=norm)
    for row in range(10):
        for col in range(10):
            rgb = image.cmap(image.norm(grid[row, col]))[:3]
            light = np.dot(rgb, [.2126, .7152, .0722])
            text = str(row * 10 + col + 1)
            if annotate_values:
                text += f"\n{grid[row, col]:.2f}"
            ax.text(col, row, text, ha="center", va="center",
                    fontsize=6, color="black" if light > .5 else "white")
    ax.set(title=title, xlabel="SOM column", ylabel="SOM row",
           xticks=range(10), yticks=range(10))
    fig.colorbar(image, ax=ax, shrink=.8, label=label, ticks=ticks)
    save(fig, name)


def foundational_figures():
    corr = pd.read_csv(SOM / "25" / "25_matriz_correlacion.csv", index_col=0)
    fig, ax = plt.subplots(figsize=(7.5, 6.2), layout="constrained")
    im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set(xticks=range(len(corr)), yticks=range(len(corr)),
           xticklabels=corr.columns, yticklabels=corr.index,
           title="Correlation among scalar wave and wind variables")
    plt.setp(ax.get_xticklabels(), rotation=35, ha="right")
    for i in range(len(corr)):
        for j in range(len(corr)):
            ax.text(j, i, f"{corr.iloc[i,j]:.2f}", ha="center", va="center", fontsize=8)
    fig.colorbar(im, ax=ax, label="Pearson correlation")
    save(fig, "som_correlation_variables.png")

    pca = pd.read_csv(SOM / "27" / "27_varianza_PCA_ponderado.csv")
    fig, ax = plt.subplots(figsize=(7.5, 4.8), layout="constrained")
    ax.plot(np.arange(1, len(pca) + 1), pca.Varianza_acumulada_pct, "o-", color="#2364a0")
    ax.axhline(95, color="#b14840", ls="--", label="95% working threshold")
    ax.axvline(8, color="#888888", ls=":", label="Eight retained components")
    ax.set(xlabel="Number of principal components", ylabel="Cumulative explained variance (%)",
           title="Weighted PCA: cumulative explained variance", ylim=(0, 102))
    ax.legend()
    ax.grid(alpha=.25)
    save(fig, "som_weighted_pca_variance.png")

    comp = pd.read_csv(SOM / "29" / "29_comparacion_mallas_SOM.csv")
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.2), layout="constrained")
    for ax, metric, title in zip(axes, ["QE", "TE"],
                                 ["Quantization error", "Topographic error"]):
        ax.bar(comp.Malla, comp[metric], color=["#8bbbd0", "#5a96bf", "#2364a0"])
        ax.set(title=title, xlabel="SOM grid", ylabel=metric)
        for i, value in enumerate(comp[metric]):
            ax.text(i, value, f"{value:.3f}", ha="center", va="bottom", fontsize=9)
        ax.set_ylim(0, comp[metric].max() * 1.2)
    save(fig, "som_grid_validation.png")

    weights = np.load(SOM / "29" / "29_pesos_SOM_10x10.npy")
    u = np.empty((10, 10))
    for row in range(10):
        for col in range(10):
            neighbors = [np.linalg.norm(weights[row, col] - weights[r, c])
                         for r in range(max(0, row-1), min(10, row+2))
                         for c in range(max(0, col-1), min(10, col+2))
                         if (r, c) != (row, col)]
            u[row, col] = np.mean(neighbors)
    simple_map(u, "U-Matrix of the 10 × 10 SOM",
               "Mean distance to neighboring prototypes (PCA units)", "32_U_Matrix_SOM_en.png")
    proto = pd.read_csv(SOM / "30" / "30_prototipos_SOM_definitivo.csv")
    hm0 = proto.set_index("SOM_nodo").loc[range(1, 101), "Hm0 [m]"]
    simple_map(hm0, "10 × 10 SOM: prototype significant wave height",
               "Prototype Hm0 (m)", "32_mapa_nodos_Hm0_en.png", annotate_values=True)


def climate_figures():
    folder = SOM / "37" / "10x10"
    ens = pd.read_csv(folder / "37_ensemble_changes_10x10.csv")
    agree = pd.read_csv(folder / "37_sign_agreement_10x10.csv")
    limit = ens.Delta_media_pp.abs().max()
    cmap = plt.get_cmap("YlGnBu", 6)
    norm = BoundaryNorm(np.arange(-.5, 6, 1), cmap.N)
    for future, short in [("Mid RCP8.5", "Mid"), ("End RCP8.5", "End")]:
        e = ens[ens.escenario == future].set_index("SOM_nodo").loc[range(1, 101)]
        a = agree[agree.escenario == future].set_index("SOM_nodo").loc[range(1, 101)]
        simple_map(e.Delta_media_pp, f"{future} minus Historical: five-model mean",
                   "Change in node frequency (percentage points)",
                   f"mean_change_{short}_minus_Historical.pdf", "RdBu_r", -limit, limit)
        simple_map(a.N_mismo_signo_ensamble,
                   f"{future} minus Historical: sign agreement",
                   "Models sharing the mean-change sign (out of five)",
                   f"sign_agreement_{short}_minus_Historical.pdf", cmap, norm=norm,
                   ticks=range(6))


def temporal_figures():
    annual = pd.read_csv(SOM / "31" / "31_frecuencia_anual_nodos.csv")
    fig, axes = plt.subplots(3, 3, figsize=(14, 8.5))
    fig.subplots_adjust(left=.07, right=.98, top=.89, bottom=.11, hspace=.33, wspace=.18)
    for row, node in enumerate([5, 71, 100]):
        for col, scenario in enumerate(SCENARIOS):
            ax = axes[row, col]
            sub = annual[(annual.SOM_nodo == node) & (annual.escenario == scenario)]
            for model in MODELS:
                one = sub[sub.modelo == model].sort_values("Ano")
                ax.plot(one.Ano, one.Porcentaje, color=COLORS[scenario], alpha=.24, lw=1)
            avg = sub.groupby("Ano").Porcentaje.mean().sort_index()
            ax.plot(avg.index, avg, color=COLORS[scenario], lw=2.3)
            ax.set_title(f"Node {node} · {scenario}", fontsize=10)
            ax.set_ylabel("Annual frequency (%)" if col == 0 else "")
            ax.set_xlabel("Year" if row == 2 else "")
            first, last = int(sub.Ano.min()), int(sub.Ano.max())
            ax.set_xlim(first, last)
            ax.set_xticks([first, first + 5, first + 10, first + 15, last])
            ax.tick_params(axis="x", labelrotation=0, labelbottom=(row == 2))
            ax.grid(alpha=.2)
        upper = max(axes[row, col].get_ylim()[1] for col in range(3))
        for col in range(3):
            axes[row, col].set_ylim(0, upper)
    fig.suptitle("Annual SOM-state frequency | thin lines: models; thick line: five-model mean")
    fig.text(.5, .03, "The three panels use separate 20-year calendar windows.", ha="center", fontsize=9)
    save(fig, "annual_frequency_nodes_5_71_100.png")

    monthly = pd.read_csv(SOM / "36" / "36_resumen_mensual_modelo_nodo.csv")
    fig, axes = plt.subplots(3, 1, figsize=(11, 8.5), sharex=True)
    fig.subplots_adjust(left=.09, right=.98, top=.89, bottom=.1, hspace=.25)
    for ax, node in zip(axes, [5, 71, 100]):
        for scenario in SCENARIOS:
            sub = monthly[(monthly.SOM_nodo == node) & (monthly.escenario == scenario)]
            grid = sub.pivot(index="Mes", columns="modelo", values="frecuencia_mensual_pct")
            ax.plot(grid.index, grid.mean(axis=1), marker="o", markersize=3, lw=2,
                    color=COLORS[scenario], label=scenario)
            ax.fill_between(grid.index, grid.min(axis=1), grid.max(axis=1),
                            color=COLORS[scenario], alpha=.1)
        ax.set(title=f"Node {node}", ylabel="Monthly frequency (%)", ylim=(0, None))
        ax.grid(alpha=.2)
    axes[0].legend(ncol=3, loc="upper right")
    axes[-1].set_xticks(range(1, 13),
                        ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
    fig.suptitle("Monthly SOM-state frequency | line: model mean; band: model range")
    fig.text(.5, .03, "Descriptive model range, not a confidence interval.", ha="center", fontsize=9)
    save(fig, "monthly_frequency_nodes_5_71_100.png")

    persistence = pd.read_csv(SOM / "35" / "35_ensamble_acuerdo.csv")
    fig, axes = plt.subplots(3, 1, figsize=(6.5, 8), layout="constrained")
    metrics = [("frecuencia_pct", "Record frequency", "percentage points"),
               ("periodos_anio", "Number of periods per year", "periods/year"),
               ("persistencia_media_h", "Mean period duration", "hours")]
    for ax, (metric, title, unit) in zip(axes, metrics):
        for scenario, offset in [("Mid RCP8.5", -.14), ("End RCP8.5", .14)]:
            sub = (persistence[(persistence.escenario == scenario) &
                               (persistence.metrica == metric)]
                   .set_index("SOM_nodo").loc[[71, 100, 5]])
            y = np.arange(3) + offset
            ax.hlines(y, sub.Delta_min, sub.Delta_max, color=COLORS[scenario], lw=2)
            ax.scatter(sub.Delta_media, y, marker="D", color=COLORS[scenario],
                       label=scenario, zorder=3)
        ax.axvline(0, color=".4", ls="--", lw=1)
        ax.set(title=title, yticks=range(3), yticklabels=["Node 71", "Node 100", "Node 5"],
               xlabel=f"Change from Historical ({unit})")
        ax.invert_yaxis()
        ax.grid(axis="x", alpha=.2)
    axes[0].legend(ncol=2, fontsize=9)
    save(fig, "persistence_changes_selected_nodes.pdf")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh-figures", action="store_true")
    args = parser.parse_args()
    if OUT.exists() and any(OUT.iterdir()) and not args.refresh_figures:
        raise FileExistsError(f"Review existing figures before rerunning: {OUT}")
    OUT.mkdir(parents=True, exist_ok=True)
    foundational_figures()
    climate_figures()
    temporal_figures()
    print(f"English report figures saved to {OUT}")


if __name__ == "__main__":
    main()
