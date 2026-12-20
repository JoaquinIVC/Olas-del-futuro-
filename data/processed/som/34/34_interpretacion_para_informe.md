# Interpretación física de los cambios de frecuencia del SOM

## Alcance y método

Se cruzan los prototipos físicos del código 30 con las frecuencias, cambios y acuerdo del código 33 mediante SOM_nodo. El SOM global 10×10 se mantiene fijo. No se recalculan PCA, BMU ni prototipos.

Historical: 1985–2004; Mid RCP8.5: 2026–2045; End RCP8.5: 2081–2100. Las frecuencias del ensamble son medias con igual peso para los cinco modelos. Los cambios se expresan en puntos porcentuales (pp).

Los valores físicos son prototipos reconstruidos del SOM común, no medias observadas de los registros de cada escenario ni umbrales de eventos extremos. Tz y Tm10, junto con las otras variables físicas, se conservan en las tablas CSV completas.

Se seleccionan cinco aumentos y cinco disminuciones principales por horizonte, más los tres cambios de mayor magnitud con acuerdo de tres modelos o menos. La unión se entrega en 34_nodos_seleccionados.csv; las tablas completas incluyen los 100 nodos. Esta selección es descriptiva y no constituye un criterio de significancia.

## Resultados calculados: principales cambios en End y su comparación con Mid

| Nodo | Historical (%) | Mid (%) | End (%) | Delta Mid (pp) | Acuerdo Mid | Delta End (pp) | Acuerdo End |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 71 | 1.699 | 1.970 | 2.207 | 0.271 | 4/5 | 0.508 | 4/5 |
| 61 | 1.760 | 1.972 | 2.185 | 0.212 | 4/5 | 0.425 | 4/5 |
| 5 | 1.433 | 1.788 | 1.854 | 0.356 | 5/5 | 0.422 | 5/5 |
| 4 | 0.820 | 0.973 | 1.219 | 0.153 | 4/5 | 0.398 | 5/5 |
| 3 | 0.722 | 0.804 | 1.118 | 0.082 | 4/5 | 0.395 | 5/5 |
| 100 | 1.434 | 1.082 | 0.575 | -0.351 | 5/5 | -0.859 | 5/5 |
| 80 | 1.360 | 1.174 | 0.650 | -0.186 | 5/5 | -0.710 | 5/5 |
| 99 | 1.300 | 0.959 | 0.636 | -0.341 | 5/5 | -0.664 | 5/5 |
| 70 | 1.425 | 1.310 | 0.785 | -0.115 | 5/5 | -0.641 | 5/5 |
| 98 | 1.419 | 1.098 | 0.894 | -0.321 | 5/5 | -0.525 | 5/5 |

## Prototipos físicos de esos mismos nodos

| Nodo | Hm0 [m] | Tpeak [s] | Tm01 [s] | PWD_grados | MWD_grados | windspeed | winddir_grados |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 71 | 3.194 | 13.508 | 7.590 | 218.935 | 216.169 | 11.253 | 185.062 |
| 61 | 3.111 | 13.800 | 7.783 | 221.675 | 217.819 | 10.722 | 186.246 |
| 5 | 3.384 | 15.570 | 9.673 | 222.741 | 222.691 | 9.519 | 189.506 |
| 4 | 2.954 | 16.482 | 9.276 | 228.902 | 226.010 | 9.275 | 193.149 |
| 3 | 2.531 | 17.314 | 8.953 | 236.916 | 228.799 | 8.568 | 198.073 |
| 100 | 3.553 | 12.546 | 7.494 | 258.116 | 274.736 | 12.446 | 345.232 |
| 80 | 3.085 | 13.608 | 8.794 | 241.082 | 255.044 | 8.245 | 325.517 |
| 99 | 3.027 | 12.471 | 7.273 | 249.833 | 269.225 | 11.265 | 342.245 |
| 70 | 2.726 | 13.620 | 9.442 | 236.277 | 246.691 | 5.613 | 306.482 |
| 98 | 2.257 | 12.201 | 7.063 | 238.431 | 256.825 | 9.215 | 324.691 |

Las direcciones se conservan en grados según los archivos originales; no se interpreta procedencia o destino. La unidad de windspeed no está confirmada en el proyecto y se conserva la escala original (nota explícita del código 10). No se promedian ángulos linealmente.

## Interpretación de los estados que ganan frecuencia

Los nodos 3, 4 y 5 aumentan en los cinco modelos en End. Sus prototipos tienen Hm0 de 2.53–3.38 m, Tpeak de 15.57–17.31 s y Tm01 de 8.95–9.67 s. Sus ángulos MWD se sitúan entre 222.7–228.8° y winddir entre 189.5–198.1°. El aumento del nodo 5 ya es unánime en Mid.

