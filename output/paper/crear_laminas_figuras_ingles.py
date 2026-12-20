"""Assemble English SOM figures with their captions and recommended readings.

The source figures and interpretations are existing project products. This
script only lays them out as standalone, report-style figure plates.
"""
from pathlib import Path
import shutil
import textwrap
import zipfile

from PIL import Image, ImageDraw, ImageFont
import pypdfium2 as pdfium


BASE = Path(__file__).resolve().parents[2]
SOURCE = BASE / "output" / "paper" / "SOM_figuras_bilingues" / "ingles"
OUT = BASE / "output" / "paper" / "SOM_figuras_ingles_con_lectura"
ZIP_PATH = BASE / "output" / "paper" / "SOM_figuras_ingles_con_lectura.zip"

FIGURES = [
    {
        "id": "02_correlation",
        "source": "som_correlacion_variables.png",
        "caption": "Pearson correlation among scalar wave and wind variables.",
        "reading": "Several wave-period variables are strongly associated, notably Tz, Tm01, and Tm10. This motivated PCA as a way to reduce redundancy. Correlation does not establish causation.",
    },
    {
        "id": "03_weighted_pca",
        "source": "som_pca_ponderado_varianza.png",
        "caption": "Cumulative variance explained in the 12-dimensional standardized and weighted space; eight principal components are retained.",
        "reading": "The eight components explain 96.40% of variance in the preprocessed space. This is not a percentage of each physical variable or of future climate variability.",
    },
    {
        "id": "04_grid_validation",
        "source": "som_validacion_mallas.png",
        "caption": "Quantization error (QE) and topographic error (TE) for the 5×5, 7×7, and 10×10 grids in the same PCA space.",
        "reading": "The 10×10 grid has the lowest QE and TE among these three tested grids, with no empty nodes. This supports its selection among the candidates; it does not establish a universal optimum.",
    },
    {
        "id": "05_prototype_hm0",
        "source": "32_mapa_nodos_Hm0.png",
        "caption": "Reconstructed significant wave height for each prototype in the global 10×10 SOM.",
        "reading": "A cell is a multivariate state, not a location at sea. Its Hm0 value is a fixed prototype property; climate scenarios change how often that state is occupied, not the prototype itself.",
    },
    {
        "id": "06_u_matrix",
        "source": "32_U_Matrix_SOM.png",
        "caption": "Mean distance between each SOM prototype and its neighboring prototypes in the 10×10 grid.",
        "reading": "Contrasts show where states are more or less similar in PCA space. The scale is not a geographic distance.",
    },
    {
        "id": "07_mid_change",
        "source": "avance_cambio_Mid.pdf",
        "caption": "Equal-weight mean of five model-specific changes in node frequency: Mid RCP8.5 minus Historical, in percentage points.",
        "reading": "Historical frequency is subtracted from Mid within each model and node before averaging the five changes. For example, node 5 increases by +0.356 pp and node 100 decreases by −0.351 pp in the mean. Colors describe redistribution of states, not a uniform change in wave height.",
    },
    {
        "id": "08_end_change",
        "source": "avance_cambio_End.pdf",
        "caption": "Equal-weight mean of five model-specific changes in node frequency: End RCP8.5 minus Historical, in percentage points.",
        "reading": "Node 71 increases by +0.508 pp and node 100 decreases by −0.859 pp in the mean. Higher node frequency means that state is observed more often; it does not mean its prototype has intensified. The Mid and End maps use a common color scale.",
    },
    {
        "id": "09_end_sign_agreement",
        "source": "avance_acuerdo_End.pdf",
        "caption": "Number of models (out of five) whose End RCP8.5 minus Historical change shares the sign of the five-model mean change.",
        "reading": "Color counts agreement in direction, not change magnitude. At node 100, all five models show a decrease; the End mean-change map gives the direction and size of the change. Five-of-five agreement is not a statistical significance test.",
    },
    {
        "id": "10_persistence",
        "source": "avance_persistencia.pdf",
        "caption": "Changes in record frequency, number of periods per year, and mean period duration for three selected nodes; diamonds: five-model means; segments: model minimum–maximum ranges.",
        "reading": "A period consists of consecutive 3-hour records assigned to the same node. Frequency can change through the number of periods, their duration, or both. Ranges are not confidence intervals; persistence and intensity are distinct quantities.",
    },
    {
        "id": "11_annual_variation",
        "source": "36_variacion_anual_nodos_5_71_100.png",
        "caption": "Annual frequency of nodes 5, 71, and 100 within each 20-year window. Thin lines show individual models; the thick line shows the annual five-model mean.",
        "reading": "Each column covers different calendar years. Compare levels and variability across windows; the lines do not form a continuous time series across 2004, 2026, and 2081.",
    },
    {
        "id": "12_monthly_cycle",
        "source": "36_ciclo_mensual_nodos_5_71_100.png",
        "caption": "Monthly frequency of nodes 5, 71, and 100. The line shows the five-model mean and the band the model minimum–maximum range.",
        "reading": "Node frequency uses valid records from the relevant month and scenario as its denominator. The band describes model spread, not a confidence interval.",
    },
    {
        "id": "S1_mid_sign_agreement_additional",
        "source": "avance_acuerdo_Mid.pdf",
        "caption": "Number of models (out of five) whose Mid RCP8.5 minus Historical change shares the sign of the five-model mean change.",
        "reading": "Node 5 increases by +0.356 pp and node 100 decreases by −0.351 pp, both with five-of-five agreement. The agreement map alone does not show those signs or magnitudes: read it alongside the Mid mean-change map. Historical is the baseline, so a Historical agreement map is undefined without another comparison window.",
        "additional": True,
    },
]


