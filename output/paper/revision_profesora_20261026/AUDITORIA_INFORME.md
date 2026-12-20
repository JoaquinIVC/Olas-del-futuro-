# Auditoría de coherencia del informe — 26 de octubre de 2026

Se revisó el PDF de 61 páginas descargado del proyecto Overleaf compartido, su `main.tex` y las secciones principales frente a los productos calculados. Overleaf informó **0 errores** y **1 advertencia de `microtype`**. La sección nueva de incertidumbre temporal aparece en Resultados (sección 3.7, página PDF 30), antes de Discusión, Conclusiones y Referencias. El SOM global del Hito 1 se conserva en anexos con advertencia explícita de que sus nodos no son equivalentes a los del experimento Historical.

| Comprobación | Resultado |
|---|---|
| Base válida | 876.551 de 876.560 registros; 9 Hm0 faltantes excluidos sin interpolación. |
| PCA histórico del experimento principal | 8 componentes; 96,473647 % de varianza retenida (96,474 % en el informe). |
| Mapas del código 41 | 45 SOM independientes + 3 referencias multimodelo Historical = 48; todos los nodos ocupados. |
| Selección de malla en los 15 subconjuntos | 10×10 con menor QE en 15/15 y menor TE en 12/15 entre tres mallas. |
| Nodo 28, End–Historical, referencia común 10×10 | +0,695710 pp; aumento en 5/5 modelos. |
| Nodo 91, End–Historical, referencia común 10×10 | −1,255546 pp; descenso en 5/5 modelos. |
| Períodos 10×10, referencia común | 390.792: Historical 129.676; Mid 129.987; End 131.129. |
| Redistribución End mayor que Mid | 5/5 modelos en cada una de las tres mallas; diferencias medias 5,703, 5,511 y 5,706 pp en 5×5, 7×7 y 10×10. |
| Remuestreo del código 46, bloques de 2 años | Intervalos percentiles de la media de cinco modelos: [4,163; 6,463], [4,000; 6,177] y [4,159; 6,151] pp. |

Se verificaron **26 huellas SHA-256** correspondientes a los scripts 41–46, la base de entrada registrada por el código 41 y las entradas registradas por 45 y 46; todas coincidieron con los archivos actuales. El script 46 recompone el contraste observado del código 45 desde los conteos anuales del 44. Sus 45 intervalos individuales (cinco modelos × tres mallas × tres tamaños de bloque) y los nueve intervalos de la media de modelos tienen límite inferior positivo. Las afirmaciones de resultados del cuerpo del informe coinciden con estas tablas a la precisión mostrada.

Se corrigió una frase ambigua al final del anexo del SOM global: ahora precisa que la ausencia de una evaluación de incertidumbre se refiere **a ese análisis exploratorio**, mientras que el remuestreo del código 46 corresponde a otra referencia entrenada solo con Historical. Las fuentes finales descargadas de Overleaf coinciden byte a byte con `main.tex`, `avances_20260926.tex` y `seccion_incertidumbre_temporal.tex` de la copia local. En la carpeta web `codigos figuras ingles` quedó una copia rotulada `respaldo_anexo_20261026_no_usar.tex`; no aparece en ningún `\input` del informe ni afecta la compilación.

**Interpretación que debe conservarse:** el resultado más sólido es una mayor redistribución de frecuencias de estados en End que en Mid dentro de cada malla y modelo. No se deben interpretar las diferencias de magnitud entre mallas como una señal física adicional. La persistencia global es menos uniforme. El remuestreo condiciona los intervalos a los cinco modelos y SOM fijos; no demuestra significancia climática general, causalidad ni cambios significativos por nodo.

**Pendiente externo:** obtener del proveedor la unidad de `windspeed` y la convención angular de PWD, MWD y `winddir`. Sin esa ficha, el informe conserva los valores en su escala original y limita la interpretación física. El análisis de extremos/regímenes requiere criterios físicos externos si la profesora pide incorporarlo al alcance final.
