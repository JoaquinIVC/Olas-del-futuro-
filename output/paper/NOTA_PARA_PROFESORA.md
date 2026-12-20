# Material de revisión: SOM de oleaje y viento en Valparaíso

Se prepararon figuras cuantitativas en inglés y código reproducible para la revisión del manuscrito. La carpeta `report_figures_en` contiene doce figuras correspondientes a los gráficos cuantitativos usados en el informe, incluidos mapas de cambio y acuerdo para **Mid RCP8.5 − Historical** y **End RCP8.5 − Historical**. La carpeta `figures_en` del código 37 contiene 99 mapas: para cada malla 5×5, 7×7 y 10×10 se incluye una figura independiente por cada una de las 15 combinaciones modelo–escenario, además de diferencias por modelo, medias multimodelo y acuerdos de signo.

La comparación adicional de 5×5 y 7×7 reutiliza los pesos SOM ya entrenados y evaluados por el código 29. Se reconstruyeron los scores con los parámetros PCA previamente validados y se asignaron los 876.551 registros válidos a cada malla. **No se entrenó un SOM nuevo ni se recalculó el PCA.** La ocupación coincide exactamente con el código 29 en las tres mallas; para 10×10, las frecuencias, cambios y acuerdos reproducen el código 33. Las diferencias se calculan siempre entre escenarios dentro de una misma malla. Un número de nodo no identifica el mismo prototipo entre mallas distintas.

## Aclaración del mapa consultado

El mapa originalmente titulado «End RCP8.5 − Historical: acuerdo de signo» representa **la diferencia End menos Historical**, no el escenario End por separado. En cada nodo se calcula primero, para cada uno de los cinco modelos, el cambio de frecuencia en puntos porcentuales. Luego se calcula la media de esos cinco cambios. El color del mapa de acuerdo cuenta cuántos modelos tienen el mismo **signo** que esa media. Por ejemplo, un valor 5 indica coincidencia de los cinco modelos en la dirección del cambio. Para saber si se trata de aumento o disminución y cuánto cambia la frecuencia, hay que mirar el mapa adyacente de cambio medio. Se generaron también los mapas equivalentes para **Mid menos Historical**, más mapas separados de cuántos modelos aumentan y cuántos disminuyen.

La concordancia de signo es descriptiva: **no es una prueba de significancia estadística**. Los modelos climáticos tampoco se tratan como réplicas independientes. Los mapas muestran redistribución de frecuencia entre estados multivariados; no implican que toda la altura de ola aumente o disminuya.

## Revisión rápida de los nuevos resultados

| Malla | Nodos ocupados | Mid: acuerdo 5/5 | End: acuerdo 5/5 | Mid: acuerdo ≥4/5 | End: acuerdo ≥4/5 |
|---|---:|---:|---:|---:|---:|
| 5×5 | 25/25 | 12 | 12 | 14 | 18 |
| 7×7 | 49/49 | 16 | 19 | 29 | 33 |
| 10×10 | 100/100 | 20 | 36 | 58 | 69 |

Estos conteos no deben compararse como si los nodos fueran equivalentes entre mallas; cada malla tiene distinta resolución y distintos prototipos. Las métricas de validación siguen favoreciendo la malla 10×10 entre las tres opciones evaluadas: QE 1,445573 y TE 0,032880. Los mapas de 5×5 y 7×7 permiten examinar si el patrón general persiste con otra resolución.

## Archivos

- `SOM_figures_english.zip`: figuras para el artículo y las 99 combinaciones de mapas en inglés.
- `SOM_source_code_review.zip`: scripts del proyecto, nota metodológica y trazabilidad del análisis 37.
- `README_figures_en.md`: explicación y pies de figura en inglés listos para adaptar al artículo.

Los archivos existentes del informe español y sus resultados validados permanecen intactos. Antes de afirmar significancia estadística en el artículo, se necesitaría una evaluación formal de incertidumbre; los mapas actuales solo describen magnitud y concordancia entre modelos.
