"""Repeat climate-frequency analysis on the three already trained SOM grids.

This script reuses the validated PCA transform and the SOM weights from code 29.
It does not fit PCA or train a SOM. Run once from any working directory with:
    python codigos/37_figuras_ingles_mallas_SOM.py
Outputs are written only to data/processed/som/37/.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
SOM = BASE / "data" / "processed" / "som"
OUT = SOM / "37"
FIG = OUT / "figures_en"
SOURCE = BASE / "data" / "processed" / "database oleaje viento valparaiso.csv"
MODELS = ["Access1.0", "CMCC-CM", "EC-EARTH", "MIROC5", "MRI-CGCM3"]
SCENARIOS = ["Historical", "Mid RCP8.5", "End RCP8.5"]
PHYSICAL = ["Hm0 [m]", "Tpeak [s]", "PWD [ N]", "MWD [ N]",
            "Tz [s]", "Tm10 [s]", "Tm01 [s]", "windspeed", "winddir"]
MATH = ["Hm0 [m]", "Tpeak [s]", "Tz [s]", "Tm10 [s]", "Tm01 [s]",
        "windspeed", "PWD_sin", "PWD_cos", "MWD_sin", "MWD_cos",
        "winddir_sin", "winddir_cos"]
TOL = 1e-12  # Floating-point tolerance in percentage points, not a physical threshold.


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def slug(text):
    return re.sub(r"[^A-Za-z0-9_-]", "_", text)


def scores_and_metadata():
    cols = ["fecha", "modelo", "escenario", *PHYSICAL]
    frame = pd.read_csv(SOURCE, usecols=cols)
    valid = frame[PHYSICAL].notna().all(axis=1)
    require(len(frame) == 876560 and valid.sum() == 876551,
            "Unexpected source size or missing-value pattern.")
    data = frame.loc[valid].reset_index(drop=True)
    require(set(data.modelo) == set(MODELS) and set(data.escenario) == set(SCENARIOS),
            "Unexpected model or scenario labels.")
    params = pd.read_csv(SOM / "28" / "28_parametros_preprocesamiento.csv").set_index("variable").loc[MATH]
    raw = np.column_stack([
        *(data[name].to_numpy(dtype=float) for name in MATH[:6]),
        *(trig(np.deg2rad(data[name].to_numpy(dtype=float)))
          for name in ["PWD [ N]", "MWD [ N]", "winddir"]
          for trig in (np.sin, np.cos)),
    ])
    weighted = (raw - params.media.to_numpy()) / params.desviacion.to_numpy()
    weighted *= params.factor_peso.to_numpy()
    components = np.load(SOM / "28" / "28_componentes_PCA.npy")
    center = np.load(SOM / "28" / "28_media_PCA.npy")
    scores = (weighted - center) @ components.T
    require(scores.shape == (876551, 8) and np.isfinite(scores).all(),
            "Unexpected PCA score matrix.")
    return data[["fecha", "modelo", "escenario"]], scores


def assign(scores, weights, size):
    require(weights.shape == (size, size, 8), "Unexpected SOM weight shape.")
    flat = weights.reshape(size * size, 8)
    w2 = np.sum(flat * flat, axis=1)
    bmu = np.empty(len(scores), dtype=np.int16)
    for start in range(0, len(scores), 5000):
        end = min(start + 5000, len(scores))
        x = scores[start:end]
        distance2 = np.sum(x * x, axis=1)[:, None] + w2[None, :] - 2 * x @ flat.T
        bmu[start:end] = np.argmin(distance2, axis=1) + 1
    return bmu


def frequency_tables(metadata, bmu, size):
    assigned = metadata.copy()
    assigned["SOM_nodo"] = bmu
    nodes = np.arange(1, size * size + 1)
    idx = pd.MultiIndex.from_product([MODELS, SCENARIOS, nodes],
                                     names=["modelo", "escenario", "SOM_nodo"])
    freq = (assigned.groupby(["modelo", "escenario", "SOM_nodo"]).size()
            .reindex(idx, fill_value=0).rename("N_registros").reset_index())
    freq["N_total"] = freq.groupby(["modelo", "escenario"]).N_registros.transform("sum")
    freq["Porcentaje"] = 100 * freq.N_registros / freq.N_total
    require(np.allclose(freq.groupby(["modelo", "escenario"]).Porcentaje.sum(), 100),
            "Frequencies do not sum to 100%. ")
    wide = freq.pivot(index=["modelo", "SOM_nodo"], columns="escenario", values="Porcentaje")
    pieces = []
    for future in SCENARIOS[1:]:
        part = wide[["Historical", future]].reset_index().rename(
            columns={"Historical": "Frecuencia_Historical_pct", future: "Frecuencia_futura_pct"})
        part["escenario"] = future
        part["Delta_pp"] = part.Frecuencia_futura_pct - part.Frecuencia_Historical_pct
        pieces.append(part)
    changes = pd.concat(pieces, ignore_index=True)
    require(np.allclose(changes.groupby(["modelo", "escenario"]).Delta_pp.sum(), 0,
                            rtol=0, atol=1e-10), "Changes do not sum to zero.")
    ensemble = (changes.groupby(["escenario", "SOM_nodo"]).Delta_pp
                .agg(N_modelos="count", Delta_media_pp="mean", Delta_mediana_pp="median",
                     Desviacion_modelos_pp="std", Delta_min_pp="min", Delta_max_pp="max")
                .reset_index())
    require((ensemble.N_modelos == 5).all(), "Incomplete ensemble.")
    signed = changes.assign(N_aumento=(changes.Delta_pp > TOL).astype(int),
                            N_disminucion=(changes.Delta_pp < -TOL).astype(int),
                            N_sin_cambio=(changes.Delta_pp.abs() <= TOL).astype(int))
    agreement = (signed.groupby(["escenario", "SOM_nodo"])
                 [["N_aumento", "N_disminucion", "N_sin_cambio"]].sum().reset_index())
    agreement = agreement.merge(ensemble[["escenario", "SOM_nodo", "Delta_media_pp"]],
                                on=["escenario", "SOM_nodo"], validate="one_to_one")
    agreement["N_mismo_signo_ensamble"] = np.where(
        agreement.Delta_media_pp > TOL, agreement.N_aumento,
        np.where(agreement.Delta_media_pp < -TOL, agreement.N_disminucion,
                 agreement.N_sin_cambio))
    require((agreement[["N_aumento", "N_disminucion", "N_sin_cambio"]].sum(axis=1) == 5).all(),
            "Agreement counts do not sum to five.")
    return assigned, freq, changes, ensemble, agreement


def panel(ax, values, size, title, cmap, vmin=None, vmax=None, norm=None):
    grid = np.asarray(values).reshape(size, size)
    image = ax.imshow(grid, origin="upper", cmap=cmap, vmin=vmin, vmax=vmax, norm=norm)
    font = 9 if size == 5 else (7 if size == 7 else 5.5)
    for row in range(size):
        for col in range(size):
            color = image.cmap(image.norm(grid[row, col]))
            luminance = np.dot(color[:3], [0.2126, 0.7152, 0.0722])
            ax.text(col, row, str(row * size + col + 1), ha="center", va="center",
                    fontsize=font, color="black" if luminance > 0.5 else "white")
    ax.set(title=title, xlabel="SOM column", ylabel="SOM row",
           xticks=range(size), yticks=range(size))
    ax.tick_params(labelsize=8)
    return image


def save_map(values, size, title, label, path, cmap, vmin=None, vmax=None, norm=None,
             note=None, ticks=None):
    fig, ax = plt.subplots(figsize=(7.4, 6.7))
    fig.subplots_adjust(left=.10, right=.84, bottom=.17, top=.90)
    image = panel(ax, values, size, title, cmap, vmin, vmax, norm)
    fig.colorbar(image, ax=ax, shrink=.8, pad=.02, label=label, ticks=ticks)
    if note:
        fig.text(.5, .045, textwrap.fill(note, width=88), ha="center", va="center",
                 fontsize=8)
    fig.savefig(path, dpi=220)
    plt.close(fig)


def make_figures(freq, changes, ensemble, agreement, size):
    folder = FIG / f"{size}x{size}"
    folder.mkdir(parents=True, exist_ok=True)
    nodes = np.arange(1, size * size + 1)
    freq_max = freq.Porcentaje.max()
    delta_max = changes.Delta_pp.abs().max()
    ensemble_max = ensemble.Delta_media_pp.abs().max()
    for model in MODELS:
        for scenario in SCENARIOS:
            values = (freq[(freq.modelo == model) & (freq.escenario == scenario)]
                      .set_index("SOM_nodo").loc[nodes, "Porcentaje"])
            save_map(values, size, f"{model} | {scenario} | {size} x {size} SOM",
                     "Node frequency (% of model–scenario records)",
                     folder / f"frequency_{slug(model)}_{slug(scenario)}.png",
                     "YlGnBu", 0, freq_max,
                     note="Numbers identify nodes within this grid only.")
        for future in SCENARIOS[1:]:
            values = (changes[(changes.modelo == model) & (changes.escenario == future)]
                      .set_index("SOM_nodo").loc[nodes, "Delta_pp"])
            save_map(values, size, f"{model} | {future} minus Historical | {size} x {size} SOM",
                     "Change in node frequency (percentage points)",
                     folder / f"change_{slug(model)}_{slug(future)}_minus_Historical.png",
                     "RdBu_r", -delta_max, delta_max,
                     note="Positive: more frequent in future; negative: less frequent.")
    cmap = plt.get_cmap("YlGnBu", 6)
    norm = BoundaryNorm(np.arange(-.5, 6, 1), cmap.N)
    for future in SCENARIOS[1:]:
        e = ensemble[ensemble.escenario == future].set_index("SOM_nodo").loc[nodes]
        a = agreement[agreement.escenario == future].set_index("SOM_nodo").loc[nodes]
        save_map(e.Delta_media_pp, size,
                 f"Five-model mean | {future} minus Historical | {size} x {size} SOM",
                 "Mean change (percentage points)",
                 folder / f"ensemble_change_{slug(future)}_minus_Historical.png",
                 "RdBu_r", -ensemble_max, ensemble_max,
                 note="Equal model weights. Node IDs are specific to this grid.")
        for column, direction in [("N_aumento", "increase"), ("N_disminucion", "decrease"),
                                  ("N_mismo_signo_ensamble", "mean_sign")]:
            explanation = {
                "increase": "Number of models with a positive future-minus-historical change",
                "decrease": "Number of models with a negative future-minus-historical change",
                "mean_sign": "Number of models with the sign of the five-model mean change",
            }[direction]
            save_map(a[column], size,
                     f"Sign agreement | {future} minus Historical | {size} x {size} SOM",
                     "Number of models (out of five)",
                     folder / f"agreement_{direction}_{slug(future)}_minus_Historical.png",
                     cmap, norm=norm, ticks=range(6),
                     note=explanation + ". Not a significance test.")


def verify_against_existing(size, bmu, freq, changes, ensemble, agreement):
    occupation = (pd.Series(bmu).value_counts().reindex(range(1, size * size + 1),
                                                       fill_value=0).to_numpy())
    previous = pd.read_csv(SOM / "29" / f"29_ocupacion_{size}x{size}.csv")
    require(np.array_equal(occupation, previous.N_registros.to_numpy()),
            f"BMU counts differ from code 29 for {size}x{size}.")
    if size == 10:
        ref_freq = pd.read_csv(SOM / "33" / "33_frecuencia_modelo_escenario.csv")
        joined = freq.merge(ref_freq, on=["modelo", "escenario", "SOM_nodo"],
                            suffixes=("_37", "_33"), validate="one_to_one")
        require(len(joined) == 1500 and
                np.array_equal(joined.N_registros_37, joined.N_registros_33) and
                np.allclose(joined.Porcentaje_37, joined.Porcentaje_33, atol=1e-10),
                "Code 37 frequency differs from validated code 33.")
        for name, current, keys, numeric in [
            ("33_cambios_por_modelo.csv", changes, ["modelo", "escenario", "SOM_nodo"], "Delta_pp"),
            ("33_ensemble_cambios.csv", ensemble, ["escenario", "SOM_nodo"], "Delta_media_pp"),
            ("33_acuerdo_multimodelo.csv", agreement, ["escenario", "SOM_nodo"], "N_mismo_signo_ensamble"),
        ]:
            prior = pd.read_csv(SOM / "33" / name)
            merged = current.merge(prior, on=keys, suffixes=("_37", "_33"),
                                   validate="one_to_one")
            require(len(merged) == len(current) and
                    np.allclose(merged[f"{numeric}_37"], merged[f"{numeric}_33"], atol=1e-10),
                    f"Code 37 differs from validated {name}.")
    return int((occupation > 0).sum())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh-figures", action="store_true",
                        help="Regenerate only code-37 English PNGs from code-37 CSVs")
    args = parser.parse_args()
    if args.refresh_figures:
        require(OUT.exists(), "Code 37 CSVs are missing.")
        for size in [5, 7, 10]:
            folder = OUT / f"{size}x{size}"
            tables = [pd.read_csv(folder / f"37_{label}_{size}x{size}.csv")
                      for label in ["frequencies", "model_changes", "ensemble_changes",
                                    "sign_agreement"]]
            make_figures(*tables, size)
        trace_path = OUT / "37_traceability.json"
        trace = json.loads(trace_path.read_text(encoding="utf-8"))
        trace["script_sha256"] = sha256(Path(__file__))
        trace_path.write_text(json.dumps(trace, indent=2), encoding="utf-8")
        print(f"English figures refreshed in {FIG}")
        return
    require(not OUT.exists(), "Code 37 output already exists; review it before rerunning.")
    metadata, scores = scores_and_metadata()
    OUT.mkdir(parents=True)
    trace = {"script_sha256": sha256(Path(__file__)),
             "source_sha256": sha256(SOURCE),
             "pca_components_sha256": sha256(SOM / "28" / "28_componentes_PCA.npy"),
             "pca_center_sha256": sha256(SOM / "28" / "28_media_PCA.npy"),
             "preprocessing_sha256": sha256(SOM / "28" / "28_parametros_preprocesamiento.csv"),
             "valid_records": len(metadata), "trained_new_soms": False, "grids": {}}
    for size in [5, 7, 10]:
        print(f"Assigning {size}x{size} BMUs and building climate comparisons...", flush=True)
        weights_path = SOM / "29" / f"29_pesos_SOM_{size}x{size}.npy"
        bmu = assign(scores, np.load(weights_path), size)
        assigned, freq, changes, ensemble, agreement = frequency_tables(metadata, bmu, size)
        occupied = verify_against_existing(size, bmu, freq, changes, ensemble, agreement)
        grid_out = OUT / f"{size}x{size}"
        grid_out.mkdir()
        for label, table in [("assignments", assigned), ("frequencies", freq),
                             ("model_changes", changes), ("ensemble_changes", ensemble),
                             ("sign_agreement", agreement)]:
            table.to_csv(grid_out / f"37_{label}_{size}x{size}.csv", index=False,
                         encoding="utf-8-sig")
        make_figures(freq, changes, ensemble, agreement, size)
        trace["grids"][f"{size}x{size}"] = {
            "weights_sha256": sha256(weights_path), "occupied_nodes": occupied,
            "frequency_maps": 15, "model_change_maps": 10,
            "ensemble_change_maps": 2, "agreement_maps": 6,
            "validated_against": "codes 29 and 33" if size == 10 else "code 29",
        }
        print(f"Completed {size}x{size}: {occupied} occupied nodes.", flush=True)
    (OUT / "37_traceability.json").write_text(json.dumps(trace, indent=2), encoding="utf-8")
    print(f"All outputs saved to {OUT}")


if __name__ == "__main__":
    main()
