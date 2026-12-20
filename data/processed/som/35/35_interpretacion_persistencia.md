# Frecuencia, número de períodos y persistencia del SOM

## Definiciones y alcance

Se reutilizan los 392.497 períodos continuos y las 1.500 combinaciones modelo/escenario/nodo del código 31. No se reconstruyen las secuencias ni se recalculan PCA, SOM o BMU. Se comparan los 100 nodos; las figuras destacan los 18 seleccionados previamente en el código 34.

La duración es horas_representadas = N_registros × 3 h, tal como en el código 31. Un registro representa 3 h, aunque fin−inicio sea 0 h. La persistencia media y mediana se calculan sobre períodos, no ponderando cada período por su duración.

Períodos/año = N_periodos / 20: promedio sobre cada ventana completa (Historical 1985–2004, Mid 2026–2045, End 2081–2100). No es todavía un análisis de variabilidad anual ni una tasa de eventos extremos. Los períodos que cruzan un año no se dividen; se cuentan una vez dentro de la ventana.

Las medias del ensamble dan igual peso a los cinco modelos. La media de las cinco medianas se identifica como tal: no es la mediana de todos los períodos combinados y puede no ser múltiplo de 3 h. Los cambios se calculan por modelo frente a su Historical. La tabla de acuerdo distingue aumento, disminución y cambio nulo con tolerancia numérica 1e-10 en cada unidad; no es un umbral físico.

Se comprobó por modelo y escenario la identidad: frecuencia (%) = 100 × N_periodos × duración_media / horas_válidas_de_la_ventana. No debe sustituirse cada factor por su media multimodelo y esperar la misma identidad. Las diferencias de calendario y los nueve registros faltantes se conservan en los denominadores de frecuencia; los períodos/año usan los 20 años calendario.

## Resultados para los nodos seleccionados

### Mid RCP8.5 − Historical

| Nodo | Delta Frecuencia (pp) | Acuerdo Frecuencia (pp) | Delta Períodos/año | Acuerdo Períodos/año | Delta Duración media (h) | Acuerdo Duración media (h) |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 0.310 | 3/5 | 1.180 | 3/5 | 0.447 | 3/5 |
| 3 | 0.082 | 4/5 | 1.480 | 4/5 | -0.161 | 4/5 |
| 4 | 0.153 | 4/5 | 2.550 | 5/5 | -0.255 | 3/5 |
| 5 | 0.356 | 5/5 | 3.110 | 5/5 | 0.357 | 4/5 |
| 6 | 0.259 | 5/5 | 1.560 | 5/5 | 0.769 | 4/5 |
| 10 | 0.190 | 3/5 | 0.600 | 2/5 | 0.660 | 3/5 |
| 50 | -0.018 | 2/5 | -0.880 | 3/5 | 0.388 | 4/5 |
| 59 | -0.028 | 2/5 | -1.010 | 2/5 | 0.167 | 5/5 |
| 61 | 0.212 | 4/5 | 2.590 | 5/5 | -0.107 | 3/5 |
| 70 | -0.115 | 5/5 | -1.350 | 5/5 | -0.005 | 3/5 |
| 71 | 0.271 | 4/5 | 1.730 | 4/5 | 0.349 | 3/5 |
| 80 | -0.186 | 5/5 | -1.670 | 5/5 | -0.135 | 3/5 |
| 86 | -0.126 | 3/5 | -1.150 | 3/5 | -0.279 | 3/5 |
| 91 | -0.110 | 4/5 | -0.910 | 3/5 | -0.062 | 3/5 |
| 94 | -0.210 | 5/5 | -1.830 | 5/5 | -0.359 | 3/5 |
| 98 | -0.321 | 5/5 | -2.560 | 5/5 | -0.498 | 3/5 |
| 99 | -0.341 | 5/5 | -2.300 | 5/5 | -1.209 | 5/5 |
| 100 | -0.351 | 5/5 | -1.440 | 5/5 | -1.119 | 3/5 |

### End RCP8.5 − Historical

| Nodo | Delta Frecuencia (pp) | Acuerdo Frecuencia (pp) | Delta Períodos/año | Acuerdo Períodos/año | Delta Duración media (h) | Acuerdo Duración media (h) |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 0.359 | 4/5 | 1.160 | 4/5 | 0.916 | 5/5 |
| 3 | 0.395 | 5/5 | 4.970 | 5/5 | 0.171 | 3/5 |
| 4 | 0.398 | 5/5 | 4.410 | 5/5 | 0.388 | 4/5 |
| 5 | 0.422 | 5/5 | 3.930 | 5/5 | 0.242 | 4/5 |
| 6 | 0.100 | 2/5 | 0.130 | 2/5 | 0.447 | 4/5 |
| 10 | -0.014 | 4/5 | -0.250 | 4/5 | 0.165 | 3/5 |
| 50 | -0.226 | 3/5 | -3.470 | 5/5 | 0.248 | 3/5 |
| 59 | -0.150 | 3/5 | -2.980 | 4/5 | 0.260 | 5/5 |
| 61 | 0.425 | 4/5 | 3.930 | 4/5 | 0.220 | 4/5 |
| 70 | -0.641 | 5/5 | -7.160 | 5/5 | -0.506 | 5/5 |
| 71 | 0.508 | 4/5 | 2.920 | 4/5 | 0.525 | 4/5 |
| 80 | -0.710 | 5/5 | -7.130 | 5/5 | -0.415 | 3/5 |
| 86 | -0.091 | 4/5 | -0.870 | 4/5 | -0.135 | 3/5 |
| 91 | -0.135 | 3/5 | -1.080 | 2/5 | -0.575 | 4/5 |
| 94 | -0.202 | 5/5 | -2.340 | 5/5 | 0.131 | 3/5 |
| 98 | -0.525 | 5/5 | -4.880 | 5/5 | -0.119 | 3/5 |
| 99 | -0.664 | 5/5 | -5.310 | 5/5 | -1.416 | 5/5 |
| 100 | -0.859 | 5/5 | -3.780 | 5/5 | -3.871 | 5/5 |

