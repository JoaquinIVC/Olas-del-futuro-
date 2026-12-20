# Verificación de metadatos de viento y direcciones

Fecha: 9 de octubre de 2026. Base de análisis: `data/processed/database oleaje viento valparaiso.csv`.

## Resultado

**La unidad de `windspeed` y la convención angular de `winddir`, `wavePWD` y `waveMWD` no se pueden confirmar con los archivos originales disponibles.** No se deben presentar como datos confirmados en el informe. El procesamiento SOM existente no necesita repetirse para documentar esta incertidumbre.

El usuario confirmó que no dispone de la ficha técnica original de `DATA offshore`.

## Evidencia local

- Los siete CSV del paquete `DATA offshore` contienen las columnas `windspeed`, `winddir`, `wavePWD` y `waveMWD`, sin unidades, diccionario ni comentarios de metadatos. Los tres ZIP originales descargados contienen únicamente esos siete CSV.
- `codigos/06 dataset valparaiso.py` extrae `windspeed` y `winddir` de los CSV y los incorpora al maestro sin conversión de unidades ni inversión angular. `codigos/13_database_csv_oleaje_viento.py` los copia a la base de trabajo. PWD y MWD proceden de la base de oleaje y aparecen como `PWD [ N]` y `MWD [ N]`; el sufijo `[ N]` no define por sí solo si el ángulo indica procedencia o propagación.
- En los 876.560 registros de la base, `windspeed` va de 0,167 a 23,416 (mediana 7,624). Son magnitudes plausibles para m/s, pero su distribución no demuestra la unidad.
- `winddir` y `MWD [ N]` están dentro de 0°–360°. Hay un registro de `PWD [ N]` con 660,25584° (MIROC5, Historical, 1999-06-24 15:00); equivale circularmente a 300,25584°. Los códigos 27, 28 y 30 aplican seno/coseno, por lo que ese valor tiene la misma representación circular que 300,25584°. Se conserva el dato original y se deja señalado para control de calidad; no se reentrenó el SOM.
- `codigos/10 objetivo1 graficos viento.py` asigna sectores cardinales a `winddir` para visualizar una rosa de viento. Esa elección de visualización no sustituye la ficha del productor.
- Los documentos locales `Hito 1.docx`, `Informe_Metodo_SOM_Valparaiso.docx` y `Clustering 100 Datos Valparaiso.docx` no aportan una definición original. Este último advierte expresamente que la unidad de `windspeed` requiere verificación documental.

## Contexto externo, sin atribución automática a estos CSV

El [manual de WAVEWATCH III v4.18 de NOAA](https://polar.ncep.noaa.gov/waves/wavewatch/manual.v4.18.pdf) define su campo de viento `WND` en m/s y su dirección media de oleaje `DIR` según convención meteorológica. Los [productos GRIB operativos de NOAA](https://polar.ncep.noaa.gov/waves/products.shtml) documentan algunas direcciones según convención oceanográfica. Estas salidas pueden usar convenciones distintas y no identifican directamente las columnas renombradas del paquete `DATA offshore`.

La publicación [Winckler et al. (2023)](https://mdpi-res.com/d_attachment/sustainability/sustainability-15-05883/article_deploy/sustainability-15-05883.pdf) describe proyecciones chilenas de oleaje WAVEWATCH III con los mismos períodos y varios de los modelos climáticos, pero no proporciona el diccionario de variables de estos siete CSV. Es una pista de procedencia, no una prueba de la unidad o la convención del archivo recibido.

## Cómo cerrar la verificación

Pedir a quien entregó `DATA offshore` la ficha técnica o el archivo NetCDF original con atributos `units`, `standard_name` y descripción de cada variable. Las preguntas concretas son:

1. ¿`windspeed` está en m/s? ¿Es viento a 10 m y con qué tratamiento respecto de corrientes?
2. ¿`winddir`, `wavePWD` y `waveMWD` se miden en grados horarios desde el norte verdadero?
3. ¿Cada ángulo indica **de dónde viene** o **hacia dónde va** el viento/oleaje?
4. ¿Se aplicó alguna conversión al exportar los CSV desde la salida original del modelo?
5. ¿El valor de `wavePWD` de 660,25584° es un error de exportación o una dirección sin normalizar?

Hasta recibir esa ficha, usar `windspeed (escala original)` y `dirección (grados)` sin añadir m/s ni interpretar los puntos cardinales como procedencia o propagación. En el informe compartido ya existe una advertencia metodológica; no se modificaron las figuras ni el SOM por esta auditoría.
