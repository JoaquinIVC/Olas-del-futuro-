"""English figures for the current Overleaf update.

Replots saved results from codes 41, 44 and 45 and copies the six existing
English temporal figures from code 39. No PCA or SOM is fitted here.
"""

from pathlib import Path
import hashlib
import json
import shutil

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
SOM = BASE / "data" / "processed" / "som"
ROOT = BASE / "output" / "overleaf" / "Figuras_ingles_nuevas_20261026"
OUT = ROOT / "figuras_ingles_nuevas"
MODELS = ["Access1.0", "CMCC-CM", "EC-EARTH", "MIROC5", "MRI-CGCM3"]
SCENARIOS = ["Historical", "Mid RCP8.5", "End RCP8.5"]
FUTURES = SCENARIOS[1:]
YEARS = {"Historical": (1985, 2004), "Mid RCP8.5": (2026, 2045),
         "End RCP8.5": (2081, 2100)}
COLORS = {"Historical": "#2864a0", "Mid RCP8.5": "#dc8d22",
          "End RCP8.5": "#b43c52"}
SIZE = 10


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_csv(path, inputs):
    if not path.is_file():
        raise FileNotFoundError(path)
    inputs[str(path.relative_to(BASE))] = sha256(path)
    return pd.read_csv(path)


def slug(value):
    return "".join(c if c.isalnum() or c in "-_" else "_" for c in value)


def model_folder(model, scenario):
    return SOM / "41" / "10x10" / slug(model) / slug(scenario)


def u_matrix(weights):
    result = np.zeros((SIZE, SIZE))
    for row in range(SIZE):
        for col in range(SIZE):
            result[row, col] = np.mean([
                np.linalg.norm(weights[row, col] - weights[r, c])
                for r in range(max(0, row - 1), min(SIZE, row + 2))
                for c in range(max(0, col - 1), min(SIZE, col + 2))
                if (r, c) != (row, col)])
    return result


def plot_independent_maps(inputs):
    matrices = {"u": {}, "hm0": {}}
    for model in MODELS:
        for scenario in SCENARIOS:
            folder = model_folder(model, scenario)
            weights_path = folder / "41_pesos.npy"
            inputs[str(weights_path.relative_to(BASE))] = sha256(weights_path)
            matrices["u"][(model, scenario)] = u_matrix(np.load(weights_path))
            prototypes = read_csv(folder / "41_prototipos.csv", inputs)
            matrices["hm0"][(model, scenario)] = (prototypes.sort_values("SOM_nodo")
                                                   ["Hm0 [m]"].to_numpy()
                                                   .reshape(SIZE, SIZE))
    specs = [
        ("u", "viridis", "Mean distance between neighboring prototypes (Historical PCA space)",
         "43_u_matrix_independent_10x10_en.png"),
        ("hm0", "YlOrRd", "Prototype Hm0 (m)",
         "43_hm0_independent_10x10_en.png"),
    ]
    for kind, cmap, label, name in specs:
        values = matrices[kind]
        stack = np.array([values[(m, s)] for m in MODELS for s in SCENARIOS])
        fig, axes = plt.subplots(5, 3, figsize=(12.8, 17.5), constrained_layout=True)
        for row, model in enumerate(MODELS):
            for col, scenario in enumerate(SCENARIOS):
                ax = axes[row, col]
                image = ax.imshow(values[(model, scenario)], cmap=cmap,
                                  vmin=float(stack.min()), vmax=float(stack.max()))
                ax.set_title(scenario, fontsize=10)
                ax.set_xticks([])
                ax.set_yticks([])
                if col == 0:
                    ax.set_ylabel(model, fontsize=10)
        fig.colorbar(image, ax=axes, location="right", shrink=.53, label=label)
        fig.savefig(OUT / name, dpi=200)
        plt.close(fig)


