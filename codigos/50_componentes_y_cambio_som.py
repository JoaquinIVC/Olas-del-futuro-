"""Visualiza la misma referencia Historical común en unidades físicas y frecuencia."""

import argparse
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize, TwoSlopeNorm
from matplotlib.patches import Rectangle
from matplotlib.ticker import FuncFormatter, MaxNLocator
import numpy as np
import pandas as pd


BASE = Path(__file__).resolve().parent.parent
SOM = BASE / "data/processed/som"
REF = SOM / "41/10x10"
COMP = REF / "comparaciones"
OUT = SOM / "50"
PROTOTIPOS = REF / "MULTIMODEL/Historical/41_prototipos.csv"
CAMBIOS = COMP / "41_cambios_referencia_multimodelo.csv"
ENSAMBLE = COMP / "41_ensamble_referencia_multimodelo.csv"
ACUERDO = COMP / "41_acuerdo_referencia_multimodelo.csv"
FUENTES = (PROTOTIPOS, CAMBIOS, ENSAMBLE, ACUERDO)
MODELOS = ("Access1.0", "CMCC-CM", "EC-EARTH", "MIROC5", "MRI-CGCM3")
NODOS = pd.Index(range(1, 101), name="SOM_nodo")
DESTACADOS = (28, 91)
END = "End RCP8.5"
FISICAS = ("Hm0 [m]", "Tpeak [s]", "windspeed", "MWD_grados", "winddir_grados")


def leer_end(ruta):
    datos = pd.read_csv(ruta)
    return datos.loc[datos["escenario"].eq(END)].drop(columns="escenario")


def cargar_datos():
    prototipos = pd.read_csv(PROTOTIPOS).set_index("SOM_nodo").sort_index()
    cambios = leer_end(CAMBIOS)
    ensamble = leer_end(ENSAMBLE).set_index("SOM_nodo").sort_index()
    acuerdo = leer_end(ACUERDO).set_index("SOM_nodo").sort_index()
    if not all(tabla.index.equals(NODOS) for tabla in (prototipos, ensamble, acuerdo)):
        raise ValueError("Los productos de la referencia común deben contener los mismos 100 nodos.")
    combinaciones = pd.MultiIndex.from_product([MODELOS, NODOS], names=["modelo", "SOM_nodo"])
    if not cambios.set_index(["modelo", "SOM_nodo"]).index.sort_values().equals(combinaciones):
        raise ValueError("Se necesita un cambio por cada combinación de los cinco modelos y 100 nodos.")
    if not ensamble.N_modelos.eq(len(MODELOS)).all():
        raise ValueError("El ensamble debe incluir los cinco modelos en todos los nodos.")

    frecuencias = ["Historical_pct", "Futuro_pct", "Delta_pp"]
    if not np.isfinite(prototipos[list(FISICAS)]).all().all() or not np.isfinite(cambios[frecuencias]).all().all():
        raise ValueError("La figura requiere valores físicos y frecuencias finitos.")
    if not ((prototipos[list(FISICAS[-2:])] >= 0) & (prototipos[list(FISICAS[-2:])] < 360)).all().all():
        raise ValueError("Las direcciones de los prototipos deben estar en el intervalo [0°, 360°).")
    np.testing.assert_allclose(cambios.Futuro_pct - cambios.Historical_pct, cambios.Delta_pp, atol=1e-10)
    np.testing.assert_allclose(cambios.groupby("modelo")[["Historical_pct", "Futuro_pct"]].sum(), 100, atol=1e-10)
    medias = cambios.groupby("SOM_nodo")[frecuencias].mean()
    np.testing.assert_allclose(medias.Delta_pp, ensamble.Delta_media_pp, atol=1e-10)
    acuerdos_calculados = cambios.assign(
        aumento=cambios.Delta_pp.gt(0), disminucion=cambios.Delta_pp.lt(0), sin_cambio=cambios.Delta_pp.eq(0)
    ).groupby("SOM_nodo")[["aumento", "disminucion", "sin_cambio"]].sum()
    pd.testing.assert_frame_equal(acuerdos_calculados, acuerdo[acuerdos_calculados.columns], check_dtype=False)
    return (prototipos[list(FISICAS)].join(medias[["Historical_pct", "Futuro_pct"]])
            .join(ensamble[["Delta_media_pp", "Delta_min_pp", "Delta_max_pp"]])
            .join(acuerdo))


