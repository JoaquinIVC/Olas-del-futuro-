# Guion oral de defensa de título

## Clasificación SOM y cambios proyectados del clima de oleaje y viento

Clasificación multivariada del clima de oleaje y viento en Valparaíso

Joaquín Vilugrón Cárdenas · Universidad Andrés Bello · 4 de diciembre de 2026

**Duración propuesta.** 20 min 55 s de exposición. La duración oficial queda [PENDIENTE DE CONFIRMACIÓN]. Las cinco diapositivas de respaldo se reservan para preguntas.

| Bloque | Tiempo |
|---|---:|
| Portada | 0:25 |
| I. Contextualización | 2:35 |
| II. Marco teórico y estado del arte | 4:00 |
| III. Metodología | 7:00 |
| IV. Resultados | 5:10 |
| V. Conclusiones | 1:45 |
| **Total** | **20:55** |

## 01. Clasificación SOM y cambios proyectados del clima de oleaje y viento

**Sección.** Portada.

**Propósito.** Presentar el tema, el lugar de estudio y el propósito general.

**Contenido visible.** Clasificación SOM y cambios proyectados del clima de oleaje y viento. Clasificación multivariada del clima de oleaje y viento en Valparaíso. Joaquín Vilugrón Cárdenas. Universidad Andrés Bello. 4 de diciembre de 2026.

**Recurso visual.** Portada azul de la plantilla institucional.

**Guion oral.**

Buenos días. En este trabajo estudié cómo cambian las combinaciones de oleaje y viento en un punto mar adentro frente a Valparaíso. Usé mapas autoorganizados para identificar estados que se repiten en las simulaciones y luego comparé su frecuencia entre el período histórico y dos ventanas futuras.

**Evidencia.** Portada y resumen ejecutivo del informe auditado el 21 de noviembre. Fecha acordada en la reunión del 20 de noviembre. [Informe del proyecto](../overleaf/Revision_profesora_20261120/Tesis_Joaquin_oleaje_auditoria_referencias_20261121.pdf) · [Transcripción de la reunión, 02:44](../reunion_profesora/20261120/transcripcion_automatica.txt)

**Tiempo.** 0:25.

**Transición.** Para explicar por qué miré esas combinaciones, conviene partir por lo que una sola variable deja sin describir.

## 02. ¿Qué cambia en el oleaje y el viento frente a Valparaíso?

**Sección.** I. Contextualización.

**Propósito.** Explicar qué se pierde al resumir el clima marítimo con una sola variable y por qué importa para el análisis offshore.

**Contenido visible.** ¿Qué cambia en el oleaje y el viento frente a Valparaíso? Un promedio de altura de ola puede ocultar cambios en las combinaciones de períodos, direcciones y viento. Identificar qué condiciones ganan o pierden frecuencia aporta una base para estudios de clima marítimo e ingeniería costera.

**Recurso visual.** Fotografía de la plantilla institucional en la distribución original de contextualización.

**Guion oral.**

El punto de estudio está frente a Valparaíso, a 33 grados sur y 73 grados oeste. En ese lugar, una ola con cierta altura puede aparecer con períodos distintos y acompañada por condiciones de viento diferentes. Si resumo todo mediante la altura media, esos casos pueden quedar mezclados. Lo mismo pasa si estudio cada variable por separado. Puedo ver que sus promedios cambian, pero pierdo de vista qué combinaciones cambian juntas. Eso importa al caracterizar las condiciones marítimas offshore, porque la duración y frecuencia de una combinación aportan información adicional a su altura típica. Para estudiar las proyecciones, necesitaba una forma de identificar patrones conjuntos y contar su ocurrencia con los mismos criterios entre ventanas de veinte años.

**Evidencia.** Introducción, motivación y datos de entrada. [Informe del proyecto](../overleaf/Revision_profesora_20261120/source/main.tex)

**Tiempo.** 1:15.

**Transición.** Esa necesidad se tradujo en una pregunta sobre distribución de frecuencias y coincidencia entre modelos.

## 03. Pregunta y objetivos

**Sección.** I. Contextualización.

**Propósito.** Presentar la pregunta, el objetivo general y las tareas verificables del proyecto.

**Contenido visible.** ¿Cómo cambia la frecuencia de los estados de oleaje y viento entre Historical, Mid y End, y cuánto coinciden los cinco modelos? Caracterizar los estados y comparar su frecuencia entre períodos. Preparar la base y tratar la circularidad. Describir y evaluar las mallas SOM. Medir el cambio y el acuerdo entre modelos. Examinar persistencia y variación temporal. Comprobar la sensibilidad del resultado.

**Recurso visual.** Pregunta y objetivo general sobre cinco objetivos específicos dispuestos en dos columnas.

**Guion oral.**

