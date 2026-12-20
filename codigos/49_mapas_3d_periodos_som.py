"""Dibuja períodos de oleaje y persistencia sobre el SOM Historical común."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.ticker import MaxNLocator
import numpy as np
import pandas as pd


BASE = Path(__file__).resolve().parent.parent
SOM = BASE / "data" / "processed" / "som"
OUT = SOM / "mapas_3d_periodos_10x10"
NODES = pd.Index(range(1, 101), name="SOM_nodo")
SCENARIOS = ["Historical", "Mid RCP8.5", "End RCP8.5"]
PERIODS = ["Tz [s]", "Tm10 [s]", "Tm01 [s]"]


def draw_map(frames, titles, title, subtitle, unit, cmap, footer, target):
    col, row = np.meshgrid(np.arange(10), np.arange(10))
    levels = np.stack([frame.to_numpy().reshape(10, 10) for frame in frames])
    limits = Normalize(np.floor(levels.min()), np.ceil(levels.max()))
    fig = plt.figure(figsize=(16, 6.35), facecolor="white")
    grid = fig.add_gridspec(1, 3, left=.025, right=.915, bottom=.16, top=.79, wspace=.08)
    for index, (height, panel_title) in enumerate(zip(levels, titles)):
        ax = fig.add_subplot(grid[0, index], projection="3d")
        ax.plot_surface(col, row, height, cmap=cmap, norm=limits, shade=False,
                        linewidth=.38, edgecolor="#485563", antialiased=True)
        ax.scatter(col, row, height, s=4, c="#132538", depthshade=False)
        ax.set(xlabel="Columna SOM", ylabel="Fila SOM",
               xlim=(0, 9), ylim=(9, 0), zlim=(limits.vmin, limits.vmax),
               xticks=[0, 3, 6, 9], yticks=[0, 3, 6, 9])
        ax.zaxis.set_major_locator(MaxNLocator(5, integer=True))
        ax.set_box_aspect((1, 1, .66))
        ax.tick_params(labelsize=9, pad=1)
        ax.view_init(elev=30, azim=-58)
        ax.set_title(panel_title, fontweight="bold", fontsize=16, pad=5)
        for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
            axis.pane.set_facecolor("#f3f6f9")

    color_ax = fig.add_axes([.925, .267, .013, .43])
    scale = fig.colorbar(plt.cm.ScalarMappable(norm=limits, cmap=cmap), cax=color_ax)
    scale.set_label(unit)
    scale.outline.set_visible(False)
    fig.text(.055, .945, title, va="top", fontsize=24, color="#16263b", weight="bold")
    fig.text(.055, .875, subtitle, va="top", fontsize=13, color="#425570")
    fig.text(.055, .085, footer, va="top", fontsize=11, color="#425570")
    fig.savefig(target, dpi=220)
    plt.close(fig)


def main():
    prototypes = pd.read_csv(SOM / "41/10x10/MULTIMODEL/Historical/41_prototipos.csv")
    prototypes = prototypes.set_index("SOM_nodo").sort_index()
    if not prototypes.index.equals(NODES) or not np.isfinite(prototypes[PERIODS]).all().all():
        raise ValueError("Los prototipos deben contener los 100 nodos y períodos válidos.")

    durations = pd.read_csv(SOM / "44/10x10/multimodelo/44_persistencia.csv")
    keys = ["escenario", "SOM_nodo"]
    expected = pd.MultiIndex.from_product([SCENARIOS, NODES], names=keys)
    if (durations.duplicated([*keys, "modelo"]).any()
            or set(durations.escenario) != set(SCENARIOS)
            or durations.modelo.nunique() != 5
            or not np.isfinite(durations.persistencia_media_h).all()
            or not durations.groupby(keys).modelo.nunique().reindex(expected).eq(5).all()):
        raise ValueError("Se requieren cinco duraciones medias válidas por escenario y nodo.")
    means = durations.groupby(keys).persistencia_media_h.mean().reindex(expected)

    OUT.mkdir(exist_ok=True)
    draw_map([prototypes[column] for column in PERIODS], ["Tz", "Tm10", "Tm01"],
             "Períodos del oleaje por nodo SOM", "Referencia Historical común 10×10 · 100 prototipos",
             "Período [s]", "viridis", "Fuente: prototipos reconstruidos del código 41."
             "  Los ejes de la cuadrícula indican la posición del nodo en el SOM.",
             OUT / "periodos_oleaje_som_10x10.png")
    draw_map([means.loc[scenario] for scenario in SCENARIOS], SCENARIOS,
             "Duración media de los estados por nodo SOM",
             "Referencia Historical común 10×10 · media de cinco modelos con igual peso",
             "Duración [h]", "cividis", "Fuente: persistencia del código 44."
             "  Cada tramo reúne registros consecutivos del mismo nodo con paso de tres horas.",
             OUT / "persistencia_som_10x10.png")
    print(OUT)


if __name__ == "__main__":
    main()