def plot_model_changes_and_agreement(inputs):
    folder = SOM / "41" / "10x10" / "comparaciones"
    changes = read_csv(folder / "41_cambios_referencia_por_modelo.csv", inputs)
    assert len(changes) == 10 * SIZE * SIZE
    limit = float(changes.Delta_pp.abs().max())
    fig, axes = plt.subplots(5, 2, figsize=(10.8, 17.5), constrained_layout=True)
    for row, model in enumerate(MODELS):
        for col, scenario in enumerate(FUTURES):
            subset = changes[(changes.modelo == model) &
                             (changes.escenario == scenario)].sort_values("SOM_nodo")
            ax = axes[row, col]
            image = ax.imshow(subset.Delta_pp.to_numpy().reshape(SIZE, SIZE),
                              cmap="RdBu_r", vmin=-limit, vmax=limit)
            ax.set_title(f"{scenario} minus Historical", fontsize=10)
            ax.set_xticks([])
            ax.set_yticks([])
            if col == 0:
                ax.set_ylabel(model, fontsize=10)
    fig.colorbar(image, ax=axes, location="right", shrink=.55,
                 label="Change in node frequency (percentage points)")
    fig.savefig(OUT / "43_model_changes_historical_reference_10x10_en.png", dpi=200)
    plt.close(fig)

    ensemble = read_csv(folder / "41_ensamble_referencia_multimodelo.csv", inputs)
    agreement = read_csv(folder / "41_acuerdo_referencia_multimodelo.csv", inputs)
    assert len(ensemble) == len(agreement) == 2 * SIZE * SIZE
    limit = float(ensemble.Delta_media_pp.abs().max())
    fig, axes = plt.subplots(2, 2, figsize=(10.5, 9.5), constrained_layout=True)
    for col, scenario in enumerate(FUTURES):
        mean = (ensemble[ensemble.escenario == scenario].sort_values("SOM_nodo")
                .Delta_media_pp.to_numpy().reshape(SIZE, SIZE))
        count = (agreement[agreement.escenario == scenario].sort_values("SOM_nodo")
                 .aumento.to_numpy().reshape(SIZE, SIZE))
        mean_image = axes[0, col].imshow(mean, cmap="RdBu_r", vmin=-limit, vmax=limit)
        count_image = axes[1, col].imshow(count, cmap="YlGnBu", vmin=0, vmax=5)
        axes[0, col].set_title(f"{scenario} minus Historical")
        axes[1, col].set_title(f"Models with an increase: {scenario}")
        for row in range(2):
            axes[row, col].set_xticks([])
            axes[row, col].set_yticks([])
    fig.colorbar(mean_image, ax=axes[0, :], shrink=.75,
                 label="Mean change (percentage points)")
    fig.colorbar(count_image, ax=axes[1, :], shrink=.75,
                 label="Number of models (out of 5)")
    fig.savefig(OUT / "43_ensemble_agreement_historical_reference_10x10_en.png", dpi=220)
    plt.close(fig)


def selected_nodes(changes):
    end = changes[changes.escenario == "End RCP8.5"]
    mean = end.groupby("SOM_nodo").Delta_pp.mean().sort_values()
    nodes = [int(mean.index[-1]), int(mean.index[0])]
    third = mean.abs().sort_values(ascending=False).index.difference(nodes, sort=False)[0]
    nodes.append(int(third))
    return nodes


