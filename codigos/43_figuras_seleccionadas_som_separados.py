"""Figuras en español para revisar el nuevo experimento SOM (códigos 41-42).

No entrena SOM ni modifica resultados anteriores. Las U-Matrix y los mapas
físicos se muestran con una escala común, pero sus nodos no están alineados
entre entrenamientos independientes.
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
SOM = BASE / "data" / "processed" / "som" / "41"
OUT = SOM / "figuras_seleccionadas_es"
MODELS = ["Access1.0", "CMCC-CM", "EC-EARTH", "MIROC5", "MRI-CGCM3"]
SCENARIOS = ["Historical", "Mid RCP8.5", "End RCP8.5"]
FUTURES = SCENARIOS[1:]
SIZE = 10


def slug(value):
    return "".join(c if c.isalnum() or c in "-_" else "_" for c in value)


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def group_dir(model, scenario):
    return SOM / "10x10" / slug(model) / slug(scenario)


def u_matrix(weights):
    result = np.zeros((SIZE, SIZE))
    for r in range(SIZE):
        for c in range(SIZE):
            result[r, c] = np.mean([
                np.linalg.norm(weights[r, c] - weights[rr, cc])
                for rr in range(max(0, r - 1), min(SIZE, r + 2))
                for cc in range(max(0, c - 1), min(SIZE, c + 2))
                if (rr, cc) != (r, c)])
    return result


def format_panels(matrices, filenames, cmap, label):
    stack = np.array([matrices[(m, s)] for m in MODELS for s in SCENARIOS])
    vmin, vmax = float(stack.min()), float(stack.max())
    fig, axes = plt.subplots(5, 3, figsize=(12.8, 17.5), constrained_layout=True)
    for r, model in enumerate(MODELS):
        for c, scenario in enumerate(SCENARIOS):
            ax = axes[r, c]
            im = ax.imshow(matrices[(model, scenario)], cmap=cmap, vmin=vmin, vmax=vmax)
            ax.set_title(scenario, fontsize=10)
            ax.set_xticks([])
            ax.set_yticks([])
            if c == 0:
                ax.set_ylabel(model, fontsize=10)
    fig.colorbar(im, ax=axes, location="right", shrink=.53, label=label)
    fig.savefig(OUT / filenames, dpi=200)
    plt.close(fig)
    for model in MODELS:
        fig, axes = plt.subplots(1, 3, figsize=(13, 4.6), constrained_layout=True)
        for ax, scenario in zip(axes, SCENARIOS):
            im = ax.imshow(matrices[(model, scenario)], cmap=cmap, vmin=vmin, vmax=vmax)
            ax.set_title(scenario)
            ax.set_xticks([])
            ax.set_yticks([])
        fig.colorbar(im, ax=axes, location="right", shrink=.75, label=label)
        fig.savefig(OUT / f"43_{filenames[:-4]}_{slug(model)}.png", dpi=220)
        plt.close(fig)


def changes_by_model():
    data = pd.read_csv(SOM / "10x10" / "comparaciones" /
                       "41_cambios_referencia_por_modelo.csv")
    limit = float(data.Delta_pp.abs().max())
    fig, axes = plt.subplots(5, 2, figsize=(10.8, 17.5), constrained_layout=True)
    for r, model in enumerate(MODELS):
        for c, scenario in enumerate(FUTURES):
            values = (data[(data.modelo == model) & (data.escenario == scenario)]
                      .sort_values("SOM_nodo").Delta_pp.to_numpy().reshape(SIZE, SIZE))
            ax = axes[r, c]
            im = ax.imshow(values, cmap="RdBu_r", vmin=-limit, vmax=limit)
            ax.set_title(f"{scenario} − Historical", fontsize=10)
            ax.set_xticks([])
            ax.set_yticks([])
            if c == 0:
                ax.set_ylabel(model, fontsize=10)
    fig.colorbar(im, ax=axes, location="right", shrink=.55,
                 label="Cambio de frecuencia [puntos porcentuales]")
    fig.savefig(OUT / "43_cambio_por_modelo_referencia_historica_10x10.png", dpi=200)
    plt.close(fig)


def ensemble_and_agreement():
    folder = SOM / "10x10" / "comparaciones"
    ens = pd.read_csv(folder / "41_ensamble_referencia_multimodelo.csv")
    agr = pd.read_csv(folder / "41_acuerdo_referencia_multimodelo.csv")
    limit = float(ens.Delta_media_pp.abs().max())
    fig, axes = plt.subplots(2, 2, figsize=(10.5, 9.5), constrained_layout=True)
    for c, scenario in enumerate(FUTURES):
        e = (ens[ens.escenario == scenario].sort_values("SOM_nodo")
             .Delta_media_pp.to_numpy().reshape(SIZE, SIZE))
        a = (agr[agr.escenario == scenario].sort_values("SOM_nodo")
             .aumento.to_numpy().reshape(SIZE, SIZE))
        im1 = axes[0, c].imshow(e, cmap="RdBu_r", vmin=-limit, vmax=limit)
        im2 = axes[1, c].imshow(a, cmap="YlGnBu", vmin=0, vmax=5)
        axes[0, c].set_title(f"{scenario} − Historical")
        axes[1, c].set_title(f"Modelos con aumento: {scenario}")
        for r in range(2):
            axes[r, c].set_xticks([])
            axes[r, c].set_yticks([])
    fig.colorbar(im1, ax=axes[0, :], shrink=.75,
                 label="Cambio medio [puntos porcentuales]")
    fig.colorbar(im2, ax=axes[1, :], shrink=.75,
                 label="Número de modelos [de 5]")
    fig.savefig(OUT / "43_ensamble_y_acuerdo_referencia_historica_10x10.png", dpi=220)
    plt.close(fig)


def selected_nodes():
    folder = SOM / "10x10" / "comparaciones"
    ens = pd.read_csv(folder / "41_ensamble_referencia_multimodelo.csv")
    agr = pd.read_csv(folder / "41_acuerdo_referencia_multimodelo.csv")
    pro = pd.read_csv(group_dir("MULTIMODEL", "Historical") / "41_prototipos.csv")
    freq = pd.read_csv(folder / "41_frecuencias_referencia_multimodelo.csv")
    end = ens[ens.escenario == "End RCP8.5"]
    selected = pd.concat([end.nlargest(3, "Delta_media_pp"),
                          end.nsmallest(3, "Delta_media_pp")])
    chosen = selected[["SOM_nodo", "Delta_media_pp"]].merge(
        agr[agr.escenario == "End RCP8.5"][
            ["SOM_nodo", "aumento", "disminucion"]], on="SOM_nodo").merge(
                pro, on="SOM_nodo")
    mean_freq = (freq.groupby(["SOM_nodo", "escenario"]).Porcentaje.mean()
                 .unstack().reset_index())
    chosen = chosen.merge(mean_freq, on="SOM_nodo")
    chosen.to_csv(OUT / "43_nodos_referencia_historica_seleccionados.csv",
                  index=False, encoding="utf-8-sig")


def main():
    if OUT.exists():
        raise FileExistsError(f"No se sobreescribe {OUT}")
    OUT.mkdir()
    umatrix = {}
    hm0 = {}
    for model in MODELS:
        for scenario in SCENARIOS:
            path = group_dir(model, scenario)
            umatrix[(model, scenario)] = u_matrix(np.load(path / "41_pesos.npy"))
            hm0[(model, scenario)] = (pd.read_csv(path / "41_prototipos.csv")
                                       .sort_values("SOM_nodo")["Hm0 [m]"]
                                       .to_numpy().reshape(SIZE, SIZE))
    format_panels(umatrix, "43_u_matrix_separadas_10x10.png", "viridis",
                  "Distancia media entre prototipos vecinos [espacio PCA]")
    format_panels(hm0, "43_hm0_prototipos_separados_10x10.png", "YlOrRd",
                  "Hm0 del prototipo [m]")
    changes_by_model()
    ensemble_and_agreement()
    selected_nodes()
    trace = {"script_sha256": sha256(Path(__file__)),
             "training": False, "grid": "10x10", "models": MODELS,
             "warning": "Panels of independently trained SOMs do not align node identities."}
    (OUT / "43_trazabilidad.json").write_text(json.dumps(trace, indent=2), encoding="utf-8")
    print(f"Figuras guardadas en {OUT}")


if __name__ == "__main__":
    main()
