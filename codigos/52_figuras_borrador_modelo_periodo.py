"""Genera láminas físicas de los 15 SOM independientes 10×10 del código 41."""

from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import matplotlib

matplotlib.use('Agg')

import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.colors import Normalize
from matplotlib.ticker import FuncFormatter
import numpy as np
import pandas as pd


BASE = Path(__file__).resolve().parent.parent
SOM = BASE / 'data' / 'processed' / 'som' / '41' / '10x10'
SALIDA = BASE / 'output' / 'paper' / 'Borrador_figuras_SOM_20261121'
MODELOS = (
    ('Access1.0', 'Access1_0'),
    ('CMCC-CM', 'CMCC-CM'),
    ('EC-EARTH', 'EC-EARTH'),
    ('MIROC5', 'MIROC5'),
    ('MRI-CGCM3', 'MRI-CGCM3'),
)
PERIODOS = (
    ('Historical', 'Historical', '1985-2004'),
    ('Mid RCP8.5', 'Mid_RCP8_5', '2026-2045'),
    ('End RCP8.5', 'End_RCP8_5', '2081-2100'),
)
# Cada escala cubre los extremos de los 1.500 prototipos de los mapas independientes.
VARIABLES = (
    ('Hm0 [m]', 'Hm0 · Altura significativa', 'm', 'viridis', (1.5, 2, 2.5, 3, 3.5, 4, 4.5)),
    ('Tpeak [s]', 'Tpeak · Período de pico', 's', 'viridis', (9, 11, 13, 15, 17, 19)),
    ('MWD_grados', 'MWD · Dirección media del oleaje', '°', 'twilight_shifted', (0, 90, 180, 270, 360)),
    ('windspeed', 'Velocidad del viento', 'Escala original', 'viridis', (2, 4, 6, 8, 10, 12, 14)),
    ('winddir_grados', 'Dirección del viento', '°', 'twilight_shifted', (0, 90, 180, 270, 360)),
)
NODOS = pd.Index(range(1, 101), name='SOM_nodo')
ANCHO_PAGINA = 297
ALTO_PAGINA = 210
LADO_MALLA = 62
CENTROS_X = (60, 148.5, 237, 104.25, 192.75)
BASES_Y = (120, 120, 120, 31, 31)
TINTA = '#172c3a'
TEXTO_SECUNDARIO = '#405462'


def leer_prototipos(ruta):
    tabla = pd.read_csv(ruta).set_index('SOM_nodo').sort_index()
    if not tabla.index.equals(NODOS):
        raise ValueError(f'{ruta}: se necesitan exactamente los nodos 1 a 100.')
    for columna, _, _, paleta, marcas in VARIABLES:
        valores = tabla[columna].to_numpy()
        if not np.isfinite(valores).all():
            raise ValueError(f'{ruta}: {columna} contiene valores no finitos.')
        if valores.min() < marcas[0] or valores.max() > marcas[-1]:
            raise ValueError(f'{ruta}: la escala compartida no cubre {columna}.')
        if paleta == 'twilight_shifted' and valores.max() >= 360:
            raise ValueError(f'{ruta}: {columna} debe pertenecer al intervalo [0°, 360°).')
    return tabla


