"""Organize the selected Overleaf figures into matched English/Spanish folders.

English images are read from SOM_figuras_overleaf_ingles.zip. Spanish images
come from the local 2026-10-02 Overleaf copy, except the new Mid sign-agreement
map, generated from validated code-33 results. Existing Overleaf files are not
changed. Both language folders use the original figure filenames so their
contents can replace Overleaf's figuras/ without changing includegraphics.
"""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import zipfile
import importlib.util
import re
from unittest.mock import patch

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
PAPER = BASE / "output" / "paper"
SOURCE_ZIP = PAPER / "SOM_figuras_overleaf_ingles.zip"
OVERLEAF = BASE / "output" / "overleaf" / "Tesis_Joaquin_actualizada_20261002" / "figuras"
SOM = BASE / "data" / "processed" / "som"
OUT = PAPER / "SOM_figuras_bilingues"
MID_PDF = BASE / "output" / "pdf" / "avance_acuerdo_Mid_es.pdf"

# Number, Overleaf-compatible filename, exact member of the supplied ZIP.
FIGURES = [
    (1, "som_correlacion_variables.png", "report_figures_en/som_correlation_variables.png"),
    (2, "som_pca_ponderado_varianza.png", "report_figures_en/som_weighted_pca_variance.png"),
    (3, "som_validacion_mallas.png", "report_figures_en/som_grid_validation.png"),
    (4, "32_mapa_nodos_Hm0.png", "report_figures_en/32_mapa_nodos_Hm0_en.png"),
    (5, "32_U_Matrix_SOM.png", "report_figures_en/32_U_Matrix_SOM_en.png"),
    (6, "avance_cambio_Mid.pdf", "report_figures_en/mean_change_Mid_minus_Historical.pdf"),
    (7, "avance_cambio_End.pdf", "report_figures_en/mean_change_End_minus_Historical.pdf"),
    (8, "avance_acuerdo_End.pdf", "report_figures_en/sign_agreement_End_minus_Historical.pdf"),
    (9, "avance_persistencia.pdf", "report_figures_en/persistence_changes_selected_nodes.pdf"),
    (10, "36_variacion_anual_nodos_5_71_100.png",
     "report_figures_en/annual_frequency_nodes_5_71_100.png"),
    (11, "36_ciclo_mensual_nodos_5_71_100.png",
     "report_figures_en/monthly_frequency_nodes_5_71_100.png"),
    (12, "avance_acuerdo_Mid.pdf", "report_figures_en/sign_agreement_Mid_minus_Historical.pdf"),
]


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def create_spanish_mid_map(refresh=False):
    if MID_PDF.exists() and not refresh:
        raise FileExistsError(f"Review existing PDF before regeneration: {MID_PDF}")
    table = pd.read_csv(SOM / "33" / "33_acuerdo_multimodelo.csv")
    values = (table[table.escenario == "Mid RCP8.5"].set_index("SOM_nodo")
              .loc[range(1, 101), "N_mismo_signo_ensamble"].to_numpy().reshape(10, 10))
    assert np.issubdtype(values.dtype, np.integer) and np.isin(values, range(6)).all()
    cmap = plt.get_cmap("YlGnBu", 6)
    fig, ax = plt.subplots(figsize=(7.1, 5.6))
    fig.subplots_adjust(left=.09, right=.78, bottom=.12, top=.89)
    image = ax.imshow(values, cmap=cmap, norm=BoundaryNorm(np.arange(-.5, 6), 6),
                      origin="upper")
    for row in range(10):
        for col in range(10):
            ax.text(col, row, str(row * 10 + col + 1), ha="center", va="center",
                    fontsize=8, color="white" if values[row, col] >= 4 else "black")
    ax.set(xlabel="Columna SOM", ylabel="Fila SOM", xticks=range(10), yticks=range(10),
           title="Mid RCP8.5 menos Historical: acuerdo de signo")
    fig.colorbar(image, ax=ax, ticks=range(6), shrink=.82, pad=.04,
                 label="Modelos con el signo del cambio medio (de 5)")
    MID_PDF.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(MID_PDF)
    plt.close(fig)
    assert MID_PDF.is_file() and MID_PDF.stat().st_size > 1000


