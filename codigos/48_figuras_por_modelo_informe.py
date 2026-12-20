"""Prepara mapas legibles por modelo para el informe en español.

Reutiliza diez figuras individuales del código 43 y los cambios por modelo
del código 41. No reentrena PCA ni SOM ni modifica resultados anteriores.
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
SOURCE = SOM / "41" / "figuras_seleccionadas_es"
CHANGES = SOM / "41" / "10x10" / "comparaciones" / "41_cambios_referencia_por_modelo.csv"
ROOT = BASE / "output" / "overleaf" / "Figuras_por_modelo_20261030"
OUT = ROOT / "figuras"
MODELS = ["Access1.0", "CMCC-CM", "EC-EARTH", "MIROC5", "MRI-CGCM3"]
FUTURES = ["Mid RCP8.5", "End RCP8.5"]


def slug(value):
    return "".join(char if char.isalnum() or char in "-_" else "_" for char in value)


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main():
    if ROOT.exists():
        raise FileExistsError(f"Revisar antes de repetir: {ROOT}")
    OUT.mkdir(parents=True)
    inputs = {}
    for model in MODELS:
        name = slug(model)
        for kind, original in [
            ("u_matrix", f"43_43_u_matrix_separadas_10x10_{name}.png"),
            ("hm0", f"43_43_hm0_prototipos_separados_10x10_{name}.png"),
        ]:
            source = SOURCE / original
            if not source.is_file():
                raise FileNotFoundError(source)
            inputs[str(source.relative_to(BASE))] = sha256(source)
            shutil.copy2(source, OUT / f"48_{kind}_{name}.png")

    if not CHANGES.is_file():
        raise FileNotFoundError(CHANGES)
    inputs[str(CHANGES.relative_to(BASE))] = sha256(CHANGES)
    data = pd.read_csv(CHANGES)
    expected = len(MODELS) * len(FUTURES) * 100
    if len(data) != expected or set(data.modelo) != set(MODELS) or set(data.escenario) != set(FUTURES):
        raise ValueError("Tabla de cambios por modelo incompleta.")
    if not np.allclose(data.groupby(["modelo", "escenario"]).Delta_pp.sum(), 0, atol=1e-9):
        raise ValueError("Los cambios de frecuencia no suman cero.")
    limit = float(data.Delta_pp.abs().max())
    for model in MODELS:
        fig, axes = plt.subplots(1, 2, figsize=(10.8, 5.2), constrained_layout=True)
        for ax, scenario in zip(axes, FUTURES):
            subset = (data[(data.modelo == model) & (data.escenario == scenario)]
                      .sort_values("SOM_nodo"))
            if subset.SOM_nodo.tolist() != list(range(1, 101)):
                raise ValueError(f"Nodos incompletos para {model} / {scenario}")
            image = ax.imshow(subset.Delta_pp.to_numpy().reshape(10, 10),
                              cmap="RdBu_r", vmin=-limit, vmax=limit)
            ax.set_title(f"{scenario} − Historical", fontsize=13)
            ax.set_xticks(range(10))
            ax.set_yticks(range(10))
            ax.set_xlabel("Columna SOM")
            ax.set_ylabel("Fila SOM")
            ax.tick_params(labelsize=8)
        fig.colorbar(image, ax=axes, shrink=.76,
                     label="Cambio de frecuencia (puntos porcentuales)")
        fig.savefig(OUT / f"48_cambio_frecuencia_{slug(model)}.png", dpi=220)
        plt.close(fig)

    outputs = {path.name: sha256(path) for path in sorted(OUT.glob("*.png"))}
    if len(outputs) != 15:
        raise ValueError(f"Se esperaban 15 figuras; hay {len(outputs)}")
    trace = {"script_sha256": sha256(Path(__file__)),
             "input_sha256": inputs, "output_sha256": outputs,
             "models": MODELS, "color_scale_changes_pp": [-limit, limit],
             "pca_or_som_retrained": False,
             "note": "U-Matrix and Hm0 images retain the common scales from code 43; changes share one scale across five models."}
    (ROOT / "48_trazabilidad.json").write_text(
        json.dumps(trace, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Guardadas {len(outputs)} figuras en {OUT}")


if __name__ == "__main__":
    main()