def dibujar_lamina(tabla, modelo, periodo, anios, numero, total):
    figura = plt.figure(figsize=(ANCHO_PAGINA / 25.4, ALTO_PAGINA / 25.4), facecolor='white')
    figura.text(.077, .945, f'{modelo} · {periodo}', ha='left', va='center',
                fontsize=23, fontweight='bold', color=TINTA)
    figura.text(.078, .91, f'{anios}  |  Prototipos del SOM independiente de 10 × 10', ha='left',
                fontsize=11, color=TEXTO_SECUNDARIO)
    figura.text(.925, .946, 'Borrador del suplemento', ha='right', va='center',
                fontsize=10.5, color=TEXTO_SECUNDARIO)

    bordes = np.arange(0.5, 11)
    for i, (variable, centro, base) in enumerate(zip(VARIABLES, CENTROS_X, BASES_Y, strict=True)):
        columna, titulo, unidad, paleta, marcas = variable
        izquierda = (centro - LADO_MALLA / 2) / ANCHO_PAGINA
        ancho = LADO_MALLA / ANCHO_PAGINA
        eje = figura.add_axes((izquierda, base / ALTO_PAGINA, ancho, LADO_MALLA / ALTO_PAGINA))
        valores = tabla[columna].to_numpy().reshape(10, 10)
        mapa = eje.pcolormesh(bordes, bordes, valores, cmap=paleta, norm=Normalize(marcas[0], marcas[-1]))
        eje.set_aspect('equal')
        eje.invert_yaxis()
        eje.set_title(f'{chr(97 + i)}) {titulo}', fontsize=11.2, loc='left', pad=6, color=TINTA)
        eje.set_xlabel('Columna SOM', fontsize=9, labelpad=2)
        eje.set_ylabel('Fila SOM', fontsize=9, labelpad=2)
        eje.set_xticks([1, 5, 10])
        eje.set_yticks([1, 5, 10])
        eje.set_xticks(bordes[1:-1], minor=True)
        eje.set_yticks(bordes[1:-1], minor=True)
        eje.tick_params(length=2, pad=2, labelsize=9)
        eje.tick_params(which='minor', length=0)
        eje.grid(which='minor', color='white', linewidth=.45, alpha=.54)
        for borde in eje.spines.values():
            borde.set_linewidth(.6)

        espacio_barra = figura.add_axes((izquierda, (base - 12.5) / ALTO_PAGINA, ancho, 2.6 / ALTO_PAGINA))
        barra = figura.colorbar(mapa, cax=espacio_barra, orientation='horizontal', ticks=marcas)
        barra.solids.set_rasterized(False)
        barra.solids.set_edgecolor('face')
        barra.outline.set_visible(False)
        barra.ax.xaxis.set_major_formatter(FuncFormatter(lambda valor, _: f'{valor:g}'.replace('.', ',')))
        barra.ax.tick_params(length=2.2, labelsize=9, pad=1.5)
        barra.set_label(unidad, fontsize=9, labelpad=1.6)

    figura.text(.077, .028, 'Código 41  ·  Escalas comunes a las 15 láminas  ·  Unidad de velocidad del viento y convención desde/hacia por verificar.',
                fontsize=8.8, color=TEXTO_SECUNDARIO)
    figura.text(.925, .028, f'{numero:02d} / {total}', ha='right', fontsize=10, color=TEXTO_SECUNDARIO)
    return figura


def main():
    datos = []
    for grupo, (periodo, carpeta_periodo, anios) in enumerate(PERIODOS, 1):
        for modelo, carpeta_modelo in MODELOS:
            ruta = SOM / carpeta_modelo / carpeta_periodo / '41_prototipos.csv'
            carpeta_zip = f'{grupo:02d}_{carpeta_periodo}'
            datos.append((leer_prototipos(ruta), ruta, modelo, periodo, anios, carpeta_zip, carpeta_modelo))

    SALIDA.mkdir(parents=True, exist_ok=True)
    nombre_atlas = 'Borrador_15_figuras_SOM_modelo_periodo.pdf'
    nombre_zip = 'Borrador_15_figuras_SOM_individuales.zip'
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'pdf.fonttype': 42})
    with TemporaryDirectory(dir=SALIDA) as temporal:
        carpeta = Path(temporal)
        with PdfPages(carpeta / nombre_atlas, metadata={
            'Title': 'Borrador del suplemento SOM Valparaíso',
            'Subject': 'Cinco mapas físicos por modelo y período. Prototipos 10×10 del código 41.',
        }) as atlas, ZipFile(carpeta / nombre_zip, 'w', compression=ZIP_DEFLATED) as paquete:
            for numero, (tabla, ruta, modelo, periodo, anios, grupo, carpeta_modelo) in enumerate(datos, 1):
                nombre = f'{numero:02d}_{carpeta_modelo}.pdf'
                figura = dibujar_lamina(tabla, modelo, periodo, anios, numero, len(datos))
                destino = carpeta / nombre
                figura.savefig(destino, metadata={
                    'Title': f'{modelo} | {periodo} ({anios})',
                    'Subject': f'Prototipos reconstruidos de {ruta.relative_to(BASE).as_posix()}',
                })
                atlas.savefig(figura)
                paquete.write(destino, f'{grupo}/{nombre}')
                plt.close(figura)
        for nombre in (nombre_atlas, nombre_zip):
            (carpeta / nombre).replace(SALIDA / nombre)

    print(f'{len(datos)} láminas generadas en {SALIDA}')


if __name__ == '__main__':
    main()
