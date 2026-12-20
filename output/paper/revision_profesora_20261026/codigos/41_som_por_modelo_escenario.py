"""SOM separados por modelo/escenario y comparaciones con referencia histórica.

El código 41 es un experimento nuevo: no modifica los productos 27--39.
Ejecutar por fases: --phase prepare, --phase train y --phase compare.
Se puede limitar train con --grids, --models y --scenarios para un piloto.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from minisom import MiniSom
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

BASE = Path(__file__).resolve().parent.parent
SOURCE = BASE / "data" / "processed" / "database oleaje viento valparaiso.csv"
OUT = BASE / "data" / "processed" / "som" / "41"
MODELS = ["Access1.0", "CMCC-CM", "EC-EARTH", "MIROC5", "MRI-CGCM3"]
SCENARIOS = ["Historical", "Mid RCP8.5", "End RCP8.5"]
PHYSICAL = ["Hm0 [m]", "Tpeak [s]", "PWD [ N]", "MWD [ N]",
            "Tz [s]", "Tm10 [s]", "Tm01 [s]", "windspeed", "winddir"]
MATH = ["Hm0 [m]", "Tpeak [s]", "Tz [s]", "Tm10 [s]", "Tm01 [s]",
        "windspeed", "PWD_sin", "PWD_cos", "MWD_sin", "MWD_cos",
        "winddir_sin", "winddir_cos"]
GRIDS = [5, 7, 10]
SEED = 42
BATCH = 5000
TOL = 1e-12


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def slug(value):
    return re.sub(r"[^A-Za-z0-9_-]", "_", value)


def group_path(size, model, scenario):
    return OUT / f"{size}x{size}" / slug(model) / slug(scenario)


def read_data():
    df = pd.read_csv(SOURCE, usecols=["fecha", "modelo", "escenario", *PHYSICAL])
    valid = df[PHYSICAL].notna().all(axis=1)
    require(len(df) == 876560 and int(valid.sum()) == 876551,
            "Tamaño o faltantes de la base definitiva inesperados.")
    df = df.loc[valid].reset_index(drop=True)
    require(set(df.modelo) == set(MODELS) and set(df.escenario) == set(SCENARIOS),
            "Modelos o escenarios inesperados.")
    counts = df.groupby(["modelo", "escenario"]).size()
    require(len(counts) == 15 and counts.between(58000, 59000).all(),
            "Algún subconjunto modelo-escenario está incompleto.")
    return df


def raw_matrix(df):
    scalars = [df[name].to_numpy(dtype=np.float64) for name in MATH[:6]]
    circular = [func(np.deg2rad(df[name].to_numpy(dtype=np.float64)))
                for name in ["PWD [ N]", "MWD [ N]", "winddir"]
                for func in (np.sin, np.cos)]
    return np.column_stack([*scalars, *circular])


def prepare():
    require(not OUT.exists(), "El directorio 41 ya existe. No se sobreescribe.")
    df = read_data()
    x = raw_matrix(df)
    historical = (df.escenario == "Historical").to_numpy()
    scaler = StandardScaler().fit(x[historical])
    factors = np.ones(12)
    factors[6:] = 1 / np.sqrt(2)
    weighted = scaler.transform(x) * factors
    pca = PCA(n_components=12, svd_solver="full").fit(weighted[historical])
    cumulative = np.cumsum(pca.explained_variance_ratio_)
    n_components = int(np.searchsorted(cumulative, .95) + 1)
    scores = pca.transform(weighted)[:, :n_components]
    require(np.isfinite(scores).all(), "Scores PCA no finitos.")
    OUT.mkdir(parents=True)
    np.save(OUT / "41_scores_pca.npy", scores)
    np.save(OUT / "41_componentes_pca.npy", pca.components_[:n_components])
    np.save(OUT / "41_media_pca.npy", pca.mean_)
    pd.DataFrame({"variable": MATH, "media_historica": scaler.mean_,
                  "desviacion_historica": scaler.scale_, "factor_peso": factors}).to_csv(
                      OUT / "41_preprocesamiento_historico.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame({"componente": np.arange(1, 13),
                  "varianza_historica_pct": 100 * pca.explained_variance_ratio_,
                  "varianza_historica_acumulada_pct": 100 * cumulative}).to_csv(
                      OUT / "41_varianza_pca_historico.csv", index=False, encoding="utf-8-sig")
    (df.groupby(["modelo", "escenario"]).size().rename("N_validos")
     .reset_index().to_csv(OUT / "41_tamanos_subconjuntos.csv", index=False,
                          encoding="utf-8-sig"))
    # Error de proyección para cada período con el PCA fijado en Historical.
    reconstructed = scores @ pca.components_[:n_components] + pca.mean_
    residual = np.sum((weighted - reconstructed) ** 2, axis=1)
    projection = (df[["modelo", "escenario"]].assign(error_cuadratico=residual)
                  .groupby(["modelo", "escenario"]).error_cuadratico
                  .agg(["mean", "median"]).reset_index())
    projection.to_csv(OUT / "41_error_proyeccion_pca.csv", index=False, encoding="utf-8-sig")
    manifest = {"source_sha256": sha256(SOURCE), "script_sha256": sha256(Path(__file__)),
                "training_for_scaler_and_pca": "Historical only, all five models",
                "valid_records": len(df), "historical_records": int(historical.sum()),
                "n_components_95pct_historical": n_components,
                "historical_variance_retained_pct": float(100 * cumulative[n_components - 1]),
                "random_seed": SEED, "grid_sizes": GRIDS,
                "training_epochs": 1, "learning_rate": .5,
                "neighborhood": "gaussian", "sigma": "grid_size / 3",
                "som_future_scenarios_pooled_in_training": False}
    (OUT / "41_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Preparación terminada: {n_components} PC retienen {100*cumulative[n_components-1]:.3f}% de Historical.", flush=True)


def load_prepared():
    require((OUT / "41_scores_pca.npy").exists(), "Ejecutar --phase prepare primero.")
    df = read_data()
    scores = np.load(OUT / "41_scores_pca.npy", mmap_mode="r")
    require(len(df) == len(scores), "La base ya no coincide con scores guardados.")
    require(sha256(SOURCE) == json.loads((OUT / "41_manifest.json").read_text(
        encoding="utf-8"))["source_sha256"], "La base cambió después de preparar PCA.")
    return df, scores


def assign(scores, weights, size, need_te=False):
    flat = weights.reshape(size * size, -1)
    w2 = np.sum(flat * flat, axis=1)
    bmu = np.empty(len(scores), dtype=np.int16)
    distances = np.empty(len(scores), dtype=np.float64)
    te_count = 0
    for start in range(0, len(scores), BATCH):
        end = min(start + BATCH, len(scores))
        xb = np.asarray(scores[start:end])
        d2 = np.maximum(np.sum(xb * xb, axis=1)[:, None] + w2[None, :]
                        - 2 * xb @ flat.T, 0)
        first = np.argmin(d2, axis=1)
        bmu[start:end] = first + 1
        distances[start:end] = np.sqrt(d2[np.arange(len(xb)), first])
        if need_te:
            # Replicar la definición de vecindad con diagonales del código 29.
            nearest_two = np.argpartition(d2, kth=1, axis=1)[:, :2]
            a, b = nearest_two[:, 0], nearest_two[:, 1]
            adjacent = ((np.abs(a // size - b // size) <= 1)
                        & (np.abs(a % size - b % size) <= 1))
            te_count += int((~adjacent).sum())
    return bmu, float(distances.mean()), te_count / len(scores) if need_te else None


def physical_prototypes(weights, size):
    pca_components = np.load(OUT / "41_componentes_pca.npy")
    pca_center = np.load(OUT / "41_media_pca.npy")
    params = pd.read_csv(OUT / "41_preprocesamiento_historico.csv").set_index("variable").loc[MATH]
    weighted = weights.reshape(size * size, -1) @ pca_components + pca_center
    raw = weighted / params.factor_peso.to_numpy()
    raw = raw * params.desviacion_historica.to_numpy() + params.media_historica.to_numpy()
    result = pd.DataFrame(raw, columns=MATH)
    result.insert(0, "SOM_nodo", np.arange(1, size * size + 1))
    for angle in ["PWD", "MWD", "winddir"]:
        result[f"{angle}_grados"] = (np.degrees(np.arctan2(
            result[f"{angle}_sin"], result[f"{angle}_cos"])) % 360)
    return result[["SOM_nodo", *MATH[:6], "PWD_grados", "MWD_grados", "winddir_grados"]]


def u_matrix(weights):
    size = weights.shape[0]
    matrix = np.empty((size, size))
    for row in range(size):
        for col in range(size):
            neighbors = [np.linalg.norm(weights[row, col] - weights[r, c])
                         for r in range(max(0, row - 1), min(size, row + 2))
                         for c in range(max(0, col - 1), min(size, col + 2))
                         if (r, c) != (row, col)]
            matrix[row, col] = np.mean(neighbors)
    return matrix


def heatmap(values, size, path, title, label, cmap="viridis", symmetric=False,
            vmin=None, vmax=None):
    values = np.asarray(values).reshape(size, size)
    if symmetric:
        limit = float(np.max(np.abs(values))) if vmax is None else vmax
        vmin, vmax = -limit, limit
    fig, ax = plt.subplots(figsize=(7.2, 6.1))
    image = ax.imshow(values, cmap=cmap, origin="upper", vmin=vmin, vmax=vmax)
    fig.colorbar(image, ax=ax, label=label)
    for r in range(size):
        for c in range(size):
            rgba = image.cmap(image.norm(values[r, c]))
            light = np.dot(rgba[:3], [.2126, .7152, .0722])
            ax.text(c, r, str(r * size + c + 1), ha="center", va="center",
                    color="black" if light > .5 else "white", fontsize=8 if size < 10 else 6)
    ax.set(title=title, xlabel="Columna SOM", ylabel="Fila SOM",
           xticks=np.arange(size), yticks=np.arange(size))
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)


def train_one(df, scores, size, model, scenario):
    path = group_path(size, model, scenario)
    if (path / "41_metricas.json").exists():
        print(f"Ya existe: {size}x{size}, {model}, {scenario}", flush=True)
        return
    require(not path.exists(), f"Carpeta parcial: {path}; revisar antes de reintentar.")
    mask = ((df.modelo == model) & (df.escenario == scenario)).to_numpy()
    x = np.asarray(scores[mask], dtype=np.float64)
    rng = np.random.default_rng(SEED)
    som = MiniSom(size, size, x.shape[1], sigma=size / 3, learning_rate=.5,
                  neighborhood_function="gaussian", random_seed=SEED)
    som.pca_weights_init(x)
    t0 = time.monotonic()
    som.train_batch(x[rng.permutation(len(x))], num_iteration=len(x), verbose=False)
    weights = som.get_weights()
    bmu, qe, te = assign(x, weights, size, need_te=True)
    occupancy = np.bincount(bmu, minlength=size * size + 1)[1:]
    path.mkdir(parents=True)
    np.save(path / "41_pesos.npy", weights)
    pd.DataFrame({"SOM_nodo": np.arange(1, size * size + 1),
                  "N_registros": occupancy,
                  "Porcentaje": 100 * occupancy / len(x)}).to_csv(
                      path / "41_ocupacion.csv", index=False, encoding="utf-8-sig")
    proto = physical_prototypes(weights, size)
    proto.to_csv(path / "41_prototipos.csv", index=False, encoding="utf-8-sig")
    heatmap(u_matrix(weights), size, path / "41_u_matrix.png",
            f"{model} | {scenario} | SOM {size}x{size}",
            "Distancia media entre prototipos vecinos")
    heatmap(proto["Hm0 [m]"], size, path / "41_mapa_hm0.png",
            f"{model} | {scenario} | Hm0 | {size}x{size}", "Hm0 del prototipo [m]")
    metrics = {"model": model, "scenario": scenario, "grid": f"{size}x{size}",
               "n_records": len(x), "qe": qe, "te": te,
               "occupied_nodes": int((occupancy > 0).sum()),
               "max_occupation_pct": float(100 * occupancy.max() / len(x)),
               "elapsed_seconds": time.monotonic() - t0,
               "weights_sha256": sha256(path / "41_pesos.npy")}
    (path / "41_metricas.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(f"Entrenado {size}x{size} {model} {scenario}: QE={qe:.4f}, TE={te:.4f}, {metrics['elapsed_seconds']:.1f}s", flush=True)


def train_pooled_historical(df, scores, size):
    path = group_path(size, "MULTIMODEL", "Historical")
    if (path / "41_metricas.json").exists():
        print(f"Ya existe: referencia multimodelo {size}x{size}", flush=True)
        return
    require(not path.exists(), f"Carpeta parcial: {path}; revisar antes de reintentar.")
    mask = (df.escenario == "Historical").to_numpy()
    x = np.asarray(scores[mask], dtype=np.float64)
    som = MiniSom(size, size, x.shape[1], sigma=size / 3, learning_rate=.5,
                  neighborhood_function="gaussian", random_seed=SEED)
    som.pca_weights_init(x)
    t0 = time.monotonic()
    som.train_batch(x[np.random.default_rng(SEED).permutation(len(x))],
                    num_iteration=len(x), verbose=False)
    weights = som.get_weights()
    bmu, qe, te = assign(x, weights, size, need_te=True)
    occupancy = np.bincount(bmu, minlength=size * size + 1)[1:]
    path.mkdir(parents=True)
    np.save(path / "41_pesos.npy", weights)
    pd.DataFrame({"SOM_nodo": np.arange(1, size * size + 1),
                  "N_registros": occupancy, "Porcentaje": 100 * occupancy / len(x)}).to_csv(
                      path / "41_ocupacion.csv", index=False, encoding="utf-8-sig")
    proto = physical_prototypes(weights, size)
    proto.to_csv(path / "41_prototipos.csv", index=False, encoding="utf-8-sig")
    heatmap(u_matrix(weights), size, path / "41_u_matrix.png",
            f"Cinco modelos Historical | SOM {size}x{size}",
            "Distancia media entre prototipos vecinos")
    heatmap(proto["Hm0 [m]"], size, path / "41_mapa_hm0.png",
            f"Cinco modelos Historical | Hm0 | {size}x{size}", "Hm0 del prototipo [m]")
    metrics = {"model": "MULTIMODEL", "scenario": "Historical", "grid": f"{size}x{size}",
               "n_records": len(x), "qe": qe, "te": te,
               "occupied_nodes": int((occupancy > 0).sum()),
               "max_occupation_pct": float(100 * occupancy.max() / len(x)),
               "elapsed_seconds": time.monotonic() - t0,
               "weights_sha256": sha256(path / "41_pesos.npy")}
    (path / "41_metricas.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(f"Entrenada referencia multimodelo {size}x{size}: {metrics['elapsed_seconds']:.1f}s", flush=True)


def frequency(assigned, size):
    nodes = np.arange(1, size * size + 1)
    index = pd.MultiIndex.from_product([MODELS, SCENARIOS, nodes],
                                       names=["modelo", "escenario", "SOM_nodo"])
    freq = (assigned.groupby(["modelo", "escenario", "SOM_nodo"]).size()
            .reindex(index, fill_value=0).rename("N_registros").reset_index())
    freq["N_total"] = freq.groupby(["modelo", "escenario"]).N_registros.transform("sum")
    freq["Porcentaje"] = 100 * freq.N_registros / freq.N_total
    require(np.allclose(freq.groupby(["modelo", "escenario"]).Porcentaje.sum(), 100),
            "La frecuencia no suma 100%.")
    return freq


def changes(freq):
    wide = freq.pivot(index=["modelo", "SOM_nodo"], columns="escenario", values="Porcentaje")
    parts = []
    for future in SCENARIOS[1:]:
        part = wide[["Historical", future]].reset_index().rename(
            columns={"Historical": "Historical_pct", future: "Futuro_pct"})
        part["escenario"] = future
        part["Delta_pp"] = part.Futuro_pct - part.Historical_pct
        parts.append(part)
    result = pd.concat(parts, ignore_index=True)
    require(np.allclose(result.groupby(["modelo", "escenario"]).Delta_pp.sum(), 0, atol=1e-10),
            "Los cambios de frecuencia no suman cero.")
    return result


def compare(df, scores, sizes):
    for size in sizes:
        folder = OUT / f"{size}x{size}" / "comparaciones"
        require(not folder.exists(), f"Ya existe {folder}; no se sobreescribe.")
        for model in MODELS:
            require((group_path(size, model, "Historical") / "41_pesos.npy").exists(),
                    f"Falta referencia Historical de {model}, {size}x{size}.")
        require((group_path(size, "MULTIMODEL", "Historical") / "41_pesos.npy").exists(),
                f"Falta referencia multimodelo {size}x{size}.")
        folder.mkdir(parents=True)
        own_assignments = []
        own_frequencies = []
        own_changes = []
        for model in MODELS:
            mask = (df.modelo == model).to_numpy()
            bmu, _, _ = assign(scores[mask], np.load(
                group_path(size, model, "Historical") / "41_pesos.npy"), size)
            assigned = df.loc[mask, ["fecha", "modelo", "escenario"]].copy()
            assigned["SOM_nodo"] = bmu
            freq = frequency_model_only(assigned, size, model)
            change = changes(freq)
            own_assignments.append(assigned)
            own_frequencies.append(freq)
            own_changes.append(change)
        pd.concat(own_assignments).to_csv(folder / "41_asignaciones_referencia_por_modelo.csv",
                                          index=False, encoding="utf-8-sig")
        pd.concat(own_frequencies).to_csv(folder / "41_frecuencias_referencia_por_modelo.csv",
                                          index=False, encoding="utf-8-sig")
        pd.concat(own_changes).to_csv(folder / "41_cambios_referencia_por_modelo.csv",
                                      index=False, encoding="utf-8-sig")
        weights = np.load(group_path(size, "MULTIMODEL", "Historical") / "41_pesos.npy")
        bmu, _, _ = assign(scores, weights, size)
        assigned = df[["fecha", "modelo", "escenario"]].copy()
        assigned["SOM_nodo"] = bmu
        assigned.to_csv(folder / "41_asignaciones_referencia_multimodelo.csv",
                        index=False, encoding="utf-8-sig")
        freq = frequency(assigned, size)
        change = changes(freq)
        ensemble = change.groupby(["escenario", "SOM_nodo"]).Delta_pp.agg(
            N_modelos="count", Delta_media_pp="mean", Delta_mediana_pp="median",
            Delta_min_pp="min", Delta_max_pp="max", Desviacion_pp="std").reset_index()
        require((ensemble.N_modelos == 5).all(), "Ensamble incompleto.")
        signs = change.assign(aumento=(change.Delta_pp > TOL).astype(int),
                              disminucion=(change.Delta_pp < -TOL).astype(int),
                              sin_cambio=(change.Delta_pp.abs() <= TOL).astype(int))
        agreement = signs.groupby(["escenario", "SOM_nodo"])[
            ["aumento", "disminucion", "sin_cambio"]].sum().reset_index()
        require((agreement[["aumento", "disminucion", "sin_cambio"]].sum(axis=1) == 5).all(),
                "Acuerdo incompleto.")
        for name, table in [("frecuencias", freq), ("cambios", change),
                            ("ensamble", ensemble), ("acuerdo", agreement)]:
            table.to_csv(folder / f"41_{name}_referencia_multimodelo.csv", index=False,
                         encoding="utf-8-sig")
        for future in SCENARIOS[1:]:
            section = ensemble[ensemble.escenario == future].sort_values("SOM_nodo")
            heatmap(section.Delta_media_pp, size,
                    folder / f"41_cambio_ensamble_{slug(future)}.png",
                    f"{future} − Historical | referencia Historical {size}x{size}",
                    "Cambio medio de frecuencia [pp]", cmap="RdBu_r", symmetric=True)
            agree = agreement[agreement.escenario == future].sort_values("SOM_nodo")
            heatmap(agree.aumento, size, folder / f"41_acuerdo_aumento_{slug(future)}.png",
                    f"Acuerdo de aumento | {future} | {size}x{size}",
                    "Modelos con aumento [de 5]", cmap="YlGnBu", vmin=0, vmax=5)
        print(f"Comparación terminada {size}x{size}: {len(assigned):,} asignaciones.", flush=True)


def frequency_model_only(assigned, size, model):
    require(set(assigned.modelo) == {model}, "Asignaciones de más de un modelo.")
    index = pd.MultiIndex.from_product(
        [[model], SCENARIOS, np.arange(1, size * size + 1)],
        names=["modelo", "escenario", "SOM_nodo"])
    freq = (assigned.groupby(["modelo", "escenario", "SOM_nodo"]).size()
            .reindex(index, fill_value=0).rename("N_registros").reset_index())
    freq["N_total"] = freq.groupby(["modelo", "escenario"]).N_registros.transform("sum")
    freq["Porcentaje"] = 100 * freq.N_registros / freq.N_total
    require(np.allclose(freq.groupby("escenario").Porcentaje.sum(), 100),
            "La frecuencia por modelo no suma 100%.")
    return freq


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", choices=["prepare", "train", "compare"], required=True)
    parser.add_argument("--grids", nargs="+", type=int, choices=GRIDS, default=GRIDS)
    parser.add_argument("--models", nargs="+", choices=MODELS, default=MODELS)
    parser.add_argument("--scenarios", nargs="+", choices=SCENARIOS, default=SCENARIOS)
    parser.add_argument("--no-pooled", action="store_true")
    args = parser.parse_args()
    if args.phase == "prepare":
        prepare()
    elif args.phase == "train":
        df, scores = load_prepared()
        for size in args.grids:
            for model in args.models:
                for scenario in args.scenarios:
                    train_one(df, scores, size, model, scenario)
            if not args.no_pooled and args.models == MODELS and args.scenarios == SCENARIOS:
                train_pooled_historical(df, scores, size)
    else:
        df, scores = load_prepared()
        compare(df, scores, args.grids)


if __name__ == "__main__":
    main()