def plot_temporal_reference(inputs):
    source = SOM / "44" / "10x10" / "multimodelo"
    annual = read_csv(source / "44_frecuencia_anual.csv", inputs)
    monthly = read_csv(source / "44_resumen_mensual.csv", inputs)
    changes = read_csv(SOM / "41" / "10x10" / "comparaciones" /
                       "41_cambios_referencia_multimodelo.csv", inputs)
    nodes = selected_nodes(changes)
    assert nodes == [28, 91, 71], f"Unexpected selected nodes: {nodes}"
    fig, axes = plt.subplots(3, 3, figsize=(14, 8.5), constrained_layout=True)
    for row, node in enumerate(nodes):
        for col, scenario in enumerate(SCENARIOS):
            ax = axes[row, col]
            subset = annual[(annual.SOM_nodo == node) &
                            (annual.escenario == scenario)]
            for model in MODELS:
                one = subset[subset.modelo == model].sort_values("Ano")
                ax.plot(one.Ano, one.Porcentaje, color=COLORS[scenario], alpha=.25)
            average = subset.groupby("Ano").Porcentaje.mean().sort_index()
            ax.plot(average.index, average, color=COLORS[scenario], linewidth=2.2)
            ax.set(title=f"Node {node} | {scenario}",
                   ylabel="Frequency (%)" if col == 0 else "",
                   xlabel="Year" if row == 2 else "")
            first, last = YEARS[scenario]
            ax.set_xlim(first, last)
            ax.set_xticks([first, first + 5, first + 10, first + 15, last])
            ax.grid(alpha=.2)
        upper = max(axes[row, col].get_ylim()[1] for col in range(3))
        for col in range(3):
            axes[row, col].set_ylim(0, upper)
    fig.suptitle("Annual frequency | common Historical reference | 10 × 10\n"
                 "Thin lines: individual models; thick line: five-model mean")
    fig.savefig(OUT / "44_annual_frequency_historical_reference_10x10_en.png", dpi=180)
    plt.close(fig)

    fig, axes = plt.subplots(3, 1, figsize=(11, 8), sharex=True, constrained_layout=True)
    for ax, node in zip(axes, nodes):
        for scenario in SCENARIOS:
            subset = monthly[(monthly.SOM_nodo == node) &
                             (monthly.escenario == scenario)]
            values = subset.pivot(index="Mes", columns="modelo",
                                  values="frecuencia_mensual_pct")
            ax.plot(values.index, values.mean(axis=1), marker="o", markersize=3,
                    color=COLORS[scenario], label=scenario)
            ax.fill_between(values.index, values.min(axis=1), values.max(axis=1),
                            color=COLORS[scenario], alpha=.12)
        ax.set(title=f"Node {node}", ylabel="Frequency (%)", ylim=(0, None))
        ax.grid(alpha=.2)
    axes[0].legend(ncol=3)
    axes[-1].set_xticks(range(1, 13),
                        ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                         "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
    fig.suptitle("Monthly cycle | common Historical reference | 10 × 10\n"
                 "Line: five-model mean; band: model range (not a confidence interval)")
    fig.savefig(OUT / "44_monthly_cycle_historical_reference_10x10_en.png", dpi=180)
    plt.close(fig)
    return nodes


def plot_grid_synthesis(inputs):
    table = read_csv(SOM / "45" / "45_redistribucion_modelo.csv", inputs)
    assert len(table) == 30
    fig, ax = plt.subplots(figsize=(8.4, 5.2))
    grids = ["5x5", "7x7", "10x10"]
    offsets = {"Mid RCP8.5": -.17, "End RCP8.5": .17}
    for scenario in FUTURES:
        means = []
        for index, grid in enumerate(grids):
            values = (table[(table.malla == grid) & (table.escenario == scenario)]
                      .set_index("modelo").loc[MODELS, "redistribucion_pp"].to_numpy())
            x = index + offsets[scenario]
            ax.scatter(x + np.linspace(-.055, .055, len(values)), values,
                       color=COLORS[scenario], alpha=.45, s=24, zorder=3)
            means.append(values.mean())
        ax.plot(np.arange(3) + offsets[scenario], means, color=COLORS[scenario],
                marker="D", markersize=8, linewidth=2.2, label=scenario)
    ax.set(xticks=np.arange(3), xticklabels=["5×5", "7×7", "10×10"],
           xlabel="Grid of the common Historical reference",
           ylabel="Redistribution of node frequency (percentage points)",
           title="Change in SOM-state distribution relative to Historical")
    ax.set_ylim(0, None)
    ax.grid(axis="y", alpha=.25)
    ax.legend(title="Scenario")
    fig.text(.5, .01,
             "Dots: models; diamonds: five-model mean. Magnitudes depend on grid resolution.",
             ha="center", fontsize=9)
    fig.tight_layout(rect=(0, .04, 1, 1))
    fig.savefig(OUT / "45_redistribution_across_grids_en.png", dpi=200)
    plt.close(fig)


def copy_existing_temporal_figures(inputs):
    source = BASE / "output" / "paper" / "figuras_temporales_tres_mallas_en"
    for size in (5, 7, 10):
        for kind in ("annual", "monthly"):
            name = f"39_{kind}_selected_{size}x{size}.png"
            original = source / f"{size}x{size}" / name
            if not original.is_file():
                raise FileNotFoundError(original)
            inputs[str(original.relative_to(BASE))] = sha256(original)
            shutil.copy2(original, OUT / name.replace(".png", "_en.png"))


def main():
    if ROOT.exists():
        raise FileExistsError(f"Output already exists; review before rerunning: {ROOT}")
    OUT.mkdir(parents=True)
    inputs = {}
    plot_independent_maps(inputs)
    plot_model_changes_and_agreement(inputs)
    nodes = plot_temporal_reference(inputs)
    plot_grid_synthesis(inputs)
    copy_existing_temporal_figures(inputs)
    outputs = {p.name: sha256(p) for p in sorted(OUT.glob("*.png"))}
    assert len(outputs) == 13, f"Expected 13 figures, got {len(outputs)}"
    trace = {"script": str(Path(__file__).relative_to(BASE)),
             "script_sha256": sha256(Path(__file__)),
             "input_sha256": inputs, "figure_sha256": outputs,
             "selected_nodes_current_10x10": nodes,
             "historical_reference_figures": 7,
             "existing_three_grid_temporal_figures": 6,
             "pca_or_som_retrained": False,
             "note": "Code 39 figures use the earlier global SOM; code 43-45 figures use the Historical-reference experiment. Do not equate their node IDs."}
    (ROOT / "47_traceability.json").write_text(
        json.dumps(trace, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {len(outputs)} English figures to {OUT}")


if __name__ == "__main__":
    main()