def create_spanish_grid_package(refresh=False):
    """Render existing results in Spanish, using codes 37/39 without rerunning analyses."""
    from matplotlib.figure import Figure
    from matplotlib.text import Text
    from matplotlib.ticker import FixedFormatter
    from PIL import Image

    target = BASE / "output" / "overleaf" / "Actualizacion_mallas_espanol_20261007"
    if target.exists() and not refresh:
        raise FileExistsError(f"Review existing Spanish package first: {target}")
    if refresh:
        previous = json.loads((target / "trazabilidad_espanol.json").read_text(encoding="utf-8"))
        assert previous["language"] == "es" and previous["frequency_maps"] == 45

    def load_code(number, filename):
        spec = importlib.util.spec_from_file_location(f"som_code_{number}", BASE / "codigos" / filename)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    maps = load_code(37, "37_figuras_ingles_mallas_SOM.py")
    temporal = load_code(39, "39_persistencia_variacion_tres_mallas_SOM.py")
    trace_path = SOM / "39" / "39_traceability.json"
    source_tex = BASE / "output" / "overleaf" / "Tesis_Joaquin_actualizada_20261007" / "avances_20261007_tres_mallas.tex"
    inputs = [trace_path, source_tex]
    for size in (5, 7, 10):
        inputs.extend(SOM / "37" / f"{size}x{size}" / f"37_{name}_{size}x{size}.csv"
                      for name in ("frequencies", "ensemble_changes", "sign_agreement"))
        inputs.extend(SOM / "39" / f"{size}x{size}" / f"39_{name}_{size}x{size}.csv"
                      for name in ("annual_frequency", "monthly_summary", "persistence"))
    for path in inputs:
        if not path.is_file():
            raise FileNotFoundError(path)
    input_hashes = {str(p.relative_to(BASE)): sha256(p) for p in inputs}
    english_files = sorted((SOM / "37" / "figures_en").rglob("*.png"))
    english_files += sorted((SOM / "39").rglob("*.png"))
    english_hashes = {str(p.relative_to(BASE)): sha256(p) for p in english_files}
    trace = json.loads(trace_path.read_text(encoding="utf-8"))
    images = target / "mallas_espanol"
    images.mkdir(parents=True, exist_ok=refresh)

    scenarios = {"Historical": "Histórico", "Mid RCP8.5": "Medio RCP8.5", "End RCP8.5": "Fin RCP8.5"}
    windows = {"Historical": "1985--2004", "Mid RCP8.5": "2026--2045", "End RCP8.5": "2081--2100"}
    translations = {
        "Annual frequency of selected SOM states": "Frecuencia anual de estados SOM seleccionados",
        "Monthly frequency of selected SOM states": "Frecuencia mensual de estados SOM seleccionados",
        "Thin lines: models; thick line: five-model mean": "Líneas tenues: modelos; línea gruesa: media de cinco modelos",
        "Line: five-model mean; band: model range (not a confidence interval)":
            "Línea: media de cinco modelos; banda: rango entre modelos (no es un intervalo de confianza)",
        "Annual frequency (%)": "Frecuencia anual (%)",
        "Monthly frequency (%)": "Frecuencia mensual (%)",
        "SOM column": "Columna SOM", "SOM row": "Fila SOM",
        "Node ": "Nodo ", " grid": "", **scenarios,
    }
    exact = {"Year": "Año", "Jan": "Ene", "Apr": "Abr", "Aug": "Ago", "Dec": "Dic"}

    def translate(text):
        if text in exact:
            return exact[text]
        for old, new in translations.items():
            text = text.replace(old, new)
        return text

    def numeric_signature(fig):
        digest = hashlib.sha256()
        for ax in fig.axes:
            digest.update(repr((ax.get_xlim(), ax.get_ylim())).encode())
            for line in ax.lines:
                digest.update(np.asarray(line.get_xdata()).tobytes())
                digest.update(np.asarray(line.get_ydata()).tobytes())
            for artist in ax.images:
                digest.update(np.asarray(artist.get_array()).tobytes())
                digest.update(repr(artist.get_clim()).encode())
            for collection in ax.collections:
                for path in collection.get_paths():
                    digest.update(path.vertices.tobytes())
        return digest.hexdigest()

    rendered = []
    original_savefig = Figure.savefig

    def save_spanish(fig, filename, *args, **kwargs):
        # Translate Matplotlib text before rasterization, not bitmap pixels.
        path = Path(filename)
        assert path.parent.resolve() == images.resolve(), path
        fig.canvas.draw()
        before = numeric_signature(fig)
        # Fixed month labels must be translated in their formatter: modifying
        # Text alone is undone by Matplotlib when savefig redraws the ticks.
        for ax in fig.axes:
            for axis in (ax.xaxis, ax.yaxis):
                tick_labels = [t.get_text() for t in axis.get_ticklabels()]
                if any(translate(t) != t for t in tick_labels):
                    assert len(tick_labels) == len(axis.get_majorticklocs())
                    axis.set_major_formatter(FixedFormatter([translate(t) for t in tick_labels]))
        for text in fig.findobj(match=Text):
            text.set_text(translate(text.get_text()))
        fig.canvas.draw()
        visible = [t.get_text() for t in fig.findobj(match=Text) if t.get_visible() and t.get_text()]
        assert not any(re.search(r"\b(Annual|Monthly|Node|Historical|Mid|End|Year|grid|Jan|Apr|Aug|Dec)\b", t)
                       for t in visible), visible
        assert numeric_signature(fig) == before, "Translation changed plotted numbers or limits."
        result = original_savefig(fig, filename, *args, **kwargs)
        rendered.append({"file": path.name, "visible_text": visible,
                         "numeric_plot_sha256_before_and_after_translation": before})
        return result

    atlas = [
        r"\clearpage", r"\section{Atlas de frecuencias por modelo, escenario y malla}",
        r"\label{es:atlas_mallas}",
        "Cada figura muestra un modelo y una ventana climática dentro de una malla fija. "
        "El color expresa el porcentaje de registros válidos asignados a cada nodo; "
        "los números dentro de las celdas identifican nodos, no valores de frecuencia. "
        "La escala de color es común a los quince mapas de una misma malla. "
        "Puede cambiar entre mallas: compare los valores de las barras, no solo los colores. "
        "Un mismo número de nodo no representa necesariamente el mismo estado en mallas distintas.",
    ]
    captions = ["# Pies de figura en español", "",
                "Los pies se incorporan automáticamente al PDF mediante los archivos .tex.", ""]
    grid_checks = {}
    with patch.object(Figure, "savefig", save_spanish):
        for size in (5, 7, 10):
            grid = f"{size}x{size}"
            folder37, folder39 = SOM / "37" / grid, SOM / "39" / grid
            freq = pd.read_csv(folder37 / f"37_frequencies_{grid}.csv")
            annual = pd.read_csv(folder39 / f"39_annual_frequency_{grid}.csv")
            monthly = pd.read_csv(folder39 / f"39_monthly_summary_{grid}.csv")
            ensemble = pd.read_csv(folder37 / f"37_ensemble_changes_{grid}.csv")
            persistence = pd.read_csv(folder39 / f"39_persistence_{grid}.csv")
            agreement = pd.read_csv(folder37 / f"37_sign_agreement_{grid}.csv")
            nodes = trace["grids"][grid]["selected_nodes"]
            assert nodes == temporal.selected_nodes(ensemble, size)
            assert np.allclose(freq.groupby(["modelo", "escenario"]).Porcentaje.sum(), 100)
            assert int(freq.N_registros.sum()) == 876551
            assert int(persistence.N_periodos.sum()) == trace["grids"][grid]["periods"]
            grid_checks[grid] = {
                "selected_nodes": nodes,
                "periods_by_scenario": persistence.groupby("escenario").N_periodos.sum().to_dict(),
                "agreement_5_of_5": agreement.groupby("escenario").N_mismo_signo_ensamble.apply(lambda x: int((x == 5).sum())).to_dict(),
                "agreement_at_least_4_of_5": agreement.groupby("escenario").N_mismo_signo_ensamble.apply(lambda x: int((x >= 4).sum())).to_dict(),
            }
            for model in maps.MODELS:
                for scenario in maps.SCENARIOS:
                    selected = freq[(freq.modelo == model) & (freq.escenario == scenario)].set_index("SOM_nodo")
                    values = selected.loc[range(1, size * size + 1), "Porcentaje"]
                    name = f"frequency_{grid}_{maps.slug(model)}_{maps.slug(scenario)}.png"
                    maps.save_map(
                        values, size, f"{model} | {scenarios[scenario]} | SOM {size} x {size}",
                        "Frecuencia del nodo (% de registros del modelo y escenario)",
                        images / name, "YlGnBu", 0, freq.Porcentaje.max(),
                        note="Los números identifican nodos únicamente dentro de esta malla.")
                    caption = (
                        rf"Frecuencia de ocupación por nodo para {model}, escenario {scenarios[scenario]} "
                        rf"({windows[scenario]}), malla \({size}\times{size}\). "
                        r"El color muestra el porcentaje de registros válidos del modelo y escenario "
                        r"asignados a cada nodo; todas las celdas suman 100\,\%. "
                        r"Los números son identificadores de estados multivariados y no ubicaciones geográficas. "
                        r"Los nodos solo son comparables entre escenarios dentro de una misma malla. Fuente: código 37."
                    )
                    atlas.extend([
                        r"\clearpage", r"\begin{figure}[p]", r"\centering",
                        rf"\includegraphics[width=.88\textwidth,height=.72\textheight,keepaspectratio]{{mallas_espanol/{name}}}",
                        rf"\caption{{{caption}}}",
                        rf"\label{{es:atlas:{grid}:{maps.slug(model)}:{maps.slug(scenario)}}}",
                        r"\end{figure}",
                    ])
                    captions.extend([f"## {name}", caption.replace(r"\,", " ").replace(r"\%", "%"), ""])
            temporal.temporal_figures(annual, monthly, nodes, size, images)
            print(f"Spanish {grid}: 15 frequency maps and 2 temporal figures.", flush=True)

    section = source_tex.read_text(encoding="utf-8")
    section = section.replace("Las figuras están en inglés", "Las figuras están en español")
    section = section.replace(" Los rótulos internos de la figura están en inglés.", "")
    section = section.replace(
        "El acuerdo de cambio se muestra para Mid--Historical y End--Historical;",
        "Los contrastes de cambio corresponden a Mid--Historical y End--Historical;")
    for size in (5, 7, 10):
        section = section.replace(f"fig:temporal_{size}x{size}", f"fig:anual_{size}x{size}")
    section = re.sub(r"(\\includegraphics\[[^\]]+\]\{)([^}]+)", r"\1mallas_espanol/\2", section)
    section = re.sub(r"(\\(?:label|ref)\{)([^}]+)", r"\1es:\2", section)
    section = section.replace("Historical", "Histórico")
    section = re.sub(r"\bMid\b", "Medio", section)
    section = re.sub(r"\bEnd\b", "Fin", section)
    for match in re.finditer(r"\\includegraphics\[[^\]]+\]\{([^}]+)\}\s*\\caption\{([^\n]+)\}", section):
        captions.extend([f"## {Path(match[1]).name}", match[2], ""])
    (target / "comparacion_mallas_espanol.tex").write_text(section, encoding="utf-8")
    (target / "atlas_mallas_espanol.tex").write_text("\n".join(atlas) + "\n", encoding="utf-8")
    (target / "mallas_espanol.tex").write_text(
        "% Adicion en espanol al proyecto existente; no sustituye main.tex.\n"
        "\\clearpage\n\\input{comparacion_mallas_espanol}\n"
        "\\clearpage\n\\input{atlas_mallas_espanol}\n\\clearpage\n", encoding="utf-8")
    (target / "PIES_DE_FIGURA_ES.md").write_text("\n".join(captions), encoding="utf-8")
    (target / "LEEME_OVERLEAF.txt").write_text(
        "ACTUALIZACION EN ESPANOL DEL PROYECTO COMPARTIDO\n\n"
        "51 imagenes: 45 mapas (5 modelos x 3 escenarios x 3 mallas) y 6 figuras temporales "
        "(anual y mensual por malla), traducidas de los resultados 37/39.\n\n"
        "1. Descarga un respaldo de las fuentes del proyecto actual de Overleaf.\n"
        "2. Descomprime este ZIP en tu computadora.\n"
        "3. En EL MISMO PROYECTO, sube la carpeta mallas_espanol completa a la raiz, al lado de main.tex. "
        "Si no se puede subir la carpeta, creala y sube dentro sus 51 PNG.\n"
        "4. Sube los tres .tex a la raiz: mallas_espanol.tex, comparacion_mallas_espanol.tex, atlas_mallas_espanol.tex.\n"
        "5. En el archivo principal que contiene \\end{document}, agrega inmediatamente antes:\n\n"
        "\\input{mallas_espanol}\n\n"
        "6. Recompila. Los pies estan en los .tex y apareceran bajo cada imagen en el PDF.\n\n"
        "Este paquete es una adicion: no crees otro proyecto y no reemplaces main.tex.\n"
        "Las rutas son explicitas; no hay que cambiar graphicspath.\n"
        "Si ya agregaste la seccion/atlas equivalente en ingles, reemplaza sus llamadas "
        "\\input por la llamada nueva; no incluyas las dos versiones.\n"
        "Las 45 figuras del atlas agregan aproximadamente una pagina por mapa.\n"
        "Se utilizan los paquetes existentes de tu main.tex: graphicx, float y booktabs.\n"
        "Los nombres tecnicos de los PNG se conservan; sus rotulos visibles estan en espanol.\n"
        "No se recalculo PCA, SOM, BMU ni persistencia. Historical, Mid RCP8.5 y End RCP8.5 "
        "se muestran como Historico, Medio RCP8.5 y Fin RCP8.5.\n"
        "Las figuras inglesas previas permanecen disponibles para el trabajo de la profesora.\n"
        "Este paquete no sustituye las figuras anteriores del informe ni contiene pruebas de significancia.\n",
        encoding="utf-8")

    all_tex = "\n".join(p.read_text(encoding="utf-8") for p in target.glob("*.tex"))
    references = re.findall(r"\\includegraphics\[[^\]]+\]\{([^}]+)\}", all_tex)
    assert len(references) == 51 and len(set(references)) == 51
    assert len(list(images.glob("*.png"))) == 51 and len(rendered) == 51
    for name in references:
        with Image.open(target / name) as image:
            image.verify()
    labels = re.findall(r"\\label\{([^}]+)\}", all_tex)
    refs = re.findall(r"\\ref\{([^}]+)\}", all_tex)
    assert len(labels) == len(set(labels)) and set(refs) <= set(labels)
    for path in inputs:
        assert sha256(path) == input_hashes[str(path.relative_to(BASE))]
    for path in english_files:
        assert sha256(path) == english_hashes[str(path.relative_to(BASE))]
    manifest = {
        "language": "es", "frequency_maps": 45, "temporal_figures": 6,
        "trained_new_soms": False, "recomputed_assignments": False,
        "source_hashes": input_hashes, "english_files_unchanged": english_hashes,
        "script_sha256": sha256(Path(__file__)),
        "renderer_sha256": {name: sha256(BASE / "codigos" / name) for name in (
            "37_figuras_ingles_mallas_SOM.py", "39_persistencia_variacion_tres_mallas_SOM.py")},
        "grid_checks": grid_checks, "figures": rendered,
        "output_sha256": {str(p.relative_to(target)): sha256(p)
                          for p in target.rglob("*") if p.is_file() and p.name != "trazabilidad_espanol.json"},
        "checks": ["51 readable PNGs", "51 unique resolved figure references",
                   "LaTeX labels/references resolved", "plotted numeric arrays/limits unchanged",
                   "English labels absent from visible plot text", "input tables and English figures unchanged"],
        "full_overleaf_compilation": "pending",
    }
    (target / "trazabilidad_espanol.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    zip_path = target.with_suffix(".zip")
    if zip_path.exists() and not refresh:
        raise FileExistsError(zip_path)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(target.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(target).as_posix())
    with zipfile.ZipFile(zip_path) as archive:
        assert archive.testzip() is None and len(archive.namelist()) == 57
    print(f"Validated Spanish update: {zip_path}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mallas-espanol", action="store_true",
                        help="Prepare only the 51 new three-grid figures and captions in Spanish")
    parser.add_argument("--refresh-mallas-espanol", action="store_true",
                        help="Refresh only the generated Spanish three-grid package")
    parser.add_argument("--refresh-mid", action="store_true",
                        help="Refresh only the new Spanish Mid PDF and its package copy")
    args = parser.parse_args()
    if args.mallas_espanol or args.refresh_mallas_espanol:
        create_spanish_grid_package(refresh=args.refresh_mallas_espanol)
        return
    if args.refresh_mid:
        if not OUT.is_dir():
            raise FileNotFoundError("Bilingual package has not been created.")
        create_spanish_mid_map(refresh=True)
        target = OUT / "espanol" / "avance_acuerdo_Mid.pdf"
        shutil.copy2(MID_PDF, target)
        manifest_path = OUT / "manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest[-1]["spanish_sha256"] = sha256(target)
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        print(f"Refreshed {target}")
        return
    if OUT.exists():
        raise FileExistsError(f"Review existing bilingual package first: {OUT}")
    assert SOURCE_ZIP.is_file() and OVERLEAF.is_dir()
    expected_members = {item[2] for item in FIGURES}
    with zipfile.ZipFile(SOURCE_ZIP) as archive:
        missing = expected_members - set(archive.namelist())
        if missing:
            raise FileNotFoundError(f"Missing English ZIP members: {sorted(missing)}")
        for _, name, _ in FIGURES[:-1]:
            if not (OVERLEAF / name).is_file():
                raise FileNotFoundError(f"Missing Spanish Overleaf image: {name}")
        create_spanish_mid_map()
        en_dir = OUT / "ingles"
        es_dir = OUT / "espanol"
        en_dir.mkdir(parents=True)
        es_dir.mkdir()
        manifest = []
        for number, name, member in FIGURES:
            en = en_dir / name
            es = es_dir / name
            en.write_bytes(archive.read(member))
            shutil.copy2(MID_PDF if number == 12 else OVERLEAF / name, es)
            manifest.append({"number": number, "filename": name,
                             "english_zip_member": member,
                             "english_sha256": sha256(en), "spanish_sha256": sha256(es),
                             "already_referenced_in_local_overleaf": number <= 11})
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Prepared {len(manifest)} matched pairs in {OUT}")


if __name__ == "__main__":
    main()