Los nodos 61 y 71 también ganan frecuencia media, pero representan otra combinación: Hm0 de 3.11–3.19 m, Tpeak de 13.51–13.80 s, Tm01 de 7.59–7.78 s y windspeed de 10.72–11.25 en la escala original. Tienen períodos más cortos y windspeed más alto que los nodos 3–5. Por tanto, los aumentos no se concentran en un único tipo de período.

El nodo 71 presenta el mayor aumento medio en End (+0.508 pp), con acuerdo 4/5. Su rango entre modelos es [-0.356, +1.464] pp. Detalle: Access1.0: +0.512 pp; CMCC-CM: +1.464 pp; EC-EARTH: +0.685 pp; MIROC5: -0.356 pp; MRI-CGCM3: +0.235 pp. MIROC5 también discrepa en el nodo 61; el promedio no representa una respuesta idéntica de todos los modelos.

## Interpretación de los estados que pierden frecuencia

Los nodos 100, 80, 99, 70 y 98 presentan las cinco mayores disminuciones medias en End, todas con acuerdo 5/5. Sus prototipos abarcan Hm0 de 2.26–3.55 m y Tm01 de 7.06–9.44 s. En este subconjunto, winddir se sitúa en 306.5–345.2° y MWD en 246.7–274.7°. Es una diferencia angular respecto de los principales aumentos, sin inferir procedencia ni una causa atmosférica.

El nodo 100 disminuye -0.859 pp en End y -0.351 pp en Mid. Su prototipo tiene Hm0=3.55 m y windspeed=12.45, el mayor valor de windspeed entre los 100 prototipos. Esto describe menor frecuencia de esa combinación multivariada; no demuestra una reducción de todos los episodios de viento intenso.

Los intervalos de Hm0 de los principales aumentos y disminuciones se solapan. La altura por sí sola no permite explicar la redistribución: también cambian las frecuencias de combinaciones de períodos, ángulos y viento.

## Comparación entre horizontes y discrepancias

De 100 nodos, 72 mantienen el signo del cambio medio entre Mid y End. De ellos, 60 muestran mayor magnitud absoluta en End. Los otros 28 cambian de signo. Son comparaciones entre ventanas, no una tendencia temporal continua demostrada; algunos cambios son próximos a cero.

La unanimidad pasa de 20 nodos en Mid a 36 en End; el acuerdo de al menos cuatro modelos pasa de 58 a 69. Este aumento agregado no implica que el acuerdo mejore en todos los nodos.

Como contraste, el nodo 1 en Mid tiene cambio medio +0.310 pp y acuerdo 3/5. Detalle: Access1.0: +0.342 pp; CMCC-CM: -0.015 pp; EC-EARTH: +0.414 pp; MIROC5: -0.110 pp; MRI-CGCM3: +0.919 pp. El nodo 50 en End cambia -0.226 pp con acuerdo 3/5. Ambos ilustran por qué debe acompañarse la media con los resultados por modelo.

## Texto breve para incorporar al informe

> La comparación de las frecuencias de los prototipos del SOM global muestra una redistribución de los estados meteo-oceanográficos proyectados bajo RCP8.5. Hacia finales de siglo, los nodos 3–5 aumentan su frecuencia en los cinco modelos, mientras que los nodos 61 y 71 aumentan en cuatro de ellos. Estos grupos representan combinaciones distintas de períodos y viento, por lo que no se identifica un único patrón de períodos asociado a todos los aumentos. Las mayores disminuciones corresponden a los nodos 100, 80, 99, 70 y 98, con coincidencia de signo en los cinco modelos. El solapamiento de las alturas de ola de los estados que ganan y pierden frecuencia indica que los resultados deben interpretarse en el espacio multivariado y no como un aumento o disminución uniforme del oleaje. La mayor concordancia agregada en End complementa la magnitud del cambio, aunque no constituye una prueba de significancia estadística.

## Alcances pendientes

El acuerdo de signo no supone independencia estadística de los modelos ni significancia; la dispersión entre modelos no es un intervalo de confianza. No se estimó incertidumbre por variabilidad interanual ni se atribuyó causalidad. No se asignan etiquetas de tormenta, swell o marejada. La persistencia y los extremos requieren análisis separados.

El siguiente paso es contrastar la persistencia por modelo y escenario usando los productos existentes del código 31, manteniendo los mismos nodos. Después corresponde estudiar variación anual/mensual y confirmar metadatos de unidades y direcciones.

![Cambios por modelo de nodos seleccionados](34_cambios_nodos_seleccionados.png)
