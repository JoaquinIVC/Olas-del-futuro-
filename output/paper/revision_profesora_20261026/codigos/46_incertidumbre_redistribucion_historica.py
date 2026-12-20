"""Incertidumbre temporal de la redistribucion Mid/End en SOM Historical fijos.

Remuestrea anos enteros dentro de cada modelo y escenario. Los modelos, el PCA,
las referencias SOM y las asignaciones de nodos permanecen fijos. El resultado
es un intervalo condicional sobre las veinte anualidades disponibles, no una
probabilidad de que el cambio climatico ocurra ni un intervalo de error del SOM.
"""
from pathlib import Path
import hashlib
import json

import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
SOM = BASE / "data" / "processed" / "som"
OUT = SOM / "46"
MODELS = ["Access1.0", "CMCC-CM", "EC-EARTH", "MIROC5", "MRI-CGCM3"]
SCENARIOS = ["Historical", "Mid RCP8.5", "End RCP8.5"]
GRIDS = [5, 7, 10]
YEARS = [range(1985, 2005), range(2026, 2046), range(2081, 2101)]
BLOCKS = [1, 2, 3]
N_REPLICATES = 5000
SEED = 20261026


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def annual_counts(grid):
    path = SOM / "44" / f"{grid}x{grid}" / "multimodelo" / "44_frecuencia_anual.csv"
    require(path.exists(), f"Falta {path}")
    table = pd.read_csv(path)
    expected = len(MODELS) * len(SCENARIOS) * 20 * grid * grid
    require(len(table) == expected, f"Filas anuales incorrectas en {grid}x{grid}")
    require(not table.duplicated(["modelo", "escenario", "Ano", "SOM_nodo"]).any(),
            "Clave anual duplicada")
    require(set(table.modelo) == set(MODELS) and set(table.escenario) == set(SCENARIOS),
            "Modelos o escenarios inesperados")
    require(set(table.SOM_nodo) == set(range(1, grid * grid + 1)),
            "Numeracion de nodos inesperada")
    grouped = table.groupby(["modelo", "escenario", "Ano"], sort=False)
    require((grouped.N_registros.sum() == grouped.N_total.first()).all(),
            "Los conteos anuales no suman su denominador")
    require(np.allclose(table.Porcentaje,
                        100 * table.N_registros / table.N_total, atol=1e-9),
            "Porcentajes anuales incompatibles con conteos")
    tensor = np.empty((len(MODELS), len(SCENARIOS), 20, grid * grid), dtype=np.int64)
    for mi, model in enumerate(MODELS):
        for si, scenario in enumerate(SCENARIOS):
            years = list(YEARS[si])
            sub = table[(table.modelo == model) & (table.escenario == scenario)]
            require(set(sub.Ano) == set(years), "Ventana temporal inesperada")
            tensor[mi, si] = (sub.pivot(index="Ano", columns="SOM_nodo",
                                        values="N_registros")
                              .loc[years, range(1, grid * grid + 1)].to_numpy())
    return path, tensor


def frequency(counts):
    return 100 * counts / counts.sum(axis=-1, keepdims=True)


def tvd(first, second):
    return 0.5 * np.abs(first - second).sum(axis=-1)


def sample_indices(rng, block_length):
    """Bootstrap movil no circular de anos consecutivos, truncado a 20 anos."""
    n_blocks = int(np.ceil(20 / block_length))
    starts = rng.integers(0, 21 - block_length,
                          size=(N_REPLICATES, len(MODELS), len(SCENARIOS), n_blocks))
    indices = np.concatenate([starts + offset for offset in range(block_length)],
                             axis=-1)
    return indices[..., :20]


def bootstrap_grid(tensor, indices):
    delta = np.empty((N_REPLICATES, len(MODELS)), dtype=float)
    for mi in range(len(MODELS)):
        frequencies = []
        for si in range(len(SCENARIOS)):
            counts = tensor[mi, si, indices[:, mi, si]].sum(axis=1)
            frequencies.append(frequency(counts))
        delta[:, mi] = (tvd(frequencies[2], frequencies[0])
                        - tvd(frequencies[1], frequencies[0]))
    return delta


def interval(draws):
    low, high = np.quantile(draws, [.025, .975])
    return float(low), float(high)


