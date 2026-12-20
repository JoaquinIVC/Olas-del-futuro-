"""Contrasta la inicialización PCA del SOM Historical común con arranques por muestreo."""

import argparse
import hashlib
from importlib.metadata import version
from itertools import combinations
import json
from pathlib import Path
import runpy

from minisom import MiniSom
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits


BASE = Path(__file__).resolve().parent.parent
CODE41 = BASE / "codigos" / "41_som_por_modelo_escenario.py"
SOM = BASE / "data" / "processed" / "som"
OUT = SOM / "51_sensibilidad_inicializacion"
HISTORICAL, MID, END = "Historical", "Mid RCP8.5", "End RCP8.5"
INITIAL_SEEDS = [101, 202, 303]
TRAIN_SEED = 42


def evaluate(code, assigned, scores, weights, historical_mask, size):
    nodes, _, _ = code["assign"](scores, weights, size)
    historical, qe, te = code["assign"](scores[historical_mask], weights, size, need_te=True)
    np.testing.assert_array_equal(nodes[historical_mask], historical)
    counts = np.bincount(historical, minlength=size * size + 1)[1:]
    metrics = {
        "QE_historico": qe,
        "TE_historico": te,
        "nodos_ocupados_historico": int(np.count_nonzero(counts)),
        "ocupacion_maxima_historico_pct": 100 * counts.max() / counts.sum(),
    }
    frequency = code["frequency"](assigned.assign(SOM_nodo=nodes), size)
    if frequency.N_registros.sum() != len(scores):
        raise ValueError("Las frecuencias no cubren todos los registros del código 41.")
    change = code["changes"](frequency)
    redistribution = (change.assign(abs_delta=change.Delta_pp.abs())
                      .groupby(["modelo", "escenario"]).abs_delta.sum().div(2)
                      .unstack().loc[code["MODELS"], [MID, END]]
                      .rename(columns={MID: "R_Mid_pp", END: "R_End_pp"})
                      .rename_axis(columns=None).reset_index())
    redistribution["D_End_menos_Mid_pp"] = redistribution.R_End_pp - redistribution.R_Mid_pp
    return metrics, frequency, redistribution


def validate_baseline(comp_path, weights_path, metrics, frequency, redistribution, grid):
    reference = pd.read_csv(comp_path / "41_frecuencias_referencia_multimodelo.csv")
    keys = ["modelo", "escenario", "SOM_nodo"]
    pd.testing.assert_frame_equal(frequency.set_index(keys).sort_index(),
                                  reference.set_index(keys).sort_index(),
                                  check_exact=False, atol=1e-12, rtol=1e-12)
    metadata = json.loads((weights_path.parent / "41_metricas.json").read_text(encoding="utf-8"))
    np.testing.assert_allclose(
        list(metrics.values()),
        [metadata[k] for k in ("qe", "te", "occupied_nodes", "max_occupation_pct")],
        atol=1e-9, rtol=1e-10,
    )
    original = pd.read_csv(SOM / "45" / "45_redistribucion_modelo.csv")
    original = (original.loc[original.malla == grid]
                .pivot(index="modelo", columns="escenario", values="redistribucion_pp"))
    np.testing.assert_allclose(redistribution[["R_Mid_pp", "R_End_pp"]],
                               original.loc[redistribution.modelo, [MID, END]], atol=1e-10)
    return metadata


def train_random(code, historical, shuffled, size, seed):
    indices = np.random.default_rng(seed).choice(len(historical), size * size, replace=False)
    som = MiniSom(size, size, historical.shape[1], sigma=size / 3, learning_rate=.5,
                  neighborhood_function="gaussian", random_seed=TRAIN_SEED)
    initial = historical[indices].reshape(size, size, -1)
    som.get_weights()[:] = initial
    np.testing.assert_array_equal(som.get_weights(), initial)
    som.train_batch(shuffled, num_iteration=len(shuffled), verbose=False)
    return som.get_weights(), indices, code["physical_prototypes"](som.get_weights(), size)


def write_csv(data, name):
    data.to_csv(OUT / name, index=False, encoding="utf-8-sig")


