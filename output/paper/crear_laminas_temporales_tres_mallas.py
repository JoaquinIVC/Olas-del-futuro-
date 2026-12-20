"""Add English figure captions and readings to the six code-39 time plots."""
from pathlib import Path
import shutil
import zipfile

from PIL import Image, ImageDraw, ImageFont


BASE = Path(__file__).resolve().parents[2]
SOURCE = BASE / "output" / "paper" / "figuras_temporales_tres_mallas_en"
OUT = BASE / "output" / "paper" / "figuras_temporales_tres_mallas_en_con_lecturas"
ZIP_PATH = BASE / "output" / "paper" / "SOM_figuras_temporales_tres_mallas_en_con_lecturas.zip"

GRIDS = {
    "5x5": {
        "nodes": [8, 20, 19],
        "annual_id": "01_5x5_annual",
        "monthly_id": "02_5x5_monthly",
    },
    "7x7": {
        "nodes": [19, 49, 47],
        "annual_id": "03_7x7_annual",
        "monthly_id": "04_7x7_monthly",
    },
    "10x10": {
        "nodes": [71, 100, 80],
        "annual_id": "05_10x10_annual",
        "monthly_id": "06_10x10_monthly",
    },
}


def wrap_text(draw, text, face, max_width):
    words = text.split()
    lines, current = [], ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if current and draw.textlength(candidate, font=face) > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def main():
    if OUT.exists() or ZIP_PATH.exists():
        raise FileExistsError("Review the existing temporal-with-readings package before replacing it.")

    original_dir = OUT / "original_figures"
    plate_dir = OUT / "figures_with_reading"
    original_dir.mkdir(parents=True)
    plate_dir.mkdir(parents=True)
    width, margin = 2400, 120
    max_plot_w, max_plot_h = width - 2 * margin, 1900
    regular = ImageFont.truetype(r"C:\Windows\Fonts\times.ttf", 44)
    italic = ImageFont.truetype(r"C:\Windows\Fonts\timesi.ttf", 42)

    plates = []
    for grid, info in GRIDS.items():
        node1, node2, node3 = info["nodes"]
        for kind, caption, reading in [
            (
                "annual",
                f"Annual frequency of selected SOM nodes {node1}, {node2}, and {node3} in the {grid} grid across the Historical, Mid RCP8.5, and End RCP8.5 20-year windows. Thin lines show individual models; the thick line shows the annual five-model mean.",
                f"These nodes represent the largest End-minus-Historical mean increase (node {node1}), the largest decrease (node {node2}), and the next-largest absolute change (node {node3}) in this grid. Read each 20-year window separately: the lines do not form a continuous time series. Node IDs are specific to this grid and cannot be matched directly to another grid.",
            ),
            (
                "monthly",
                f"Monthly frequency of selected SOM nodes {node1}, {node2}, and {node3} in the {grid} grid. Lines show the five-model mean; shaded bands show the model minimum–maximum range for each scenario.",
                f"Monthly frequencies use valid records for the same calendar month and scenario, pooled across the 20-year window, as the denominator. The shaded band describes spread among models, not a confidence interval. These node IDs are specific to the {grid} grid.",
            ),
        ]:
            source_name = f"39_{kind}_selected_{grid}.png"
            source_path = SOURCE / grid / source_name
            (original_dir / grid).mkdir(exist_ok=True)
            shutil.copy2(source_path, original_dir / grid / source_name)

            chart = Image.open(source_path).convert("RGB")
            scale = min(max_plot_w / chart.width, max_plot_h / chart.height)
            chart = chart.resize((round(chart.width * scale), round(chart.height * scale)), Image.Resampling.LANCZOS)
            probe = ImageDraw.Draw(Image.new("RGB", (width, 100), "white"))
            text_w = width - 2 * margin
            caption_lines = wrap_text(probe, caption, regular, text_w)
            reading_lines = wrap_text(probe, reading, italic, text_w)
            line_h = regular.getbbox("Ag")[3] - regular.getbbox("Ag")[1]
            text_h = 40 + (len(caption_lines) + len(reading_lines)) * (line_h + 10) + 30
            canvas = Image.new("RGB", (width, 70 + chart.height + text_h), "white")
            canvas.paste(chart, ((width - chart.width) // 2, 60))
            draw = ImageDraw.Draw(canvas)
            y = 60 + chart.height + 35
            for line in caption_lines:
                draw.text((margin, y), line, font=regular, fill=(20, 20, 20))
                y += line_h + 10
            y += 18
            for line in reading_lines:
                draw.text((margin, y), line, font=italic, fill=(20, 20, 20))
                y += line_h + 10

            plate_path = plate_dir / f"{info[kind + '_id']}_with_caption_and_reading.png"
            canvas.save(plate_path, format="PNG", dpi=(300, 300), optimize=True)
            plates.append((grid, kind, caption, reading, plate_path, canvas))

    pdf_pages = [entry[5].convert("RGB") for entry in plates]
    pdf_path = OUT / "SOM_temporal_figures_three_grids_with_readings.pdf"
    pdf_pages[0].save(pdf_path, "PDF", save_all=True, append_images=pdf_pages[1:],
                      resolution=300.0, quality=94, optimize=True)

    guide = [
        "# English captions and readings for the six temporal figures",
        "",
        "The caption and italicized reading appear directly below each chart, without a heading. The combined PDF contains all six plates, one per page.",
        "",
    ]
    for grid, kind, caption, reading, _, _ in plates:
        guide.extend([f"## {grid} — {kind.title()} frequency", "", caption, "", reading, ""])
    (OUT / "CAPTIONS_AND_READINGS_EN.md").write_text("\n".join(guide), encoding="utf-8")

    readme = """# Figuras temporales de las tres mallas con lectura en inglés

Este paquete contiene seis láminas PNG: una figura anual y una mensual para cada malla SOM 5×5, 7×7 y 10×10. Cada lámina conserva el gráfico original y añade debajo un pie y un párrafo de lectura en inglés, sin el rótulo “Recommended reading”. También se incluye un PDF de seis páginas, las seis imágenes originales y el resumen bilingüe de resultados.

Los nodos mostrados son específicos de su malla. Los mapas comparan escenarios dentro de cada malla; no se deben emparejar los nodos con el mismo número entre mallas.
"""
    (OUT / "README.md").write_text(readme, encoding="utf-8")
    shutil.copy2(SOURCE / "RESULTADOS_TRES_MALLAS_BILINGUE.md", OUT / "RESULTADOS_TRES_MALLAS_BILINGUE.md")
    shutil.copy2(Path(__file__), OUT / Path(__file__).name)

    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in OUT.rglob("*"):
            if path.is_file():
                archive.write(path, path.relative_to(OUT.parent))

    print(f"Created {len(plates)} temporal figure plates")
    print(f"ZIP: {ZIP_PATH}")
    print(f"PDF: {pdf_path}")


if __name__ == "__main__":
    main()
