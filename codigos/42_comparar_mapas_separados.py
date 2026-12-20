"""Diagnóstico descriptivo entre SOM independientes del código 41.

Compara prototipos en el MISMO espacio PCA histórico mediante un emparejamiento
uno-a-uno por distancia mínima; nunca equipara nodos por su número o posición.
Cuantifica además qué tan bien representa el SOM Historical a los datos futuros.
No entrena modelos ni modifica productos previos.
"""
from pathlib import Path
import hashlib
import json

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist

BASE = Path(__file__).resolve().parent.parent
SOM = BASE / "data" / "processed" / "som" / "41"
OUT = SOM / "comparacion_estructural"
MODELS = ["Access1.0", "CMCC-CM", "EC-EARTH", "MIROC5", "MRI-CGCM3"]
FUTURES = ["Mid RCP8.5", "End RCP8.5"]
SIZES = [5, 7, 10]
BATCH = 5000


def slug(value):
    return "".join(c if c.isalnum() or c in "-_" else "_" for c in value)


def group_dir(size, model, scenario):
    return SOM / f"{size}x{size}" / slug(model) / slug(scenario)


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def qe_on_reference(x, weights):
    flat = weights.reshape(-1, x.shape[1])
    w2 = np.sum(flat * flat, axis=1)
    total = 0.0
    for start in range(0, len(x), BATCH):
        xb = np.asarray(x[start:start + BATCH])
        d2 = np.maximum(np.sum(xb * xb, axis=1)[:, None] + w2[None, :]
                        - 2 * xb @ flat.T, 0)
        total += float(np.sqrt(np.min(d2, axis=1)).sum())
    return total / len(x)


def main():
    if OUT.exists():
        raise FileExistsError(f"No se sobreescribe {OUT}")
    meta = pd.read_csv(BASE / "data" / "processed" / "database oleaje viento valparaiso.csv",
                       usecols=["modelo", "escenario", "Hm0 [m]"])
    valid = meta["Hm0 [m]"].notna().to_numpy()
    meta = meta.loc[valid].reset_index(drop=True)
    scores = np.load(SOM / "41_scores_pca.npy", mmap_mode="r")
    if len(meta) != len(scores):
        raise ValueError("La base y la matriz PCA no coinciden.")
    summary = []
    matches = []
    for size in SIZES:
        for model in MODELS:
            hpath = group_dir(size, model, "Historical")
            historic = np.load(hpath / "41_pesos.npy").reshape(size * size, -1)
            hproto = pd.read_csv(hpath / "41_prototipos.csv").set_index("SOM_nodo")
            for future in FUTURES:
                fpath = group_dir(size, model, future)
                fut = np.load(fpath / "41_pesos.npy").reshape(size * size, -1)
                fproto = pd.read_csv(fpath / "41_prototipos.csv").set_index("SOM_nodo")
                cost = cdist(historic, fut, metric="euclidean")
                hi, fi = linear_sum_assignment(cost)
                if len(hi) != size * size or len(np.unique(fi)) != size * size:
                    raise ValueError("Emparejamiento incompleto.")
                matched = cost[hi, fi]
                for h, f, distance in zip(hi, fi, matched):
                    matches.append({
                        "malla": f"{size}x{size}", "modelo": model, "escenario": future,
                        "nodo_historico": int(h + 1), "nodo_futuro": int(f + 1),
                        "distancia_pca": float(distance),
                        "delta_Hm0_prototipo_m": float(fproto.loc[f + 1, "Hm0 [m]"]
                                                       - hproto.loc[h + 1, "Hm0 [m]"]),
                        "delta_Tpeak_prototipo_s": float(fproto.loc[f + 1, "Tpeak [s]"]
                                                          - hproto.loc[h + 1, "Tpeak [s]"]),
                        "delta_windspeed_escala_original": float(
                            fproto.loc[f + 1, "windspeed"] - hproto.loc[h + 1, "windspeed"]),
                    })
                model_mask = (meta.modelo == model).to_numpy()
                scenario_mask = (meta.escenario == future).to_numpy()
                x_future = scores[model_mask & scenario_mask]
                qe_reference = qe_on_reference(x_future, historic.reshape(size, size, -1))
                qe_own = json.loads((fpath / "41_metricas.json").read_text(
                    encoding="utf-8"))["qe"]
                summary.append({
                    "malla": f"{size}x{size}", "modelo": model, "escenario": future,
                    "N_futuro": int(len(x_future)),
                    "distancia_emparejada_media_pca": float(matched.mean()),
                    "distancia_emparejada_mediana_pca": float(np.median(matched)),
                    "distancia_emparejada_p90_pca": float(np.quantile(matched, .9)),
                    "qe_futuro_en_referencia_historica": qe_reference,
                    "qe_futuro_en_mapa_propio": qe_own,
                    "exceso_qe_referencia": qe_reference - qe_own,
                })
            print(f"Analizados {size}x{size} {model}", flush=True)
    OUT.mkdir()
    pd.DataFrame(summary).to_csv(OUT / "42_resumen_comparacion.csv", index=False,
                                  encoding="utf-8-sig")
    pd.DataFrame(matches).to_csv(OUT / "42_parejas_prototipos.csv", index=False,
                                  encoding="utf-8-sig")
    trace = {"script_sha256": sha256(Path(__file__)),
             "scores_sha256": sha256(SOM / "41_scores_pca.npy"),
             "combinations": len(summary), "pairs": len(matches),
             "comparison": "Hungarian one-to-one matching by Euclidean distance in fixed historical PCA space",
             "caution": "Descriptive alignment only; map node IDs have no direct cross-map equivalence."}
    (OUT / "42_trazabilidad.json").write_text(json.dumps(trace, indent=2), encoding="utf-8")
    print(f"Resultados guardados en {OUT}")


if __name__ == "__main__":
    main()