def main():
    require(not OUT.exists(), "La carpeta 46 ya existe; revisar antes de repetir")
    tensors = {}
    inputs = {}
    observed_rows = []
    for grid in GRIDS:
        path, tensor = annual_counts(grid)
        tensors[grid] = tensor
        inputs[str(path.relative_to(BASE))] = sha256(path)
        freq = frequency(tensor.sum(axis=2))
        delta = tvd(freq[:, 2], freq[:, 0]) - tvd(freq[:, 1], freq[:, 0])
        for mi, model in enumerate(MODELS):
            observed_rows.append({"malla": f"{grid}x{grid}", "modelo": model,
                                  "End_menos_Mid_redistribucion_pp": float(delta[mi])})
    observed = pd.DataFrame(observed_rows)
    reference_path = SOM / "45" / "45_redistribucion_modelo.csv"
    require(reference_path.exists(), f"Falta {reference_path}")
    inputs[str(reference_path.relative_to(BASE))] = sha256(reference_path)
    reference = pd.read_csv(reference_path)
    wide = reference.pivot(index=["malla", "modelo"], columns="escenario",
                           values="redistribucion_pp")
    expected = wide["End RCP8.5"] - wide["Mid RCP8.5"]
    computed = observed.set_index(["malla", "modelo"])["End_menos_Mid_redistribucion_pp"]
    require(np.allclose(computed.loc[expected.index], expected, atol=1e-10),
            "El contraste anual no reproduce el codigo 45")

    rng = np.random.default_rng(SEED)
    rows = []
    ensemble_rows = []
    for block in BLOCKS:
        indices = sample_indices(rng, block)
        for grid in GRIDS:
            draws = bootstrap_grid(tensors[grid], indices)
            grid_name = f"{grid}x{grid}"
            point = computed.loc[grid_name].loc[MODELS].to_numpy()
            for mi, model in enumerate(MODELS):
                low, high = interval(draws[:, mi])
                rows.append({"malla": grid_name, "modelo": model,
                             "bloque_anios": block, "replicas": N_REPLICATES,
                             "End_menos_Mid_observado_pp": point[mi],
                             "IC95_inferior_pp": low, "IC95_superior_pp": high,
                             "fraccion_remuestreos_no_positivos": float((draws[:, mi] <= 0).mean())})
            ensemble = draws.mean(axis=1)
            low, high = interval(ensemble)
            loo = [(point.sum() - value) / (len(MODELS) - 1) for value in point]
            ensemble_rows.append({"malla": grid_name, "bloque_anios": block,
                                  "replicas": N_REPLICATES,
                                  "End_menos_Mid_media_5_modelos_pp": point.mean(),
                                  "IC95_inferior_pp": low, "IC95_superior_pp": high,
                                  "modelos_con_contraste_positivo": int((point > 0).sum()),
                                  "minimo_dejando_un_modelo_fuera_pp": min(loo),
                                  "maximo_dejando_un_modelo_fuera_pp": max(loo),
                                  "fraccion_remuestreos_no_positivos": float((ensemble <= 0).mean())})
    OUT.mkdir(parents=True)
    observed.to_csv(OUT / "46_contraste_observado_modelo.csv", index=False,
                    encoding="utf-8-sig")
    model_table = pd.DataFrame(rows)
    ensemble_table = pd.DataFrame(ensemble_rows)
    model_table.to_csv(OUT / "46_intervalos_modelo.csv", index=False, encoding="utf-8-sig")
    ensemble_table.to_csv(OUT / "46_intervalos_media_modelos.csv", index=False,
                          encoding="utf-8-sig")
    trace = {
        "script_sha256": sha256(Path(__file__)), "input_sha256": inputs,
        "seed": SEED, "replicas": N_REPLICATES, "block_lengths_years": BLOCKS,
        "resampling_unit": "whole calendar years, noncircular moving blocks within each model and scenario",
        "estimand": "TVD(End, Historical) minus TVD(Mid, Historical), percentage points",
        "reference": "fixed, grid-specific, multimodel Historical SOM from code 41",
        "model_treatment": "five fixed models, equally weighted; models are not bootstrapped",
        "limitations": ["single realization per model and scenario",
                        "fixed PCA/SOM and BMU assignments",
                        "confidence intervals cover temporal resampling only",
                        "stationarity within each 20-year window is assumed",
                        "model dependence and structural uncertainty are not quantified",
                        "not a test of anthropogenic attribution or all-node significance"]}
    (OUT / "46_trazabilidad.json").write_text(
        json.dumps(trace, ensure_ascii=False, indent=2), encoding="utf-8")
    print(ensemble_table.to_string(index=False), flush=True)
    print(f"Resultados en {OUT}", flush=True)


if __name__ == "__main__":
    main()
