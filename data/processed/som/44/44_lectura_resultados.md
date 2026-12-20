# Código 44 — persistencia y variación temporal sobre referencias Historical

Fecha: 26 de octubre de 2026.

## Qué se calculó

Se reutilizaron las asignaciones del código 41 para cada malla 5×5, 7×7 y 10×10. En cada malla se analizaron dos tipos de referencia: el SOM Historical propio de cada modelo, que permite comparar escenarios dentro del modelo, y el SOM Historical común, que permite comparar el mismo nodo entre los cinco modelos. No se ajustó PCA ni se entrenó un SOM nuevo. Los números de nodo de las referencias propias **no se promedian entre modelos**.

Un período es una secuencia de asignaciones al mismo nodo, separadas exactamente por tres horas, dentro de un modelo y escenario. Un salto temporal inicia otro período. La duración representada es `3 × número de registros` horas. `periodos_anio` es el número de períodos en la ventana dividido por 20; un período que cruza de año no se parte artificialmente.

Las frecuencias anuales usan como denominador todos los registros válidos del modelo, escenario y año. Las mensuales agrupan, para cada mes del calendario, los 20 años del escenario y usan sus registros válidos como denominador. Las diferencias son futuro menos Historical, en puntos porcentuales. Las desviaciones entre años y modelos son descriptivas, no intervalos de confianza.

## Hallazgos seleccionados de la referencia Historical común 10×10

En End frente a Historical, el nodo 28 aumenta **0,696 pp** en frecuencia media, **6,90 períodos/año** y **0,393 h** de duración media por período; los cinco modelos coinciden en el signo de las tres métricas. El nodo 71 disminuye **0,919 pp**, **8,02 períodos/año** y **0,802 h**; el signo de las tres métricas también coincide en los cinco modelos. El nodo 91 disminuye **1,256 pp** y **5,58 períodos/año** en los cinco modelos; su duración media cae **2,968 h** en promedio, pero solo cuatro modelos coinciden en esa disminución.

En Mid, el nodo 91 ya disminuye **0,581 pp** y el 71 **0,281 pp**, ambos con acuerdo de cinco modelos. El nodo 28 aumenta **0,119 pp** con acuerdo de cuatro. Son promedios de diferencias calculadas por modelo, no cambios de una serie artificial formada al concatenar modelos.

La caída del nodo 91 en End tiene estructura estacional: **junio −3,592 pp, julio −3,279 pp y agosto −2,903 pp**, con disminución en los cinco modelos en cada mes. El nodo 28 aumenta en mayo **0,940 pp**, junio **0,454 pp** y julio **0,677 pp**, también con cinco modelos en esos meses. Las curvas anuales muestran variación entre años y entre modelos; no se infiere significancia estadística.

## Validaciones y límites

- Cada uno de los seis análisis cubre 876.551 asignaciones válidas y reproduce los conteos de frecuencia del código 41.
- En cada modelo/escenario/nodo se verifica `frecuencia (%) = 100 × número de períodos × duración media / horas válidas`.
- Las frecuencias suman 100 % por modelo y escenario en cada año y en cada mes observado. Los cambios mensuales suman cero sobre los nodos.
- En la referencia Historical común 10×10 se reconstruyeron 390.792 períodos; en la referencia propia por modelo 10×10, 384.815. Esta diferencia refleja distintas asignaciones, no distinto número de observaciones.
- Los nodos con el mismo número en 5×5, 7×7 y 10×10 tampoco son equivalentes físicos. La robustez entre mallas se discute como patrón general, no mediante igualdad de IDs.
- La unidad de `windspeed` y la convención de las direcciones siguen sin ficha técnica. No se afirma significancia ni tendencia secular dentro de cada ventana de 20 años.

Archivos completos: `data/processed/som/44/{malla}/{por_modelo|multimodelo}/`. Las seis figuras seleccionadas corresponden exclusivamente a las referencias multimodelo; la trazabilidad está en `44_trazabilidad.json`.