def font(path, size):
    return ImageFont.truetype(path, size)


def render_source(path):
    if path.suffix.lower() == ".png":
        return Image.open(path).convert("RGB")
    document = pdfium.PdfDocument(str(path))
    if len(document) != 1:
        raise ValueError(f"Expected a one-page figure: {path.name}")
    page = document[0]
    bitmap = page.render(scale=3.0, rotation=0)
    image = bitmap.to_pil().convert("RGB")
    page.close()
    document.close()
    return image


def wrap_text(draw, text, face, max_width):
    words = text.split()
    lines = []
    current = ""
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


def add_paragraph(draw, y, text, face, color, max_width, line_gap=8):
    line_height = face.getbbox("Ag")[3] - face.getbbox("Ag")[1]
    for line in wrap_text(draw, text, face, max_width):
        draw.text((0, y), line, font=face, fill=color)
        y += line_height + line_gap
    return y


def make_plate(item, index, font_regular, font_bold, font_italic):
    source = render_source(SOURCE / item["source"])
    canvas_width = 2400
    margin = 120
    plot_max_width = canvas_width - 2 * margin
    plot_max_height = 2100
    scale = min(plot_max_width / source.width, plot_max_height / source.height)
    target_size = (round(source.width * scale), round(source.height * scale))
    source = source.resize(target_size, Image.Resampling.LANCZOS)

    text_width = canvas_width - 2 * margin
    dummy = Image.new("RGB", (canvas_width, 100), "white")
    draw = ImageDraw.Draw(dummy)
    caption = item["caption"]
    reading = item["reading"]
    prefix = f"Figure {index + 1}. " if not item.get("additional") else "Additional figure. "
    caption_lines = wrap_text(draw, prefix + caption, font_regular, text_width)
    reading_lines = wrap_text(draw, reading, font_regular, text_width)
    line_h = font_regular.getbbox("Ag")[3] - font_regular.getbbox("Ag")[1]
    total_text_height = (
        40
        + len(caption_lines) * (line_h + 10)
        + 24
        + len(reading_lines) * (line_h + 10)
        + 60
    )
    canvas_height = 90 + source.height + total_text_height
    canvas = Image.new("RGB", (canvas_width, canvas_height), "white")
    canvas.paste(source, ((canvas_width - source.width) // 2, 70))
    draw = ImageDraw.Draw(canvas)
    y = 70 + source.height + 40
    x = margin
    for line in caption_lines:
        draw.text((x, y), line, font=font_regular, fill=(20, 20, 20))
        y += line_h + 10
    y += 24
    for line in reading_lines:
        draw.text((x, y), line, font=font_italic, fill=(20, 20, 20))
        y += line_h + 10
    return canvas


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    raw_dir = OUT / "original_english_figures"
    plate_dir = OUT / "figures_with_reading"
    raw_dir.mkdir(exist_ok=True)
    plate_dir.mkdir(exist_ok=True)

    regular_path = r"C:\Windows\Fonts\times.ttf"
    bold_path = r"C:\Windows\Fonts\timesbd.ttf"
    italic_path = r"C:\Windows\Fonts\timesi.ttf"
    regular = font(regular_path, 44)
    bold = font(bold_path, 44)
    italic = font(italic_path, 42)

    plates = []
    for number, item in enumerate(FIGURES, start=1):
        shutil.copy2(SOURCE / item["source"], raw_dir / item["source"])
        plate = make_plate(item, number, regular, bold, italic)
        plate_path = plate_dir / f"{item['id']}_with_reading.png"
        plate.save(plate_path, format="PNG", dpi=(300, 300), optimize=True)
        plates.append((item, plate_path, plate))

    combined_pdf = OUT / "SOM_english_figures_with_readings.pdf"
    pdf_pages = [entry[2].convert("RGB") for entry in plates]
    pdf_pages[0].save(
        combined_pdf,
        "PDF",
        save_all=True,
        append_images=pdf_pages[1:],
        resolution=300.0,
        quality=94,
        optimize=True,
    )

    lines = [
        "# English figure captions and readings",
        "",
        "Each caption is followed directly by its italicized reading, without a reading heading, in the PNG plates. The combined PDF contains one figure per page.",
        "",
    ]
    for number, (item, _, _) in enumerate(plates, start=1):
        label = "Additional figure (not in the current Overleaf report)" if item.get("additional") else f"Figure {number + 1}"
        lines.extend([
            f"## {label}: {item['id']}",
            "",
            f"**Caption:** {item['caption']}",
            "",
            f"**Reading:** {item['reading']}",
            "",
        ])
    (OUT / "RECOMMENDED_READINGS_EN.md").write_text("\n".join(lines), encoding="utf-8")

    readme = """# English SOM figures with captions and readings

This package contains 12 standalone figure plates. Each PNG shows the original English chart followed by its English caption and an italicized reading paragraph, with no reading heading, following the example supplied by the author. The multipage PDF contains the same 12 plates, one per page.

`original_english_figures/` preserves the source charts without added text. `figures_with_reading/` contains the ready-to-view PNG plates. Figure numbers 2–12 match the existing quantitative figures in the Overleaf report; the additional Mid sign-agreement map is marked as additional because it is not currently referenced there.

The package changes only presentation. It does not recalculate the SOM, PCA, assignments, frequencies, or climate-change results. For an English Overleaf document, use the original charts with the captions in `RECOMMENDED_READINGS_EN.md`; use the PNG plates when the caption and reading should remain visibly attached to the image.
"""
    (OUT / "README_EN.md").write_text(readme, encoding="utf-8")

    shutil.copy2(Path(__file__), OUT / Path(__file__).name)
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in OUT.rglob("*"):
            if path.is_file():
                archive.write(path, path.relative_to(OUT.parent))

    print(f"Created {len(plates)} English figure plates")
    print(f"ZIP: {ZIP_PATH}")
    print(f"PDF: {combined_pdf}")


if __name__ == "__main__":
    main()