La pregunta fue cuánto cambia la frecuencia de los estados conjuntos entre Historical, Mid y End, y cuánto coinciden los cinco modelos en la dirección de esos cambios. Mid y End son dos ventanas de la misma trayectoria RCP8.5. El objetivo general fue caracterizar los estados y comparar su ocurrencia entre períodos. Para hacerlo, preparé la base respetando la circularidad de las direcciones, evalué las mallas y medí los cambios con referencias históricas fijas. También examiné la duración de los episodios, la variación de su frecuencia y la sensibilidad del resultado. La hipótesis de trabajo era que la redistribución sería mayor a fin de siglo y que el cambio de frecuencia tendría el mismo signo en los cinco modelos para algunos estados.

**Evidencia.** Sección «Pregunta, objetivos e hipótesis de trabajo». [Informe del proyecto](../overleaf/Revision_profesora_20261120/source/main.tex)

**Tiempo.** 1:20.

**Transición.** Antes de medir esos cambios, hay que precisar qué llamo estado y cómo se obtiene un nodo.

## 04. Qué representa un nodo SOM

**Sección.** II. Marco teórico y estado del arte.

**Propósito.** Distinguir ubicación, registro y prototipo, y explicar la asignación a la mejor unidad coincidente.

**Contenido visible.** Un punto geográfico genera una serie de estados distintos cada tres horas. Registro de 3 h → BMU o prototipo más cercano en el espacio PCA → malla SOM. La U-Matrix resume distancias entre prototipos vecinos y los mapas de componentes muestran sus valores físicos.

**Recurso visual.** Diagrama de tres pasos que enlaza el registro, su BMU y la vecindad en la malla.

**Guion oral.**

Aunque la ubicación es fija, las condiciones cambian cada tres horas. En cada instante, altura, períodos, direcciones y viento forman un vector. Un mapa autoorganizado aprende prototipos de esos vectores en una cuadrícula. Durante el entrenamiento, para cada registro se identifica el prototipo más cercano y se ajustan ese prototipo y los de su vecindad. Así se favorece que estados parecidos queden próximos en el mapa. Después, con los pesos ya fijos, cada registro se asigna a la mejor unidad coincidente, o BMU. Esa asignación permite contar cuántas veces apareció cada estado y recuperar su secuencia temporal. Los ejes de la cuadrícula representan la organización del algoritmo. La posición geográfica de todos los registros sigue siendo la misma.

**Evidencia.** Metodología y explicación de nodos SOM. [Informe del proyecto](../overleaf/Revision_profesora_20261120/source/main.tex)

**Tiempo.** 1:20.

**Transición.** Esta forma de ordenar estados ya se había aplicado al oleaje y orientó varias decisiones del trabajo.

## 05. Qué aportan los trabajos previos

**Sección.** II. Marco teórico y estado del arte.

**Propósito.** Vincular la literatura con la elección del SOM, la evaluación de la malla y los límites para interpretar extremos.

**Contenido visible.** Camus et al. (2011), estados de mar multivariados y preselección mediante MDA. Liu et al. (2006), evaluación del SOM. Barbariol et al. (2016), caracterización de extremos. Aplicación en Valparaíso, comparación entre ventanas con estados fijos.

**Recurso visual.** Tres filas de referentes y una síntesis de la adaptación local.

**Guion oral.**

Mi referencia más cercana fue Camus y colaboradores, porque caracterizaron el clima de oleaje con estados multivariados y usaron el SOM para ordenar esas combinaciones de forma interpretable. La vecindad de la cuadrícula ayuda a leer similitudes entre estados. Trabajo con esa ventaja y evalúo la configuración, porque el tamaño y la métrica influyen en la solución. Liu y colaboradores aportan antecedentes para esa evaluación, y Barbariol y colaboradores muestran por qué los extremos requieren una caracterización específica. Mi aplicación fue estudiar un punto frente a Valparaíso con estas cinco simulaciones y preguntar cuánto cambia la frecuencia en dos ventanas futuras. Para responderlo, adopté un preprocesamiento acorde con mis datos y definí cómo comparar la ocurrencia del mismo estado entre las ventanas.