def escala_fisica(valores, paso):
    minimo = paso * np.floor(valores.min() / paso)
    maximo = paso * np.ceil(valores.max() / paso)
    return Normalize(minimo, maximo)


def dibujar(tabla, idioma, *, par=None):
    es = idioma == "es"
    titulos = (
        ("Hm0 · altura significativa", "Tpeak · período pico", "Velocidad del viento",
         "MWD · dirección media del oleaje", "Dirección del viento", "End RCP8.5 − Historical")
        if es else
        ("Hm0 · significant wave height", "Tpeak · peak period", "Wind speed",
         "MWD · mean wave direction", "Wind direction", "End RCP8.5 − Historical")
    )
    unidades = ("m", "s", "Unidad sin verificar" if es else "Unit unverified", "°", "°",
                "Cambio de frecuencia (pp)" if es else "Frequency change (pp)")
    delta = tabla.Delta_media_pp
    limite = np.ceil(2 * delta.abs().max()) / 2
    normas = [escala_fisica(tabla[columna], paso) for columna, paso in zip(FISICAS[:3], (.5, 1, 2))]
    normas += [Normalize(0, 360), Normalize(0, 360), TwoSlopeNorm(0, -limite, limite)]
    mapas = ("viridis", "viridis", "viridis", "twilight_shifted", "twilight_shifted", "RdBu_r")
    ampliado = par is not None
    if ampliado:
        figura = plt.figure(figsize=(15.8 / 2.54, 8.55 / 2.54))
        ejes = [figura.add_axes((izquierda, .244, .367, .68)) for izquierda in (.082, .565)]
        inicio = 2 * (par - 1)
    else:
        figura, grilla = plt.subplots(2, 3, figsize=(10.7, 7.3))
        figura.subplots_adjust(left=.075, right=.975, bottom=.115, top=.855, wspace=.2, hspace=.47)
        ejes = grilla.flat
        inicio = 0

    columnas = (*FISICAS, "Delta_media_pp")
    for indice, eje in enumerate(ejes, start=inicio):
        valores = tabla[columnas[indice]].to_numpy().reshape(10, 10)
        if ampliado:
            bordes = np.arange(-.5, 10, 1)
            imagen = eje.pcolormesh(bordes, bordes, valores, cmap=mapas[indice], norm=normas[indice])
            eje.set_aspect("equal")
            eje.invert_yaxis()
            eje.set_xlabel("Columna SOM", fontsize=9, labelpad=1)
        else:
            imagen = eje.imshow(valores, cmap=mapas[indice], norm=normas[indice],
                                interpolation="nearest", origin="upper")
        eje.set_title(f"{chr(97 + indice)}) {titulos[indice]}", fontsize=10.4, loc="left", pad=5 if ampliado else 7)
        marcas = [0, 4, 9]
        tamano_marcas = 9 if ampliado else 7.7
        eje.set_xticks(marcas, labels=[1, 5, 10], fontsize=tamano_marcas)
        eje.set_yticks(marcas, labels=[1, 5, 10], fontsize=tamano_marcas)
        eje.tick_params(length=2, pad=2)
        eje.set_xticks(np.arange(-.5, 10, 1), minor=True)
        eje.set_yticks(np.arange(-.5, 10, 1), minor=True)
        eje.tick_params(which="minor", length=0)
        eje.grid(which="minor", color="white", linewidth=.48, alpha=.55)
        if ampliado or indice % 3 == 0:
            eje.set_ylabel("Fila SOM" if es else "SOM row", fontsize=9 if ampliado else 8.8)
        for nodo in DESTACADOS:
            fila, columna_nodo = divmod(nodo - 1, 10)
            esquina = (columna_nodo - .47, fila - .47)
            eje.add_patch(Rectangle(esquina, .94, .94, fill=False, ec="white", lw=2.6, zorder=3))
            eje.add_patch(Rectangle(esquina, .94, .94, fill=False, ec="#202530", lw=1.1, zorder=4))
            eje.text(columna_nodo, fila, str(nodo), ha="center", va="center", color="black",
                     fontsize=8.3 if ampliado else 6.6, weight="bold", zorder=5,
                     bbox={"boxstyle": "round,pad=.09", "fc": "white", "ec": "none", "alpha": .96})
        if indice in (3, 4):
            ticks = [0, 90, 180, 270, 360]
        elif indice == 5:
            ticks = np.linspace(-limite, limite, 5)
        else:
            ticks = MaxNLocator(nbins=4)
        if ampliado:
            posicion = eje.get_position()
            barra = figura.add_axes((posicion.x0, .106, posicion.width, .031))
            escala = figura.colorbar(imagen, cax=barra, location="bottom", ticks=ticks)
            escala.solids.set_rasterized(False)
            escala.solids.set_edgecolor("face")
        else:
            escala = figura.colorbar(imagen, ax=eje, location="bottom", shrink=.95, pad=.1,
                                     fraction=.08, aspect=26, ticks=ticks)
        escala.set_label(unidades[indice], fontsize=9 if ampliado else 8.5, labelpad=2)
        escala.ax.tick_params(length=2, labelsize=9 if ampliado else 7.8, pad=1)
        escala.outline.set_visible(False)
        if es:
            escala.ax.xaxis.set_major_formatter(FuncFormatter(lambda valor, _: f"{valor:g}".replace(".", ",")))

    if ampliado:
        figura.savefig(OUT / f"50_componentes_y_cambio_End_par{par}.pdf")
        plt.close(figura)
        return

    figura.text(.075, .957, "Estados de oleaje y viento y cambio de frecuencia" if es else
                "Wave and wind states and frequency change", color="#1a263b", fontsize=17.3, weight="bold")
    figura.text(.075, .919, "Referencia Historical común 10 × 10  ·  cinco modelos con el mismo peso" if es else
                "Common 10 × 10 Historical reference  ·  five equally weighted models",
                color="#43546a", fontsize=10.3)
    notas = ("Filas y columnas indican posición en la malla SOM. Recuadros: nodos 28 y 91.",
             "Ángulos en grados con escala circular. Convención desde/hacia por verificar. pp: puntos porcentuales.") if es else (
             "Rows and columns indicate position on the SOM lattice. Outlined cells: nodes 28 and 91.",
             "Angles in degrees with a circular scale. From/to convention unverified. pp: percentage points.")
    figura.text(.075, .047, notas[0] + "\n" + notas[1], fontsize=8.1, color="#43546a", linespacing=1.4)
    nombre = "50_componentes_y_cambio_End" + ("" if es else "_en")
    figura.savefig(OUT / f"{nombre}.png", dpi=260)
    figura.savefig(OUT / f"{nombre}.pdf")
    plt.close(figura)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pares-informe", action="store_true",
                        help="Genera tres PDF en español con dos mapas por página.")
    args = parser.parse_args()
    tabla = cargar_datos()
    OUT.mkdir(exist_ok=True)
    if args.pares_informe:
        for par in range(1, 4):
            dibujar(tabla, "es", par=par)
        print(OUT)
        return

    tabla.to_csv(OUT / "50_componentes_y_cambio_End.csv", encoding="utf-8-sig")
    tabla.loc[list(DESTACADOS)].to_csv(OUT / "50_nodos_destacados.csv", encoding="utf-8-sig")
    for idioma in ("es", "en"):
        dibujar(tabla, idioma)
    trazabilidad = {
        "referencia": "41: Historical de cinco modelos, SOM común 10x10",
        "escenario_futuro": END,
        "ponderacion": "media aritmética de cinco cambios End menos Historical por modelo y nodo",
        "nodos_destacados": DESTACADOS,
        "convencion_angular_verificada": False,
        "unidad_viento_verificada": False,
        "fuentes_sha256": {str(p.relative_to(BASE).as_posix()): hashlib.sha256(p.read_bytes()).hexdigest()
                            for p in (*FUENTES, Path(__file__))},
    }
    (OUT / "50_trazabilidad.json").write_text(json.dumps(trazabilidad, ensure_ascii=False, indent=2), encoding="utf-8")
    print(tabla.loc[list(DESTACADOS)].to_string())
    print(OUT)


if __name__ == "__main__":
    main()