def align(reference, weights):
    """Busca cuál de las ocho simetrías de la cuadrícula minimiza la diferencia."""
    candidates = []
    for flipped in (False, True):
        oriented = weights[::-1] if flipped else weights
        for turns in range(4):
            aligned = np.rot90(oriented, turns, axes=(0, 1))
            error = float(np.max(np.abs(reference - aligned)))
            candidates.append((error, flipped, turns * 90, aligned))
    error, flipped, angle, aligned = min(candidates, key=lambda candidate: candidate[0])
    return {"error_maximo_alineado": error, "reflexion_filas_previa": flipped,
            "rotacion_antihoraria_grados": angle,
            "identidad_bit_a_bit_alineada": np.array_equal(
                np.ascontiguousarray(reference).view(np.uint64),
                np.ascontiguousarray(aligned).view(np.uint64))}


def audit_saved(code, historical):
    """Reconstruye arranques y coteja pesos guardados; no repite entrenamiento."""
    path_summary = OUT / "51_trazabilidad.json"
    trace = json.loads(path_summary.read_text(encoding="utf-8"))
    if code["sha256"](code["OUT"] / "41_scores_pca.npy") != trace["scores_pca_guardados_sha256"]:
        raise ValueError("Los scores ya no coinciden con los usados para entrenar.")
    final_rows, initial_rows = [], []
    for metadata in trace["historicos_huella_pesos"]:
        grid = metadata["malla"]
        size = int(grid.split("x")[0])
        original = code["group_path"](size, "MULTIMODEL", HISTORICAL) / "41_pesos.npy"
        if code["sha256"](original) != metadata["pesos_41_sha256"]:
            raise ValueError(f"Los pesos de referencia de {grid} cambiaron.")
        baseline = np.load(original)
        som = MiniSom(size, size, historical.shape[1], sigma=size / 3, learning_rate=.5,
                      neighborhood_function="gaussian", random_seed=TRAIN_SEED)
        som.pca_weights_init(historical)
        starts = {"PCA": som.get_weights().copy()}
        for seed in INITIAL_SEEDS:
            stem = f"51_{grid}_semilla_{seed}"
            indices = np.load(OUT / f"{stem}_filas_iniciales.npy")
            predicted = np.random.default_rng(seed).choice(len(historical), size * size, replace=False)
            np.testing.assert_array_equal(indices, predicted)
            starts[str(seed)] = historical[indices].reshape(size, size, -1).copy()
            alternative = np.load(OUT / f"{stem}_pesos.npy")
            final_rows.append({"malla": grid, "semilla": seed, **align(baseline, alternative)})
        hashes = {name: hashlib.sha256(np.ascontiguousarray(w, dtype="<f8").tobytes()).hexdigest()
                  for name, w in starts.items()}
        for (label_a, a), (label_b, b) in combinations(starts.items(), 2):
            comparison = align(a, b)
            if comparison["error_maximo_alineado"] == 0:
                raise ValueError(f"Arranques equivalentes en {grid}: {label_a}, {label_b}.")
            initial_rows.append({"malla": grid, "arranque_A": label_a, "arranque_B": label_b,
                                 "sha256_A_float64_le": hashes[label_a],
                                 "sha256_B_float64_le": hashes[label_b], **comparison})
    write_csv(pd.DataFrame(initial_rows), "51_auditoria_pesos_iniciales.csv")
    write_csv(pd.DataFrame(final_rows), "51_auditoria_pesos_finales.csv")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mallas", type=int, nargs="+", choices=[5, 7, 10], default=[10, 7, 5])
    parser.add_argument("--solo-auditar", action="store_true",
                        help="Audita los pesos iniciales y finales sin repetir el entrenamiento.")
    args = parser.parse_args()
    if len(args.mallas) != len(set(args.mallas)):
        parser.error("Cada malla se debe indicar una sola vez.")
    if OUT.exists() and not args.solo_auditar:
        raise FileExistsError(f"La carpeta {OUT} ya existe. Conservar como respaldo antes de repetir.")

    code = runpy.run_path(str(CODE41))
    manifest = json.loads((code["OUT"] / "41_manifest.json").read_text(encoding="utf-8"))
    expected = {"random_seed": TRAIN_SEED, "training_epochs": 1, "learning_rate": .5,
                "neighborhood": "gaussian", "sigma": "grid_size / 3"}
    if any(manifest[field] != value for field, value in expected.items()):
        raise ValueError("La configuración guardada ya no coincide con el diseño controlado.")
    base, scores = code["load_prepared"]()
    expected_shape = (manifest["valid_records"], manifest["n_components_95pct_historical"])
    if scores.shape != expected_shape or not np.isfinite(scores).all():
        raise ValueError("Los scores PCA no coinciden con el manifiesto del código 41.")
    historical_mask = base.escenario.eq(HISTORICAL).to_numpy()
    historical = np.asarray(scores[historical_mask], dtype=np.float64)
    if len(historical) != manifest["historical_records"]:
        raise ValueError("La cobertura Historical no coincide con el manifiesto del código 41.")
    if args.solo_auditar:
        audit_saved(code, historical)
        print(f"Auditoría completada: {OUT}", flush=True)
        return
    shuffled = historical[np.random.default_rng(TRAIN_SEED).permutation(len(historical))]
    assigned = base[["modelo", "escenario"]].copy()
    OUT.mkdir()
    metrics_rows, distributions, traces = [], [], []

    for size in args.mallas:
        grid = f"{size}x{size}"
        path41 = code["group_path"](size, "MULTIMODEL", HISTORICAL) / "41_pesos.npy"
        comp41 = code["OUT"] / grid / "comparaciones"
        for seed in [None, *INITIAL_SEEDS]:
            method = "PCA código 41" if seed is None else "Muestreo Historical"
            print(f"{grid} | {method} | semilla {seed}", flush=True)
            if seed is None:
                weights = np.load(path41)
            else:
                weights, indices, prototypes = train_random(code, historical, shuffled, size, seed)
                stem = f"51_{grid}_semilla_{seed}"
                np.save(OUT / f"{stem}_pesos.npy", weights)
                np.save(OUT / f"{stem}_filas_iniciales.npy", indices)
                write_csv(prototypes, f"{stem}_prototipos.csv")
            if weights.shape != (size, size, scores.shape[1]) or not np.isfinite(weights).all():
                raise ValueError(f"Pesos de {grid} con forma o valores inesperados.")
            metrics, frequency, differences = evaluate(code, assigned, scores, weights,
                                                       historical_mask, size)
            if seed is None:
                meta41 = validate_baseline(comp41, path41, metrics, frequency, differences, grid)
                if code["sha256"](path41) != meta41["weights_sha256"]:
                    raise ValueError(f"La huella de los pesos {grid} no coincide con el código 41.")
                traces.append({"malla": grid, "pesos_41_sha256": meta41["weights_sha256"]})
            identifiers = {"malla": grid, "inicializacion": method,
                           "semilla_inicializacion": seed}
            metrics_rows.append({**identifiers, **metrics,
                                 "R_Mid_media_modelos_pp": differences.R_Mid_pp.mean(),
                                 "R_End_media_modelos_pp": differences.R_End_pp.mean(),
                                 "D_media_modelos_pp": differences.D_End_menos_Mid_pp.mean(),
                                 "D_min_modelos_pp": differences.D_End_menos_Mid_pp.min(),
                                 "D_max_modelos_pp": differences.D_End_menos_Mid_pp.max(),
                                 "modelos_End_mayor_Mid": int(differences.D_End_menos_Mid_pp.gt(0).sum())})
            distributions.append(differences.assign(**identifiers))
        write_csv(pd.DataFrame(metrics_rows), "51_resumen_sensibilidad.csv")
        write_csv(pd.concat(distributions, ignore_index=True), "51_redistribucion_por_modelo.csv")

    trace = {"pregunta": "Sensibilidad a la inicialización con entrenamiento controlado",
             "scores_pca_guardados_sha256": code["sha256"](code["OUT"] / "41_scores_pca.npy"),
             "base_sha256": manifest["source_sha256"], "n_registros": len(scores),
             "n_historical": len(historical), "dimensiones": scores.shape[1],
             "historicos_huella_pesos": traces,
             "entrenamiento": {**expected, "orden": "permutación fija del conjunto Historical"},
             "alternativa": "Muestreo sin reemplazo de filas Historical, índices de base cero.",
             "semillas_alternativas": INITIAL_SEEDS, "version_minisom": version("MiniSom"),
             "script_sha256": code["sha256"](Path(__file__)),
             "alcance": "Comparación descriptiva en el espacio PCA histórico fijo. "
                        "Cada mapa es una referencia propia. No se equiparan identificadores de nodo."}
    (OUT / "51_trazabilidad.json").write_text(json.dumps(trace, ensure_ascii=False, indent=2) + "\n",
                                            encoding="utf-8")
    audit_saved(code, historical)
    print(f"Completado: {OUT}", flush=True)


if __name__ == "__main__":
    with threadpool_limits(limits=1, user_api="blas"):
        main()
