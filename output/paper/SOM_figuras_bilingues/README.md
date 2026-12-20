# Paquete bilingüe de figuras del informe SOM

Este paquete reúne **12 parejas de figuras**: una versión con texto dentro de la imagen en `espanol/` y otra en `ingles/`. Las primeras **11** ya se referencian en la copia local de Overleaf del 2 de octubre; la figura 12 (`avance_acuerdo_Mid.pdf`) es nueva. Cada carpeta tiene una guía con **pie sugerido y lectura recomendada para cada imagen**.

Los archivos de ambas carpetas tienen **el mismo nombre que espera el `\includegraphics` actual**. El nombre puede estar en español aunque el contenido de la imagen esté en inglés; esto evita cambiar 11 rutas en LaTeX. Las versiones inglesas se tomaron del ZIP `SOM_figuras_overleaf_ingles.zip` entregado por el usuario. Las españolas 01–11 proceden de la copia local de Overleaf; la 12 se generó con los resultados validados del código 33.

## Para mantener el informe en español

No hace falta sustituir nada: las 11 imágenes españolas ya están en `figuras/` del informe. La carpeta `espanol/` es una copia ordenada de respaldo más la nueva figura Mid. Puedes consultar `espanol/LECTURAS_RECOMENDADAS.md` para mejorar los pies y explicaciones.

## Para ver las imágenes en inglés con pocos cambios

Sube la carpeta `ingles/` a la raíz de tu proyecto Overleaf. En `main.tex`, cambia una sola línea:

```tex
% Actual:
\graphicspath{{figuras/}}
% Para dar prioridad a las figuras inglesas y conservar las originales como respaldo:
\graphicspath{{ingles/}{figuras/}}
```

Así las **11 figuras ya referenciadas** aparecen en inglés sin modificar sus comandos `\includegraphics`. Si quieres volver a las imágenes españolas, restaura `\graphicspath{{figuras/}}`. Los pies de figura escritos en el documento LaTeX siguen en español: para un manuscrito totalmente inglés habría que traducirlos con los textos de `ingles/RECOMMENDED_READINGS.md`.

La figura nueva `avance_acuerdo_Mid.pdf` **no aparece todavía en el informe**; agregarla requiere una figura adicional en LaTeX. Su lectura se explica en ambas guías y debe ir junto al mapa `avance_cambio_Mid.pdf`.

## Alcance y cuidado de interpretación

- Los mapas de cambio y acuerdo comparan **Mid − Historical** o **End − Historical** dentro del mismo SOM 10×10.
- El color de los mapas de acuerdo es un conteo de modelos que coinciden en el signo del cambio medio; no expresa la magnitud ni significancia estadística.
- El paquete no cambia los resultados ni modifica el proyecto Overleaf en línea.
- `manifest.json` registra la fuente y huellas SHA-256 de cada pareja de figuras.
