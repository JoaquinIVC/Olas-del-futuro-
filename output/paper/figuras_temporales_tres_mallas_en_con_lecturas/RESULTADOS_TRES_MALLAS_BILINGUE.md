# Comparación temporal de las tres mallas / Three-grid temporal comparison

Los códigos 37 y 39 repiten la asignación, frecuencia, cambio climático, acuerdo de signo, persistencia y variación anual/mensual para las mallas SOM globales **5×5, 7×7 y 10×10** ya entrenadas. Cada comparación Historical–Mid–End usa los mismos prototipos **dentro de su malla**. No se recalculó PCA ni se entrenaron nuevos SOM. Las 876.551 observaciones válidas representan instantes separados por 3 horas; los nueve registros con Hm0 faltante siguen excluidos.

Codes 37 and 39 repeat BMU assignment, node frequency, climate change, sign agreement, persistence, and annual/monthly variation for the previously trained **5×5, 7×7, and 10×10** global SOM grids. Historical–Mid–End comparisons use fixed prototypes **within each grid**. PCA and SOM were not fitted again. The 876,551 valid records have 3-hour resolution; the nine records with missing Hm0 remain excluded.

## Resumen numérico / Numerical overview

La duración siguiente es `3 × número de registros válidos / número de períodos continuos` para cada escenario; no es la media simple de las medias por nodo.

The duration below is `3 × valid record count / number of continuous periods` per scenario; it is not the unweighted mean of node-level means.

| Grid | Historical periods | Mid periods | End periods | Historical mean duration (h) | Mid (h) | End (h) |
|---|---:|---:|---:|---:|---:|---:|
| 5×5 | 80,229 | 80,092 | 80,815 | 10.926 | 10.945 | 10.846 |
| 7×7 | 102,779 | 103,020 | 103,939 | 8.529 | 8.509 | 8.433 |
| 10×10 | 130,440 | 130,643 | 131,414 | 6.720 | 6.710 | 6.670 |

**ES.** En las tres mallas, la duración global descriptiva es ligeramente menor en End que en Historical. La respuesta de Mid es pequeña y no tiene el mismo signo en las tres. Una malla con más nodos divide la serie en más estados y, por construcción, suele generar más cambios de nodo y períodos más cortos. Por ello, no se interpreta la diferencia de 10,926 h frente a 6,720 h como un efecto climático. El efecto climático se examina **dentro** de cada fila/malla. No se ha probado significancia estadística.

**EN.** In all three grids, the descriptive overall duration is slightly shorter in End than in Historical. The Mid response is small and does not have the same sign across all three. A grid with more nodes divides the series into more states and will typically produce more node transitions and shorter runs. Therefore, the difference between 10.926 h and 6.720 h is **not** interpreted as a climate effect. Climate changes are assessed **within** each grid. Statistical significance has not been tested.

## Figuras y selección / Figures and selection

El código 39 genera para cada malla una figura anual y una mensual en inglés. En cada una se muestran tres nodos de esa malla: el mayor aumento medio End−Historical, la mayor disminución media y el siguiente cambio absoluto más grande (sin repetir nodo). Esto produce las selecciones 5×5: **8, 20, 19**; 7×7: **19, 49, 47**; 10×10: **71, 100, 80**. Los números no identifican prototipos equivalentes entre mallas distintas.

Code 39 generates one annual and one monthly English figure per grid. Each shows three nodes from that grid: the largest five-model mean increase, the largest decrease, and the next-largest absolute End-minus-Historical change (without duplicate nodes). Selected nodes are 5×5: **8, 20, 19**; 7×7: **19, 49, 47**; 10×10: **71, 100, 80**. Equal node IDs do not identify equivalent prototypes across grids.

## Verificación / Validation

- Todos los 25, 49 y 100 nodos están ocupados en sus respectivas mallas; los conteos de BMU reproducen el código 29.
- Las frecuencias y cambios 10×10 reproducen el código 33.
- Los **392.497 períodos 10×10 coinciden período por período** (modelo, escenario, ID, nodo, inicio, fin y número de registros) con el código 31.
- Los resúmenes de persistencia 10×10 reproducen el código 35 y las frecuencias anuales/mensuales reproducen los códigos 31 y 36.
- En las tres mallas, frecuencias anuales y mensuales suman 100 % por denominador correspondiente y sus conteos reconstruyen las frecuencias del código 37.

The same checks apply in English: BMU occupancy matches code 29; 10×10 climate frequencies and changes match code 33; all 392,497 10×10 periods match code 31 record-by-record at the period level; persistence and annual/monthly summaries match codes 35/36; annual and monthly denominators and node counts reconcile with code 37.

## Límite de interpretación / Interpretation limit

No se pueden comparar directamente «nodo 19» de 5×5 con «nodo 19» de 7×7: tienen prototipos distintos. Para afirmar robustez de un **estado físico específico** entre mallas haría falta un emparejamiento explícito de prototipos o una comparación en términos de propiedades físicas, aún no realizada. El acuerdo 5/5 entre modelos es descriptivo, no una prueba de significancia, y los modelos no se consideran réplicas independientes.

Node 19 in a 5×5 grid cannot be directly compared with node 19 in a 7×7 grid: their prototypes differ. Claims about robustness of a **specific physical state** across grids would require explicit prototype matching or comparison by physical properties, which has not yet been done. Five-of-five model agreement is descriptive, not a significance test, and models are not treated as independent replicates.
