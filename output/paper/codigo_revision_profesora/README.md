# Código seleccionado para revisión del artículo

Este paquete reúne **14 scripts**, no uno por cada figura. Los códigos 01–24 son exploraciones anteriores y no son necesarios para revisar el flujo metodológico final. Los gráficos del informe en inglés se regeneran con el código **38**; los mapas por malla y la variación temporal se generan con **37** y **39**. Los productos validados originales no se incluyen aquí porque varios archivos de datos son grandes.

## Orden de lectura

| Etapa | Código | Función en el proyecto |
|---|---|---|
| Diagnóstico | 25 | Correlación entre variables escalares |
| PCA final | 27 | Preprocesamiento circular, ponderación y PCA |
| SOM/PCA intermedio | 28 | Parámetros que reutilizan los códigos 29 y 30 |
| Validación | 29 | Entrenamiento ya realizado de las mallas 5×5, 7×7 y 10×10; pesos y QE/TE |
| Resultado seleccionado | 30 | BMU y prototipos de la malla 10×10 |
| Temporalidad | 31 | Reconstrucción temporal, frecuencia anual y persistencia |
| Figuras iniciales | 32 | U-Matrix y mapa de Hm0 |
| Comparación climática | 33 | Frecuencias, cambios y acuerdo en 10×10 |
| Interpretación | 34 | Cruce con características físicas de prototipos |
| Persistencia | 35 | Comparación de duración y número de períodos |
| Ciclos temporales | 36 | Variación anual y mensual |
| Tres mallas | 37 | BMU y comparación climática en 5×5, 7×7 y 10×10, con 99 mapas en inglés |
| Figuras del informe | 38 | Versiones en inglés de las figuras cuantitativas de Overleaf |
| Temporalidad en tres mallas | 39 | Períodos continuos, persistencia y variación anual/mensual en 5×5, 7×7 y 10×10 |

## Reproducibilidad y límites

- Entradas principales: `data/processed/database oleaje viento valparaiso.csv`, productos de PCA y parámetros en `data/processed/som/28/`, pesos entrenados en `data/processed/som/29/` y demás productos 30–36 indicados en los scripts.
- El código 37 **no reentrena** las mallas: reutiliza los pesos del código 29 y verifica la ocupación en las tres; en 10×10 también verifica las frecuencias, diferencias y acuerdos contra el código 33.
- El código 39 reutiliza las asignaciones del 37. En 10×10 reconstruye exactamente los 392.497 períodos del código 31 y verifica sus agregados contra los códigos 31, 35 y 36.
- No se deben ejecutar ciegamente los códigos 25–36 sobre el proyecto actual: algunos son generadores originales y podrían volver a producir archivos ya validados. Para revisión metodológica basta leerlos. Los códigos 37 y 39 protegen sus salidas existentes; el 38 produce figuras en una carpeta nueva.
- Las comparaciones de nodos solo son válidas **dentro** de una malla. Los números de nodo no identifican el mismo prototipo entre 5×5, 7×7 y 10×10.
- El acuerdo entre modelos es un conteo descriptivo de signos, no una prueba de significancia estadística.

Consultar también `FIGURAS_OVERLEAF_BILINGUES.md` para los pies de figura en español e inglés, `RESULTADOS_TRES_MALLAS_BILINGUE.md` para la interpretación y los archivos `37_traceability.json` y `39_traceability.json` para huellas de entradas.
