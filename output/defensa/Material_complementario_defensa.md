# Material complementario para la defensa de título

**Clasificación SOM y cambios proyectados del clima de oleaje y viento**  
Clasificación multivariada del clima de oleaje y viento en Valparaíso

La matriz y las respuestas siguen la revisión del informe del 21 de noviembre de 2026. El alcance es un punto offshore frente a Valparaíso (33° S, 73° O), cinco modelos y dos ventanas de RCP8.5 comparadas con Historical. El SOM global del Hito 1 corresponde a la etapa exploratoria. Para el análisis climático revisado, el escalado, el PCA y las referencias fijas se ajustaron con Historical. [Informe revisado, pp. PDF 8 y 14–16](../overleaf/Revision_profesora_20261120/Tesis_Joaquin_oleaje_auditoria_referencias_20261121.pdf#page=8)

## A. Matriz de cumplimiento de objetivos

El objetivo general sigue la formulación del informe. Los cinco objetivos específicos desagregan las actividades y resultados documentados para mostrar qué evidencia respalda cada uno. [Pregunta, objetivos e hipótesis del informe, p. PDF 8](../overleaf/Revision_profesora_20261120/Tesis_Joaquin_oleaje_auditoria_referencias_20261121.pdf#page=8)

| Objetivo | Actividad realizada | Resultado | Evidencia | Estado |
| --- | --- | --- | --- | --- |
| **General.** Caracterizar los estados conjuntos de oleaje y viento frente a Valparaíso y comparar su frecuencia entre períodos. | Se implementó una cadena reproducible desde los registros de tres horas hasta la comparación de frecuencias y el análisis temporal. | Se caracterizaron estados multivariados y se encontró mayor redistribución de frecuencias en End que en Mid, respecto de Historical, en las 15 combinaciones modelo–malla. | [Resumen, resultados y conclusiones del informe](../overleaf/Revision_profesora_20261120/Tesis_Joaquin_oleaje_auditoria_referencias_20261121.pdf#page=5) | Cumplido para el punto y las simulaciones estudiados. |
| **1.** Preparar una representación multivariada comparable entre Historical, Mid y End. | Se controlaron faltantes, se representaron las direcciones mediante seno y coseno, se estandarizaron las dimensiones y se ponderaron las componentes direccionales. Se ajustó el PCA con Historical. | Se obtuvieron 876.551 registros válidos. Ocho componentes conservaron el 96,474 % de la varianza del espacio histórico preprocesado. | [Varianza del PCA histórico](../../data/processed/som/41/41_varianza_pca_historico.csv) · [Tamaños de subconjuntos](../../data/processed/som/41/41_tamanos_subconjuntos.csv) | Cumplido. |
| **2.** Caracterizar la estructura de los estados SOM y evaluar las resoluciones ensayadas. | Se entrenaron 45 mapas independientes por modelo, ventana y malla, además de tres referencias Historical comunes. Se evaluaron QE, TE y ocupación. | Todos los nodos quedaron ocupados. La malla 10×10 obtuvo el menor QE en las 15 combinaciones modelo–ventana y el menor TE en 12. | [Diseño y trazabilidad del código 41](../../data/processed/som/41/41_manifest.json) · [Resultados del informe, p. PDF 17 en adelante](../overleaf/Revision_profesora_20261120/Tesis_Joaquin_oleaje_auditoria_referencias_20261121.pdf#page=17) | Cumplido para las tres mallas ensayadas. |
| **3.** Cuantificar los cambios de frecuencia y el acuerdo multimodelo sobre estados comparables. | Se asignaron los tres períodos a referencias Historical fijas. Se calculó la diferencia futuro menos Historical por modelo y el acuerdo de signo sobre la referencia común. Se examinaron los prototipos en variables físicas. | En End y bajo la referencia común 10×10, el nodo 28 ganó 0,696 pp y el 91 perdió 1,256 pp. Los cinco modelos coincidieron en el signo de cada cambio. Ambos prototipos tienen Hm0 cercana a 2,90 m. | [Acuerdo multimodelo 10×10](../../data/processed/som/41/10x10/comparaciones/41_acuerdo_referencia_multimodelo.csv) · [Componentes físicos y cambio](../../data/processed/som/50/50_componentes_y_cambio_End.csv) | Cumplido como comparación descriptiva. |
| **4.** Examinar cómo se manifiestan los cambios en persistencia y estacionalidad. | Se reconstruyeron períodos continuos de un mismo nodo y se calcularon las frecuencias anuales y mensuales usando las asignaciones a referencias fijas. | En End, el nodo 28 aumentó en 6,90 períodos/año y 0,393 h de duración media, con acuerdo 5/5 en ambas medidas. El nodo 91 perdió frecuencia especialmente en junio, julio y agosto. | [Análisis temporal del código 44](../../data/processed/som/44/44_lectura_resultados.md) | Cumplido para las simulaciones y ventanas analizadas. |
| **5.** Comprobar la sensibilidad de la señal de redistribución a la resolución, al muestreo de años y a la inicialización ensayada. | Se comparó el orden Mid–End en tres mallas, se remuestrearon años completos y se ejecutaron tres arranques alternativos por malla. | El orden End > Mid se observó en los cinco modelos de cada malla, se mantuvo al remuestrear años y se reprodujo con los nueve arranques probados. | [Síntesis de mallas](../../data/processed/som/45/45_lectura_resultados.md) · [Remuestreo](../../data/processed/som/46/46_lectura_resultados.md) · [Sensibilidad a la inicialización](../../data/processed/som/51_sensibilidad_inicializacion/51_resumen_sensibilidad.csv) | Cumplido dentro del protocolo ensayado. |

## B. Preguntas probables de la comisión

### 1. ¿Qué aporta el SOM si ya puedo comparar la altura significativa del oleaje?

La altura significativa es una parte del estado de mar. El SOM me permitió comparar combinaciones de altura, períodos, direcciones y viento. Por ejemplo, los nodos históricos 28 y 91 tienen Hm0 prototipales cercanas a 2,90 m, pero el 28 tiene un período de pico de 13,63 s y el 91 de 12,36 s, además de ángulos distintos. En End aumenta la frecuencia de uno y disminuye la del otro. Ese contraste se pierde si describo ambos estados solo por la altura de ola. [Prototipos físicos y frecuencias](../../data/processed/som/50/50_componentes_y_cambio_End.csv)

### 2. ¿Cómo puede haber 100 nodos si el estudio utiliza un solo punto geográfico?

El punto geográfico es el lugar de análisis. Allí, cada tres horas tengo una combinación de oleaje y viento. Los nodos de la malla guardan combinaciones características aprendidas de esos registros. La BMU, o unidad mejor coincidente, es el prototipo más cercano a un registro en el espacio de ocho componentes. Así, el nodo resume un tipo de condición que puede repetirse muchas veces en el mismo lugar. [Datos y metodología SOM, pp. PDF 8–16](../overleaf/Revision_profesora_20261120/Tesis_Joaquin_oleaje_auditoria_referencias_20261121.pdf#page=8)

### 3. ¿Cómo se entrena el SOM y qué información entrega la U-Matrix?

Durante el entrenamiento busco el prototipo más cercano a cada registro y actualizo sus pesos y los de sus vecinos. Eso tiende a ordenar en posiciones próximas las combinaciones similares. La U-Matrix muestra la distancia media de cada prototipo a sus vecinos en ese espacio. Para saber si una zona tiene valores altos de Hm0 o de período, la leo junto con los mapas físicos de esos componentes. [Diseño y figuras del SOM, pp. PDF 14–17](../overleaf/Revision_profesora_20261120/Tesis_Joaquin_oleaje_auditoria_referencias_20261121.pdf#page=14)

### 4. ¿Por qué usar seno y coseno y por qué ponderar por 1/√2?

En grados, 359° y 1° quedan en extremos numéricos, aunque las direcciones son cercanas. Al pasarlas a seno y coseno conservo esa continuidad. Como cada dirección queda representada por dos coordenadas estandarizadas, les apliqué 1/√2, que reduce a la mitad el aporte cuadrático de cada componente en el espacio previo al PCA. Esto compensa el peso nominal de la doble representación. La importancia física de una variable requiere criterios propios de la aplicación. [Preprocesamiento y ponderación, pp. PDF 9–10](../overleaf/Revision_profesora_20261120/Tesis_Joaquin_oleaje_auditoria_referencias_20261121.pdf#page=9)

### 5. ¿Por qué conservar ocho componentes y ajustar todo con Historical?

Había redundancia entre variables de período. El PCA resume la variación conjunta en componentes y con ocho conservo el 96,474 % de la varianza del espacio histórico ponderado. Ajusté el escalado y el PCA con 292.195 registros Historical y apliqué esa misma transformación a Mid y End. Esto mantiene una base común para medir distancias en los tres períodos. El 96,40 % que aparece en el informe anterior corresponde al ajuste global exploratorio. [PCA histórico](../../data/processed/som/41/41_varianza_pca_historico.csv) · [Diseño revisado y antecedente exploratorio, pp. PDF 11–14](../overleaf/Revision_profesora_20261120/Tesis_Joaquin_oleaje_auditoria_referencias_20261121.pdf#page=11)

### 6. ¿Para qué entrenar SOM independientes si necesita una referencia común?

Los mapas independientes muestran cómo se organizan los estados dentro de una combinación modelo–período. Para comparar frecuencias necesito mantener fijo el significado de cada nodo, por lo que asigno Historical, Mid y End al mismo mapa histórico sin actualizar sus pesos. La referencia Historical propia sirve para contrastar ventanas dentro del modelo. La común, entrenada con los cinco Historical, permite medir el acuerdo entre modelos sobre los mismos prototipos. [Diseño climático revisado, pp. PDF 14–16](../overleaf/Revision_profesora_20261120/Tesis_Joaquin_oleaje_auditoria_referencias_20261121.pdf#page=14)

### 7. ¿Qué aportan QE y TE a la elección de 10×10?

QE mide la distancia media entre los registros y su prototipo asignado. TE mide la proporción de registros cuyas dos mejores coincidencias quedan en nodos que no son vecinos, considerando también la diagonal. Los comparé dentro del mismo subconjunto y espacio PCA. Entre las mallas 5×5, 7×7 y 10×10, esta última tuvo el menor QE en las 15 combinaciones y el menor TE en 12, con todos los nodos ocupados. La elección se limita a esas tres resoluciones y las métricas describen el ajuste en la muestra de entrenamiento. [Metodología y resultados de evaluación, pp. PDF 14–17](../overleaf/Revision_profesora_20261120/Tesis_Joaquin_oleaje_auditoria_referencias_20261121.pdf#page=14)

### 8. ¿Cómo calculó el cambio de un estado y qué quiere decir un acuerdo de cinco sobre cinco?

Dividí el número de asignaciones al nodo por los registros válidos de cada modelo y ventana. Resté la frecuencia Historical de la frecuencia futura y promedié las cinco diferencias con el mismo peso. En el nodo 28, +0,696 puntos porcentuales es el cambio medio en End respecto de Historical. El acuerdo 5/5 indica que los cinco cambios individuales son positivos, aunque sus magnitudes difieran. La evidencia corresponde a ese conjunto de simulaciones. [Cambios y acuerdo sobre la referencia común](../../data/processed/som/41/10x10/comparaciones/41_acuerdo_referencia_multimodelo.csv)

### 9. ¿Qué significa que End se redistribuye más que Mid?

En cada modelo y malla sumé la magnitud de los cambios de frecuencia de todos los nodos y dividí por dos, porque lo que pierde un grupo de nodos lo ganan otros. En 10×10, la redistribución media respecto de Historical fue de 6,211 pp para Mid y de 11,916 pp para End. El mismo orden apareció en los cinco modelos de cada malla. Es una medida del cambio en toda la distribución de estados, expresada en puntos porcentuales. [Síntesis de redistribución del código 45](../../data/processed/som/45/45_lectura_resultados.md)

### 10. ¿Puede comparar el nodo 28 de 10×10 con el nodo 28 de 7×7?

Cada malla crea su propia partición y sus propios prototipos. Para comprobar la sensibilidad a la resolución comparé el orden de Mid y End dentro de cada malla y modelo. Obtengo el mismo orden en los 15 casos, aunque las magnitudes dependan de la partición. [Redistribución por malla y modelo](../../data/processed/som/45/45_redistribucion_modelo.csv)

### 11. ¿Cómo verificó que End > Mid no dependiera de unos pocos años?

Remuestreé años completos 5.000 veces, con bloques consecutivos de dos años en el análisis principal y con bloques de uno y tres años como comprobación. Para 10×10, la diferencia observada en la media de los cinco modelos fue de 5,706 pp y el intervalo percentil del 95 % con bloques de dos años fue de 4,159 a 6,151 pp. Este procedimiento mide sensibilidad a los años disponibles con los modelos, el PCA, los mapas y sus asignaciones fijos. Para cuantificar incertidumbre climática más amplia se necesitarían otras realizaciones y evaluar la dependencia entre modelos, entre otras fuentes. [Protocolo y resultados del remuestreo](../../data/processed/som/46/46_lectura_resultados.md)

### 12. ¿Cuánto depende el resultado de la inicialización del SOM?

Repetí el entrenamiento de cada referencia Historical común con tres conjuntos distintos de pesos iniciales y mantuve fijo el resto del protocolo. Después de alinear las cuadrículas por rotación o reflexión, los nueve entrenamientos recuperaron los prototipos finales de sus referencias y conservaron el orden End > Mid. Para ampliar esa comprobación, quedaría variar el orden de los registros, la tasa de aprendizaje y el número de pasadas. [Auditoría de pesos finales](../../data/processed/som/51_sensibilidad_inicializacion/51_auditoria_pesos_finales.csv) · [Resumen de sensibilidad](../../data/processed/som/51_sensibilidad_inicializacion/51_resumen_sensibilidad.csv)

### 13. ¿Un estado más frecuente es siempre un estado que dura más?

La frecuencia depende del número de períodos y de cuánto duran. Definí un período como una secuencia de registros del mismo nodo separados exactamente por tres horas. Por ejemplo, el nodo 28 aumentó 6,90 períodos por año y 0,393 horas por período en End. En el nodo 91 se redujo la frecuencia y hubo menos períodos en los cinco modelos, mientras la duración media cayó en cuatro. Separar las dos medidas permite explicar mejor el cambio de ocupación. [Persistencia sobre referencias Historical](../../data/processed/som/44/44_lectura_resultados.md)

### 14. ¿Qué dice el proyecto sobre las marejadas y los extremos?

El estudio muestra qué combinaciones de oleaje y viento ganan o pierden frecuencia en las simulaciones. Una etiqueta como «marejada» exigiría definir un criterio externo, aplicarlo a los registros y comprobar cómo se relaciona con los nodos. En las figuras, el mapa de Hm0 muestra la altura significativa de cada prototipo y la U-Matrix representa distancias entre vecinos. [Discusión y aspectos abiertos, pp. PDF 34–37](../overleaf/Revision_profesora_20261120/Tesis_Joaquin_oleaje_auditoria_referencias_20261121.pdf#page=34)

### 15. ¿Cuáles son las principales limitaciones de los datos?

El alcance espacial es un punto offshore y el futuro analizado corresponde a dos ventanas de RCP8.5. La unidad de `windspeed` y la convención de procedencia o propagación de las direcciones siguen pendientes de verificación. Por eso reporto el viento en su escala original y los ángulos como valores de la base. Para evaluar la representatividad regional haría falta contrastar las simulaciones con observaciones locales y ampliar el número de puntos estudiados. [Auditoría de metadatos](../metadata/VERIFICACION_VIENTO_DIRECCIONES_20261009.md) · [Discusión del informe, pp. PDF 34–37](../overleaf/Revision_profesora_20261120/Tesis_Joaquin_oleaje_auditoria_referencias_20261121.pdf#page=34)

### 16. ¿Qué tomó de la literatura y cuál fue su aporte personal?

Kohonen sustenta el método SOM y Camus et al. aplicaron ese enfoque al clima de oleaje multivariado. Camus et al. usaron normalización por rango, selección MDA y una distancia euclidiana–circular para el análisis puntual. En este trabajo preparé las series de Valparaíso, utilicé todos los registros completos y adapté la representación a seno y coseno ponderados, PCA y distancia euclídea en los scores. Desarrollé la comparación con referencias Historical fijas y evalué la frecuencia, la persistencia y la sensibilidad por malla y modelo. La contribución es esa caracterización comparativa, con resultados trazables para un punto offshore de Valparaíso. [Antecedentes y diseño, pp. PDF 6–16](../overleaf/Revision_profesora_20261120/Tesis_Joaquin_oleaje_auditoria_referencias_20261121.pdf#page=6)

### 17. ¿Cómo distingue un resultado climático de un problema de representación del SOM?

La frecuencia indica con qué proporción aparecen las asignaciones a los estados fijos. QE y TE evalúan otra cosa, cómo representa el mapa los datos en el espacio PCA. Por eso el informe usa esos indicadores para evaluar la malla y calcula los cambios climáticos a partir de frecuencias sobre la referencia Historical fija. El diagnóstico adicional de emparejamiento de prototipos entre mapas independientes describe distancias estructurales con un criterio específico. [Diagnóstico estructural del código 42](../../data/processed/som/41/comparacion_estructural/42_resumen_comparacion.csv)

### 18. ¿Para qué podría servir este análisis en un estudio costero posterior?

Permite identificar combinaciones de oleaje y viento cuya frecuencia cambia de manera consistente entre las simulaciones. Eso puede orientar qué condiciones conviene mirar con más detalle al planificar otro análisis. Para estimar exposición en la costa o evaluar impactos en infraestructura, habría que incorporar la transformación del oleaje hacia aguas someras, cubrir los sitios de interés y validar las series con datos locales. El resultado de la tesis describe el clima conjunto en el punto offshore estudiado. [Alcance y discusión del informe, pp. PDF 34–37](../overleaf/Revision_profesora_20261120/Tesis_Joaquin_oleaje_auditoria_referencias_20261121.pdf#page=34)

## C. Información pendiente antes de la defensa

- **[PENDIENTE DE CONFIRMACIÓN]** Duración oficial de la exposición y de las preguntas, y datos formales de portada que exija la carrera, como sede, programa y nombre completo del equipo guía. La presentación quedó agendada en la reunión del 20 de noviembre para el 4 de diciembre de 2026 a las 10:00. Corroborar esos datos con la citación oficial. [Transcripción de la reunión, 02:44](../reunion_profesora/20261120/transcripcion_automatica.txt)
- **[PENDIENTE DE CONFIRMACIÓN]** Ficha técnica de la unidad de `windspeed` y del sentido de PWD, MWD y `winddir`. Conservar la escala original y leer los ángulos como aparecen en los datos mientras falte la ficha. [Verificación de metadatos](../metadata/VERIFICACION_VIENTO_DIRECCIONES_20261009.md)
- **Reforzar en el ensayo.** Explicar en menos de un minuto qué representa una celda en la U-Matrix, qué cambia al consultar el mapa de Hm0 y qué evidencia permite comparar Historical con End. Usar los nodos 28 y 91 como ejemplo. [Reunión de revisión, 09:23–24:39](../reunion_profesora/20261120/transcripcion_automatica.txt) · [Componentes y cambios de frecuencia](../../data/processed/som/50/50_componentes_y_cambio_End.csv)
- **Continuidad científica.** Validar las series con observaciones locales, incorporar otras trayectorias o realizaciones, ampliar la sensibilidad del entrenamiento y definir criterios físicos externos para estudiar regímenes o extremos. Son extensiones del alcance actual. [Discusión y conclusiones, pp. PDF 34–37](../overleaf/Revision_profesora_20261120/Tesis_Joaquin_oleaje_auditoria_referencias_20261121.pdf#page=34)
