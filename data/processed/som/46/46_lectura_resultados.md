# Incertidumbre temporal de la redistribución entre Mid y End

## Pregunta

¿Se mantiene la mayor redistribución de End respecto de Mid al cambiar los años de cada ventana de veinte años, sin reentrenar los SOM?

## Datos y método

El código 46 utilizó únicamente los conteos anuales del código 44 para la referencia multimodelo Historical fija de cada malla (5×5, 7×7 y 10×10). Reprodujo exactamente el contraste del código 45:

`D = R(End, Historical) − R(Mid, Historical)`, donde `R = 0,5 × suma de |diferencias de frecuencia por nodo|`, en puntos porcentuales.

Se remuestrearon, con reposición, 5.000 veces los veinte años completos de cada combinación de modelo y escenario. El método principal usa bloques móviles no circulares de dos años; se repitió con bloques de uno y tres años. En cada réplica, los conteos de nodos se suman y se vuelven a normalizar por el número real de registros. Los mismos años remuestreados se emplean en las tres mallas. Los cinco modelos permanecen fijos y reciben igual peso. Los límites son percentiles 2,5 y 97,5 de las réplicas.

## Resultado principal

| Malla | D observado, media de 5 modelos (pp) | Intervalo percentil 95 % con bloques de 2 años (pp) | Modelos con D > 0 |
|---|---:|---:|---:|
| 5×5 | 5,703 | 4,163 a 6,463 | 5/5 |
| 7×7 | 5,511 | 4,000 a 6,177 | 5/5 |
| 10×10 | 5,706 | 4,159 a 6,151 | 5/5 |

Todos los quince intervalos individuales por modelo y malla con bloques de dos años tienen límite inferior positivo. Los tres intervalos de la media multimodelo también mantienen límite inferior positivo con bloques de uno y tres años. Al dejar fuera cualquiera de los cinco modelos, la media de D permanece positiva en las tres mallas. Las magnitudes de D se leen dentro de cada malla; no se equiparan nodos entre mallas ni se interpreta la diferencia de magnitudes entre resoluciones como cambio físico.

## Alcance de la incertidumbre

Estos intervalos cuantifican la sensibilidad al muestreo de años de las veinte anualidades disponibles **condicional a las cinco simulaciones, al PCA/SOM Historical entrenado y a sus asignaciones**. No remuestrean modelos, condiciones iniciales alternativas, parametrizaciones, sesgos de los datos ni incertidumbre del entrenamiento SOM. El remuestreo de bloques presupone que los años dentro de cada ventana son suficientemente comparables y no representa tendencias internas no estacionarias. El uso de la misma referencia Historical en los dos términos de D preserva su dependencia estadística, pero no incorpora la incertidumbre de ajustar esa referencia con otra simulación Historical.

Por tanto, se puede escribir: **«En las cinco simulaciones y las tres referencias Historical evaluadas, End presenta una redistribución de ocupación mayor que Mid; el signo es estable al remuestrear años completos».** No se recomienda escribir «cambio climáticamente significativo», «atribución antropogénica demostrada» ni «los cien nodos cambian significativamente». Para afirmar significancia respecto de toda la incertidumbre climática se necesitarían realizaciones de condiciones iniciales adicionales y una evaluación de incertidumbre estructural, entre otras fuentes.

## Archivos

- `46_contraste_observado_modelo.csv`: quince contrastes observados.
- `46_intervalos_modelo.csv`: intervalos por modelo, malla y tamaño de bloque.
- `46_intervalos_media_modelos.csv`: intervalos de la media de los cinco modelos y prueba de exclusión de un modelo.
- `46_trazabilidad.json`: entradas, huellas, semilla y supuestos.

Referencias metodológicas de contexto: [IPCC AR6, capítulo 10](https://www.ipcc.ch/report/ar6/wg1/chapter/chapter-10/) sobre la separación incompleta de variabilidad interna e incertidumbre entre modelos en archivos multimodelo, y [documentación de SciPy sobre intervalos bootstrap percentiles](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html). El algoritmo de este proyecto remuestrea años/bloques con NumPy, no llama a `scipy.stats.bootstrap`.
