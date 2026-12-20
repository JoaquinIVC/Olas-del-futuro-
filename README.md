# Olas del futuro

Proyecto de título de Joaquín Vilugrón sobre la clasificación conjunta del oleaje y el viento frente a Valparaíso mediante mapas autoorganizados (SOM). Compara cinco modelos climáticos en Historical (1985–2004), Mid RCP8.5 (2026–2045) y End RCP8.5 (2081–2100), con registros cada tres horas.

## Informes, código y resultados

- [Informe de investigación compilado](output/pdf/Informe_Overleaf_SOM_Valparaiso.pdf) y [fuentes LaTeX](output/overleaf/informe_compartido/). Para compilar las fuentes, utiliza `main.tex` con PDFLaTeX y Biber, o importa el directorio a Overleaf.
- [Códigos de análisis](codigos/) y [resultados procesados](data/processed/). Los subdirectorios de `data/processed/som/` identifican los resultados por número de código.
- [Presentaciones de defensa](output/defensa/), [figuras y material para el artículo](output/paper/) y [guía de estudio](output/estudio/GUIA_DE_ESTUDIO_SOM_VALPARAISO.md).
- [Datos y materiales complementarios](DATOS.md). Incluye la ubicación de los insumos originales, la base definitiva, los resultados de mayor tamaño y la memoria UNAB.

## Reproducir o consultar el análisis

1. Crea un entorno de Python y ejecuta `python -m pip install -r requirements.txt`. La revisión del repositorio utilizó Python 3.14.
2. Descarga los datos requeridos y restituye las rutas descritas en [DATOS.md](DATOS.md). La base definitiva que usa el SOM está en `data/processed/database oleaje viento valparaiso.csv`.
3. Consulta los archivos guardados antes de reejecutar un código. La numeración incluye ensayos y versiones anteriores. El flujo asociado al análisis final está documentado en el informe. El código 41 ajusta las referencias históricas, el 44 analiza persistencia y variación temporal, el 45 compara mallas y el 46 evalúa sensibilidad al remuestreo temporal. Los códigos 48, 50 y 51 complementan las figuras y las pruebas de sensibilidad.

La base definitiva contiene 876.560 registros, de los cuales 876.551 fueron válidos para el análisis. En la referencia Historical común de 10×10, la redistribución media de frecuencias fue de 6,21 puntos porcentuales en Mid y 11,92 en End, respecto de Historical.
