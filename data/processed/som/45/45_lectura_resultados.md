# Código 45 — síntesis entre las tres mallas

Fecha: 26 de octubre de 2026.

## Pregunta y método

¿La conclusión de que End se separa más de Historical que Mid depende de escoger la malla 10×10? Se compararon 5×5, 7×7 y 10×10 usando, en cada caso, su propia referencia Historical **común a los cinco modelos**. No se equipararon números de nodo entre mallas.

La medida de redistribución para un modelo y escenario es `0,5 × suma sobre nodos de |frecuencia_futura − frecuencia_Historical|`, expresada en puntos porcentuales (pp). Su valor indica qué porcentaje mínimo de ocupación cambia de celda en esa partición. Como la partición cambia con la resolución, **las magnitudes absolutas de mallas distintas no son directamente equiparables**; se examina el orden Mid/End dentro de cada malla y modelo.

## Resultado principal calculado

| Malla | Mid: media de cinco modelos (pp) | End: media de cinco modelos (pp) | Modelos con End > Mid |
|---|---:|---:|---:|
| 5×5 | 4,938 | 10,641 | 5/5 |
| 7×7 | 5,552 | 11,063 | 5/5 |
| 10×10 | 6,211 | 11,916 | 5/5 |

En las **quince comparaciones emparejadas por modelo y malla**, End muestra mayor redistribución de frecuencias respecto de Historical que Mid. Es una regularidad descriptiva para este punto offshore y el escenario RCP8.5, no una prueba de significancia ni una correspondencia de estados individuales entre mallas.

## Estructura temporal

La misma medida aplicada a cada mes del calendario, después de reunir los veinte años del escenario, alcanza su máximo medio de End en **agosto** en las tres mallas: 19,212 pp (5×5), 20,567 pp (7×7) y 23,010 pp (10×10). En 55, 58 y 59 de las 60 combinaciones modelo-mes, respectivamente, la redistribución mensual End supera a Mid. Esas magnitudes dependen de la resolución y del denominador mensual; no representan porcentajes de cambio de Hm0.

Para la variación anual se calculó, por cada año, la distancia de su distribución nodal a la distribución Historical de veinte años **del mismo modelo y malla**. El promedio anual de End supera al de Mid en los cinco modelos de cada malla. Estas distancias muestran variación apreciable entre años y no establecen por sí solas que una diferencia exceda la variabilidad interna; además, Historical participa en la construcción de su propia referencia.

La duración media **global** de los períodos, agregada sobre todos los nodos, cambia poco entre Historical y End: −0,184 h (5×5), −0,076 h (7×7) y −0,079 h (10×10) como promedio de diferencias por modelo. El número de modelos con aumento de duración es 0/5, 2/5 y 1/5, respectivamente. El cambio en número de períodos por año tampoco presenta acuerdo uniforme en las tres mallas (5/5, 3/5 y 4/5 aumentan). Este resumen depende de la resolución de la malla; no debe transformarse en la afirmación de que cada estado se acorta. Los nodos individuales, como se muestra en el código 44 para 10×10, pueden comportarse de otra manera.

## Validaciones y alcance

- El código 45 usa exclusivamente archivos existentes de los códigos 41 y 44. No recalcula PCA, no entrena SOM y no reasigna registros.
- Cada contraste por modelo y escenario suma cero entre nodos. La redistribución es la mitad de la suma absoluta para evitar contar dos veces aumentos y descensos.
- La figura `45_redistribucion_entre_mallas.png` muestra los cinco modelos y su media en cada malla.
- Los CSV de salida incluyen resultados por modelo, resúmenes por malla, distribución mensual, distancia anual y persistencia global. `45_trazabilidad.json` guarda las huellas SHA256 de las fuentes.
- No se afirma significancia estadística; ese paso requiere un diseño inferencial que trate dependencia temporal, modelos relacionados y selección de múltiples nodos/meses.