## Ejemplos interpretados

**Nodo 71, End frente a Historical.** La frecuencia cambia +0.508 pp. El promedio de períodos/año pasa de 15.13 a 18.05 (cambio +2.92; 4 modelos aumentan y 1 disminuyen). La duración media pasa de 9.77 a 10.29 h (cambio +0.52 h; 4 aumentan y 1 disminuyen). En la mediana, 2 modelos aumentan, 0 disminuyen y 3 mantienen su valor.

**Nodo 100, End frente a Historical.** La frecuencia cambia -0.859 pp. El promedio de períodos/año pasa de 7.11 a 3.33 (cambio -3.78; 0 modelos aumentan y 5 disminuyen). La duración media pasa de 18.38 a 14.51 h (cambio -3.87 h; 0 aumentan y 5 disminuyen). En la mediana, 0 modelos aumentan, 2 disminuyen y 3 mantienen su valor.

**Nodo 5, End frente a Historical.** La frecuencia cambia +0.422 pp. El promedio de períodos/año pasa de 15.59 a 19.52 (cambio +3.93; 5 modelos aumentan y 0 disminuyen). La duración media pasa de 7.96 a 8.21 h (cambio +0.24 h; 4 aumentan y 1 disminuyen). En la mediana, 0 modelos aumentan, 0 disminuyen y 5 mantienen su valor.

**Nodo 61, End frente a Historical.** La frecuencia cambia +0.425 pp. El promedio de períodos/año pasa de 19.83 a 23.76 (cambio +3.93; 4 modelos aumentan y 1 disminuyen). La duración media pasa de 7.76 a 7.98 h (cambio +0.22 h; 4 aumentan y 1 disminuyen). En la mediana, 0 modelos aumentan, 0 disminuyen y 5 mantienen su valor.

El nodo 100 presenta menos períodos por año y menor duración media en los cinco modelos en End. Ambos cambios acompañan su pérdida de frecuencia. En Mid ya disminuye el número de períodos en los cinco modelos, pero el cambio de duración media no es unánime.

En el nodo 71, el aumento del ensamble combina más períodos/año y mayor duración media, pero las discrepancias son diferentes: MIROC5 tiene menos períodos/año pese a una duración media mayor; Access1.0 tiene más períodos/año pese a una duración media menor. Por tanto, no debe atribuirse el resultado promedio a una respuesta temporal idéntica de los cinco modelos.

En el nodo 5 aumentan los períodos/año en los cinco modelos, mientras que la duración media aumenta en cuatro y disminuye en uno. Las medianas no cambian en ninguno de los cinco. Una mediana constante no implica que toda la distribución de duraciones permanezca igual.

## Texto para el informe

> El análisis de los períodos continuos complementa los cambios de frecuencia del SOM global al distinguir entre número de períodos y duración. En End RCP8.5, el nodo 100 presenta una disminución de ambas medidas en los cinco modelos, mientras que en el nodo 71 ambas aumentan en promedio, con diferencias en la respuesta individual de los modelos. El nodo 5 muestra un aumento unánime del número de períodos por año y un cambio menos concordante de la duración media, con medianas invariantes. Estos resultados muestran que la redistribución de frecuencias incluye cambios en la estructura temporal de los estados, sin implicar por sí misma cambios en la intensidad del oleaje o del viento.

## Verificación y límites

Los conteos y las duraciones coinciden con los productos 31, y las frecuencias con el código 33. La cobertura contiene 9 registros faltantes; no se interpolan. El menor número de períodos en una combinación modelo/escenario/nodo es 14; los tamaños de muestra se entregan para su revisión.

Se conservan los segmentos observados por el código 31: los límites de las ventanas y los huecos pueden truncar períodos. No se aplica corrección por censura ni se unen segmentos a través de faltantes. Los conteos describen períodos observados, no necesariamente inicios físicos completos.

Las barras mínimo–máximo y la desviación estándar representan dispersión entre modelos, no intervalos de confianza. La concordancia no equivale a significancia estadística ni presupone independencia de modelos. No se estimó incertidumbre interanual; no se asignan etiquetas de tormenta, marejada o swell. Persistencia no equivale a intensidad.

El siguiente paso es estudiar la variación anual y mensual de estos mismos estados, distinguiendo cambios entre ventanas de su variabilidad temporal.