**Evidencia.** Introducción, tabla de referentes y bibliografía. [Informe del proyecto](../overleaf/Revision_profesora_20261120/source/main.tex) · [Camus et al. (2011)](https://doi.org/10.1175/JTECH-D-11-00027.1) · [Liu et al. (2006)](https://doi.org/10.1029/2005JC003117) · [Barbariol et al. (2016)](https://doi.org/10.5194/os-12-403-2016)

**Tiempo.** 1:15.

**Transición.** Mantener el significado de cada estado es la razón para fijar el mapa de referencia.

## 06. Cómo comparar el mismo estado

**Sección.** II. Marco teórico y estado del arte.

**Propósito.** Explicar por qué se necesita una referencia fija para atribuir una diferencia de frecuencia al mismo prototipo.

**Contenido visible.** Los SOM independientes describen la estructura de cada conjunto. Historical fijo define los estados comparables para Historical, Mid y End.

**Recurso visual.** Comparación del significado de dos celdas en mapas independientes y flujo de las tres ventanas a una malla Historical fija.

**Guion oral.**

Si entreno un mapa para Historical y otro para End, cada uno organiza sus prototipos de acuerdo con sus propios datos. La celda número 28 de ambos mapas puede describir condiciones distintas, incluso si las dos cuadrículas se ven parecidas. Los mapas independientes sirven para explorar qué estructura aprende el SOM en cada subconjunto. Para comparar frecuencia, primero defino los estados con Historical y mantengo fijos esos prototipos. Después asigno a esa misma referencia los registros de las tres ventanas. Si un nodo pasa de representar un uno por ciento a representar un dos por ciento de los registros, la diferencia es de un punto porcentual y corresponde al mismo estado de referencia. Este diseño también permite distinguir comparar escenarios dentro de un modelo de comparar el mismo estado entre modelos.

**Evidencia.** «Diseño climático revisado» y sección de resultados de mapas separados. [Metodología](../overleaf/Revision_profesora_20261120/source/main.tex) · [Resultados de SOM separados](../overleaf/Revision_profesora_20261120/source/seccion_som_separados.tex)

**Tiempo.** 1:25.

**Transición.** Con ese criterio de comparación, paso a la base y a las decisiones que tomé para prepararla.

## 07. Base de datos y ventanas de análisis

**Sección.** III. Metodología.

**Propósito.** Mostrar el alcance de la base y el control de calidad efectuado.

**Contenido visible.** Un punto offshore a 33° S, 73° O. Historical 1985–2004, Mid RCP8.5 2026–2045, End RCP8.5 2081–2100. 876.560 registros cada 3 horas, 876.551 válidos y nueve excluidos por Hm0 faltante. Access1.0, CMCC-CM, EC-EARTH, MIROC5 y MRI-CGCM3. Mid y End son dos ventanas de la misma trayectoria.

**Recurso visual.** Línea de tiempo de las tres ventanas, recuento de registros y nombres de modelos.

**Guion oral.**

Trabajé con 876.560 registros de simulaciones en un punto offshore. Los cinco modelos son Access1.0, CMCC-CM, EC-EARTH, MIROC5 y MRI-CGCM3. Cada uno aporta tres ventanas de veinte años con registros cada tres horas. En cada fila usé la altura significativa de ola, cuatro medidas de período, dos direcciones de oleaje, la velocidad del viento y su dirección. Al revisar la base identifiqué nueve registros sin altura significativa. Los excluí y quedaron 876.551 registros para el análisis. Conservé la fecha de cada registro y la identificación de su modelo y ventana, porque después necesitaba distinguir los períodos continuos y agrupar frecuencias por año y por mes.

**Evidencia.** «Datos de entrada» y «Preprocesamiento y control de calidad». [Informe del proyecto](../overleaf/Revision_profesora_20261120/source/main.tex) · [Tamaños por subconjunto](../../data/processed/som/41/41_tamanos_subconjuntos.csv)

**Tiempo.** 1:15.

**Transición.** Antes de calcular distancias, tuve que decidir cómo representar los ángulos y las variables redundantes.

## 08. De nueve variables al espacio PCA

**Sección.** III. Metodología.

**Propósito.** Justificar circularidad, estandarización, ponderación y PCA ajustado con datos históricos.

**Contenido visible.** Nueve variables físicas. Tres direcciones representadas con seno y coseno, 12 dimensiones estandarizadas y ponderadas con 1/√2 en cada componente direccional. PCA ajustado con Historical, 8 componentes y 96,474 % de varianza histórica. Proyección futura con el ajuste histórico y la misma escala de los scores.

**Recurso visual.** Tres etapas de transformación y una línea que resume la proyección de Mid y End.

**Guion oral.**

Una dirección de 359 grados está a dos grados de una de 1. Si trabajo con el número directamente, esa cercanía se pierde. Por eso sustituí cada una de las tres direcciones por seno y coseno, con lo que obtuve doce dimensiones. Las estandaricé y multipliqué las componentes direccionales por uno sobre raíz de dos. Esa ponderación compensa el peso nominal que gana una dirección al ocupar dos columnas. Después apliqué análisis de componentes principales. Había medidas de período muy correlacionadas y el PCA me permitió representar esa información con menos dimensiones. Para el análisis climático, ajusté escalado y PCA con los 292.195 registros válidos de Historical. Ocho componentes retuvieron el 96,474 por ciento de la varianza de ese espacio ya estandarizado y ponderado. Proyecté Mid y End con los mismos parámetros y mantuve los scores en su escala para el SOM. Así todos los mapas se construyeron en un espacio de entrada común definido con el período histórico.

**Evidencia.** Código 41, transformación histórica y varianza. [Manifiesto del análisis](../../data/processed/som/41/41_manifest.json) · [Varianza histórica por componente](../../data/processed/som/41/41_varianza_pca_historico.csv)

**Tiempo.** 1:45.

**Transición.** Sobre esas ocho coordenadas entrené los mapas, con funciones distintas para cada diseño.

## 09. Tres usos del SOM en el análisis

**Sección.** III. Metodología.

**Propósito.** Mostrar qué se entrenó, qué se reutilizó y cuál es la referencia de cada comparación.

**Contenido visible.** Mapas separados, 45 en total. Historical propio, cinco mapas históricos reutilizados por malla. Historical común, una referencia por malla. Resoluciones de 5×5, 7×7 y 10×10.

**Recurso visual.** Tres bloques con el uso de los mapas separados, la referencia propia y la referencia común.

**Guion oral.**

Probé tres resoluciones, de 5 por 5, 7 por 7 y 10 por 10. Para cada una entrené quince mapas independientes, uno por combinación de modelo y ventana. Eso me dio 45 mapas para describir cómo se organizan los estados en subconjuntos distintos. De esos mapas reutilicé los cinco Historical de cada resolución. Con cada mapa histórico propio, asigné Mid y End de ese mismo modelo sin actualizar pesos. También entrené una referencia adicional por resolución, usando Historical reunido de los cinco modelos. Esa referencia común me permitió contar el mismo nodo para cada uno de los cinco y calcular su acuerdo. En total entrené 48 mapas. La comparación climática de las siguientes láminas usa los prototipos fijos de la referencia Historical común. La referencia propia conserva, en paralelo, la posibilidad de describir el cambio con estados específicos de cada modelo.

**Evidencia.** Código 41 y «Diseño climático revisado». [Código de entrenamiento](../../codigos/41_som_por_modelo_escenario.py) · [Informe del proyecto](../overleaf/Revision_profesora_20261120/source/main.tex)

**Tiempo.** 1:40.

**Transición.** Con los mapas entrenados, revisé su ajuste y si conservaban la vecindad antes de elegir la resolución de los ejemplos.

## 10. Cómo evalué las tres mallas

**Sección.** III. Metodología.

**Propósito.** Explicar los diagnósticos, el criterio de elección y el alcance de la evaluación.

**Contenido visible.** QE, distancia media al BMU. TE, proporción de registros cuyas dos mejores unidades no son vecinas. La malla 10×10 obtiene el menor QE en 15 de 15 combinaciones y el menor TE en 12 de 15. Referencia Historical común 10×10 con QE 1,4341, TE 0,0334 y 100 nodos ocupados.

**Recurso visual.** Tabla de los resultados de 10×10 en mapas separados y panel de métricas de su referencia Historical común.

**Guion oral.**

Medí tres aspectos. El error de cuantización, QE, es la distancia media de cada registro a su prototipo ganador. El error topográfico, TE, cuenta en qué proporción de registros las dos mejores unidades quedan en celdas que no son vecinas. También revisé si había nodos sin registros. La malla de 10 por 10 obtuvo el menor QE en las quince combinaciones de modelo y escenario y el menor TE en doce. En la referencia común sus cien nodos quedaron ocupados. Por esos resultados la elegí para explicar estados concretos. Los errores caracterizan el ajuste interno dentro del espacio PCA. Para la pregunta climática mantuve las tres resoluciones y comprobé si cambiaba el orden entre Mid y End.

**Evidencia.** Métricas de entrenamiento y tabla de sensibilidad a la inicialización. [Métricas 10×10 Historical común](../../data/processed/som/41/10x10/MULTIMODEL/Historical/41_metricas.json) · [Comparación de referencias](../overleaf/Revision_profesora_20261120/source/seccion_incertidumbre_temporal.tex)

**Tiempo.** 1:10.

**Transición.** Una vez fijado el mapa, la comparación comienza contando registros en cada nodo.

## 11. Cómo medí el cambio climático

**Sección.** III. Metodología.

**Propósito.** Separar cambio por nodo, coincidencia entre modelos, redistribución global y persistencia.

**Contenido visible.** Frecuencia = 100 × registros del nodo / registros válidos. Δf = futuro − Historical. Cambio promedio con igual peso por modelo y conteo de signos coincidentes. Redistribución = ½ Σ |Δf| por modelo antes del promedio.

**Recurso visual.** Tres bloques con las fórmulas de cambio por nodo, acuerdo y redistribución total.

**Guion oral.**

Para cada modelo y ventana, dividí los registros de un nodo por el total válido. Resté la frecuencia de Historical a la frecuencia futura y obtuve una diferencia en puntos porcentuales. El promedio multimodelo da el mismo peso a cada modelo, y el acuerdo cuenta cuántos coinciden en el signo. También calculé cuánto se redistribuye el conjunto completo de estados. Para eso sumé las diferencias absolutas y dividí por dos. La división evita contar dos veces la frecuencia que sale de unos nodos y entra a otros. Para estudiar persistencia conservé el orden cronológico. Un período reúne asignaciones al mismo nodo separadas exactamente por tres horas, dentro de un modelo y una ventana. Un cambio de nodo o un salto temporal inicia otro período.

**Evidencia.** Definiciones de frecuencia, redistribución y reconstrucción temporal. [Metodología](../overleaf/Revision_profesora_20261120/source/main.tex) · [Lectura del código 44](../../data/processed/som/44/44_lectura_resultados.md)

**Tiempo.** 1:10.

**Transición.** Se ve mejor qué mide la clasificación si sigo dos estados con alturas de ola casi iguales.

## 12. Alturas similares, cambios opuestos

**Sección.** IV. Resultados.

**Propósito.** Usar dos estados comparables para interpretar qué información aporta el SOM más allá de Hm0.

**Contenido visible.** End frente a Historical en la referencia Historical común 10×10. Nodo 28, Hm0 2,898 m, Tpeak 13,629 s, frecuencia 1,6780 % → 2,3737 % y cambio +0,696 pp. Nodo 91, Hm0 2,896 m, Tpeak 12,356 s, frecuencia 2,2742 % → 1,0186 % y cambio −1,256 pp. Acuerdo 5/5 en ambos cambios.

**Recurso visual.** Tabla comparativa de Hm0, Tpeak y frecuencia de los nodos 28 y 91.

**Guion oral.**

Ambos prototipos tienen una altura significativa cercana a 2,90 metros. La diferencia aparece cuando miro el resto del perfil. El nodo 28 tiene un período de pico más largo y los dos estados difieren en los ángulos del oleaje y del viento. Entre Historical y End, el nodo 28 pasó de ocupar cerca del 1,68 por ciento de los registros al 2,37 por ciento, una subida de 0,696 puntos porcentuales. El nodo 91 pasó de 2,27 a 1,02 por ciento, una caída de 1,256 puntos. Los cinco modelos coincidieron en el signo para ambos estados. Si mirara solo la altura de ola de estos prototipos, la diferencia se perdería. La clasificación permite ver que gana frecuencia una combinación de condiciones mientras pierde frecuencia otra combinación con altura casi idéntica.

**Evidencia.** Perfil físico de los nodos y diferencias por modelo. [Tabla de nodos 28 y 91](../../data/processed/som/50/50_nodos_destacados.csv) · [Mapas de componentes y cambio](../../data/processed/som/50/50_componentes_y_cambio_End.png)

**Tiempo.** 1:25.

**Transición.** Esos dos casos ayudan a leer el mapa completo. La siguiente comparación mide cuánto se desplaza la distribución en su conjunto.

## 13. End redistribuye más frecuencia que Mid

**Sección.** IV. Resultados.

**Propósito.** Presentar el hallazgo central y mostrar que el orden se repite en las mallas y modelos evaluados.

**Contenido visible.** Redistribución media Mid / End respecto de Historical, en pp. 5×5, 4,94 / 10,64. 7×7, 5,55 / 11,06. 10×10, 6,21 / 11,92. End > Mid en 15 de 15 combinaciones modelo × malla.

**Recurso visual.** Gráfico de barras agrupadas con los promedios de las cinco simulaciones para cada resolución.

**Guion oral.**

Cada comparación mide cuánto cambia la distribución completa de frecuencias respecto de Historical. En 10 por 10, el promedio de los cinco modelos fue de 6,21 puntos porcentuales para Mid y 11,92 para End. El mismo orden aparece en las otras dos resoluciones. En 5 por 5, las medias van de 4,94 a 10,64 puntos. En 7 por 7, de 5,55 a 11,06. Si en vez de mirar el promedio voy modelo por modelo, encuentro End por encima de Mid en las quince comparaciones. El resultado más estable es ese orden. Una malla más fina subdivide los estados y puede cambiar la magnitud de la redistribución aunque se usen exactamente los mismos registros. Por eso la comparación que responde a la pregunta climática es entre Mid y End dentro de una misma malla y un mismo modelo.

**Evidencia.** Síntesis de redistribución sobre referencias Historical comunes. [Figura del código 45](../../data/processed/som/45/45_redistribucion_entre_mallas.png) · [Resumen por malla](../../data/processed/som/45/45_resumen_redistribucion_mallas.csv)

**Tiempo.** 1:30.

**Transición.** Después revisé si estas diferencias de frecuencia iban acompañadas de episodios más frecuentes, más largos o concentrados en ciertos meses.

## 14. Qué cambió en la persistencia

**Sección.** IV. Resultados.

**Propósito.** Explicar los mecanismos temporales detrás de ejemplos concretos y distinguirlos de la persistencia agregada.

**Contenido visible.** End − Historical en la referencia común 10×10. Nodo 28, +6,90 períodos/año y +0,393 h, ambos 5/5. Nodo 71, −8,02 períodos/año y −0,802 h, ambos 5/5. Nodo 91, −5,58 períodos/año, 5/5, y −2,968 h, 4/5. En junio, la frecuencia del nodo 91 cae 3,592 pp con acuerdo 5/5.

**Recurso visual.** Tabla de los cambios en número de períodos y duración media con los conteos de acuerdo.

**Guion oral.**

En el nodo 28, parte del aumento de frecuencia se explica porque aparece en cerca de siete períodos más por año y parte porque sus períodos duran un poco más. El nodo 71 pierde cerca de ocho períodos por año y esos períodos también se acortan. En el nodo 91, la disminución de frecuencia de End es más marcada en invierno. Supera los dos puntos porcentuales en junio, julio y agosto, y los cinco modelos coinciden en la disminución para cada mes. Cuando junto todos los nodos de 10 por 10, el cambio medio de duración es de 0,079 horas a la baja. Los comportamientos distintos de cada nodo se suavizan al agregarlos.

**Evidencia.** Reconstrucción temporal del código 44 y síntesis del código 45. [Resultados temporales](../../data/processed/som/44/44_lectura_resultados.md) · [Ciclo mensual](../../data/processed/som/44/10x10/multimodelo/44_ciclo_mensual_seleccionados.png) · [Síntesis entre mallas](../overleaf/Revision_profesora_20261120/source/seccion_sintesis_mallas_historicas.tex)

**Tiempo.** 1:10.

**Transición.** Faltaba comprobar cuánto dependía el resultado central de los años disponibles y de los pesos de partida del SOM.

## 15. Sensibilidad a los años y a la inicialización

**Sección.** IV. Resultados.

**Propósito.** Mostrar las comprobaciones que respaldan el orden End > Mid e identificar los factores que quedaron fijos.

**Contenido visible.** Intervalos percentiles del 95 % con bloques de dos años. 5×5, D +5,703 pp [4,163 a 6,463]. 7×7, D +5,511 pp [4,000 a 6,177]. 10×10, D +5,706 pp [4,159 a 6,151]. Contraste positivo con bloques de uno, dos y tres años y tres semillas alternativas por malla.

**Recurso visual.** Tabla de contrastes e intervalos para las tres mallas con una síntesis de las comprobaciones.

**Guion oral.**

Remuestreé años completos dentro de cada modelo y ventana, con los mapas y asignaciones fijos. Para 10 por 10, el contraste observado entre la redistribución de End y Mid fue de 5,71 puntos porcentuales. Con bloques de dos años, el intervalo percentil quedó entre 4,16 y 6,15 puntos. El orden se mantuvo también en las otras dos mallas y al cambiar el largo de los bloques. En una prueba aparte, cambié los pesos iniciales tres veces por malla. Los nueve entrenamientos reprodujeron sus referencias al alinear las cuadrículas. La primera prueba cubre la variabilidad entre los años disponibles. La segunda cubre los arranques ensayados con el mismo orden y la misma configuración de entrenamiento.

**Evidencia.** Códigos 46 y 51. [Sensibilidad temporal](../../data/processed/som/46/46_lectura_resultados.md) · [Auditoría de pesos finales](../../data/processed/som/51_sensibilidad_inicializacion/51_auditoria_pesos_finales.csv)

**Tiempo.** 1:05.

**Transición.** Con esas comprobaciones, puedo cerrar con el aporte del trabajo y precisar hasta dónde llegan los resultados.

## 16. Qué aporta esta comparación

**Sección.** V. Conclusiones.

**Propósito.** Responder la pregunta inicial, vincular el aporte con los objetivos y precisar qué evidencia requeriría un estudio posterior.

**Contenido visible.** El fin de siglo redistribuye más la frecuencia de los estados de oleaje y viento que mediados de siglo. Aporte de una referencia histórica fija y trazable. Un punto offshore, cinco simulaciones y dos ventanas futuras de RCP8.5. Continuidad con observaciones, más sitios y escenarios y criterios físicos de extremos.

**Recurso visual.** Cierre con el hallazgo principal y tres filas de aporte, alcance y continuidad.

**Guion oral.**

El trabajo partió de una pregunta sobre qué combinaciones de oleaje y viento cambian de frecuencia frente a Valparaíso. Para responderla, preparé la base, caractericé los estados y fijé prototipos históricos que se pueden seguir en las tres ventanas. Encontré que la distribución cambia más hacia End que hacia Mid en los cinco modelos y en las tres mallas evaluadas. También identifiqué estados con cambios de signo compartido y mostré que la persistencia y la estacionalidad ayudan a explicar cómo ocurre esa redistribución. El análisis corresponde a un punto offshore, una trayectoria futura y las simulaciones disponibles. Para ampliar su interpretación física, haría falta confirmar la unidad de la velocidad del viento y la convención de las direcciones, contrastar datos con observaciones locales y definir criterios externos para el análisis de extremos. La contribución de este proyecto es dejar un procedimiento reproducible para seguir los mismos estados de oleaje y viento y mostrar qué cambios de ocurrencia coinciden entre modelos. Muchas gracias.

**Evidencia.** Discusión, trazabilidad y conclusiones de la revisión del 21 de noviembre. [Informe auditado](../overleaf/Revision_profesora_20261120/Tesis_Joaquin_oleaje_auditoria_referencias_20261121.pdf)

**Tiempo.** 1:45.

**Transición.** Quedo disponible para sus preguntas.

## 17. Del SOM global a la referencia histórica

**Sección.** Respaldo de metodología.

**Propósito.** Aclarar por qué el proyecto contiene dos resultados de PCA y dos conjuntos de nodos de 10×10.

**Contenido visible.** Hito 1, transformación y SOM global con todas las ventanas, 8 PC y 96,40 %. Diseño climático, escalado y PCA solo Historical, 8 PC y 96,474 %, mapas independientes descriptivos y referencias históricas fijas.

**Recurso visual.** Tabla de ambos diseños con columnas para entrenamiento, comparaciones y productos asociados.

**Guion oral.**

El Hito 1 me permitió verificar que podía preparar toda la base, aplicar PCA y obtener un SOM donde se leyeran los estados en sus variables físicas. En el diseño climático posterior, el espacio de entrada y las referencias quedaron definidos con Historical para medir cómo se proyectan sobre él los registros futuros. La varianza retenida corresponde al espacio ajustado en cada caso. El número de un nodo identifica una celda de su mapa. Por ejemplo, el nodo 71 del Hito 1 y el nodo 71 de la referencia histórica pertenecen a experimentos distintos.

**Evidencia.** Códigos 27–32 y 41. [Traspaso del Hito 1](../../CODEX_HANDOFF.md) · [Manifiesto del análisis climático](../../data/processed/som/41/41_manifest.json)

**Tiempo.** A demanda.

**Transición.** Para ver qué estructura entrega el mapa, puedo mostrar la U-Matrix y un componente físico.

## 18. Cómo leer la U-Matrix y el acuerdo

**Sección.** Respaldo de marco teórico y resultados.

**Propósito.** Interpretar correctamente vecinos, distancias y altura significativa de prototipos.

**Contenido visible.** U-Matrix por ventana en Access1.0. Distancias locales entre prototipos en el espacio PCA. Un patrón puede ocupar posiciones distintas en mapas independientes. Cambio por nodo y acuerdo para Mid y End en la referencia Historical común fija.

**Recurso visual.** U-Matrix de los tres mapas independientes de Access1.0 y figura de cambio y acuerdo de la referencia Historical común.

**Guion oral.**

Las tres U-Matrix de Access1.0 muestran la distancia local entre prototipos vecinos en cada ventana. Los valores altos señalan separaciones dentro de cada mapa. Cada entrenamiento reorganiza el conjunto, de modo que un patrón puede aparecer en otra celda. Los paneles de la derecha corresponden a la referencia común fija. Ahí sí puedo seguir una celda de Mid a End porque sus pesos se mantienen. En el panel inferior, cinco indica que todos los modelos proyectan aumento en ese nodo y cero indica que ninguno proyecta aumento. Para establecer cuánto acuerdo hay en una disminución, reviso el signo y los cambios individuales.

**Evidencia.** Códigos 43 y 48. [U-Matrix de Access1.0](../overleaf/Revision_profesora_20261120/source/figuras/48_u_matrix_Access1_0.png) · [Cambio y acuerdo multimodelo](../../data/processed/som/41/figuras_seleccionadas_es/43_ensamble_y_acuerdo_referencia_historica_10x10.png)

**Tiempo.** A demanda.

**Transición.** Si la pregunta es por la estabilidad del resultado global, puedo detallar el remuestreo y sus supuestos.

## 19. Protocolo de sensibilidad temporal

**Sección.** Respaldo de evaluación.

**Propósito.** Precisar el contraste, la unidad de remuestreo y las fuentes de incertidumbre que quedaron fuera.

**Contenido visible.** Remuestreo de años completos por modelo y ventana. 5.000 réplicas y bloques móviles principales de dos años, con contrastes de uno y tres. Reutilización de la misma réplica histórica en ambos términos de D = R(End) − R(Mid). Al retirar cualquiera de los modelos, el contraste medio observado sigue positivo en las tres mallas.

**Recurso visual.** Cuadro con la unidad, el remuestreo, el término histórico común y la prueba de exclusión.

**Guion oral.**

Recalculé el contraste con frecuencias obtenidas al remuestrear años completos con reposición. Cada réplica usa la misma muestra histórica para comparar End y Mid. Los bloques de dos años conservan parte de la dependencia entre años vecinos. Los quince intervalos individuales modelo–malla quedaron sobre cero con ese tamaño de bloque. Los intervalos multimodelo conservaron esa propiedad con bloques de uno y tres años. Como comprobación separada, el contraste medio observado siguió siendo positivo al excluir cualquiera de los cinco modelos. La interpretación se limita a la sensibilidad temporal de estas simulaciones con mapas y asignaciones fijos. Para estimar incertidumbre climática más amplia se necesitarían otras realizaciones y evaluar también la dependencia y las diferencias estructurales entre modelos.

**Evidencia.** Nota y tabla del código 46. El contraste e intervalos de bloques de dos años son 5,703 pp [4,163 a 6,463] en 5×5, 5,511 pp [4,000 a 6,177] en 7×7 y 5,706 pp [4,159 a 6,151] en 10×10. Los resultados para bloques de uno y tres años están en la tabla fuente. [Lectura del remuestreo](../../data/processed/som/46/46_lectura_resultados.md) · [Intervalos multimodelo](../../data/processed/som/46/46_intervalos_media_modelos.csv)

**Tiempo.** A demanda.

**Transición.** La estacionalidad y la duración de cada estado se responden con métricas temporales por separado.

## 20. Variación anual y ciclo mensual

**Sección.** Respaldo de resultados.

**Propósito.** Mostrar cómo se reconstruyen los períodos, qué expresan las curvas y cuáles son los cambios de invierno del nodo 91.

**Contenido visible.** Frecuencia anual y ciclo mensual para los nodos 28, 71 y 91 de la referencia Historical común 10×10. Veinte años por ventana.

**Recurso visual.** Dos figuras del código 44. A la izquierda, frecuencias anuales. A la derecha, ciclo mensual.

**Guion oral.**

La frecuencia mensual usa todos los registros válidos del mismo mes calendario en los veinte años de cada ventana. La frecuencia anual usa los registros de cada año. Los períodos se construyen a partir de la secuencia de asignaciones, por eso un mismo episodio puede cruzar un año sin partirse. En la referencia común 10 por 10 reconstruí 390.792 períodos. Como comprobación, la frecuencia se recupera multiplicando el número de períodos por su duración media y dividiendo por el total de horas válidas. El ciclo mensual permite identificar en qué meses se concentra la caída del nodo 91 y la variación anual muestra la dispersión entre los años disponibles.

**Evidencia.** Código 44. [Definiciones y controles](../../data/processed/som/44/44_lectura_resultados.md) · [Ciclo mensual](../../data/processed/som/44/10x10/multimodelo/44_ciclo_mensual_seleccionados.png) · [Frecuencias anuales](../../data/processed/som/44/10x10/multimodelo/44_frecuencia_anual_seleccionados.png)

**Tiempo.** A demanda.

**Transición.** Los productos y las referencias de cada etapa permiten rastrear esas cifras.

## 21. Referencias y trazabilidad

**Sección.** Respaldo de referencias.

**Propósito.** Facilitar el acceso a los trabajos de referencia y a los archivos de verificación del proyecto.

**Contenido visible.** Kohonen (2001), DOI 10.1007/978-3-642-56927-2. Camus et al. (2011), DOI 10.1175/JTECH-D-11-00027.1. Liu et al. (2006), DOI 10.1029/2005JC003117. Barbariol et al. (2016), DOI 10.5194/os-12-403-2016. Productos de los códigos 41, 44–46, 50 y 51.

**Recurso visual.** Referencias seleccionadas y correspondencia entre códigos y evidencias de la defensa.

**Guion oral.**

La ruta de reproducción parte en el código 41, que registra la transformación histórica, los mapas y sus asignaciones. El 44 reconstruye períodos y frecuencias anuales y mensuales. El 45 resume la redistribución y el 46 evalúa su sensibilidad a los años. El 50 genera los perfiles de la referencia histórica y el 51 comprueba la sensibilidad a la inicialización. La bibliografía del informe identifica el origen de las decisiones metodológicas y sus antecedentes.

**Evidencia.** Tabla de trazabilidad y bibliografía. [Informe auditado](../overleaf/Revision_profesora_20261120/Tesis_Joaquin_oleaje_auditoria_referencias_20261121.pdf) · [Bibliografía del proyecto](../overleaf/Revision_profesora_20261120/source/references.bib) · [Kohonen (2001)](https://doi.org/10.1007/978-3-642-56927-2) · [Camus et al. (2011)](https://doi.org/10.1175/JTECH-D-11-00027.1) · [Liu et al. (2006)](https://doi.org/10.1029/2005JC003117) · [Barbariol et al. (2016)](https://doi.org/10.5194/os-12-403-2016)

**Tiempo.** A demanda.

**Transición.** Cierre del material de respaldo.
