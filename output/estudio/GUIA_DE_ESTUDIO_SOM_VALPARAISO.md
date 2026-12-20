# Guía para comprender y defender el proyecto SOM de Valparaíso

Esta guía explica el trabajo en el mismo orden en que conviene contarlo oralmente. Está basada en los resultados validados y en el informe actualizado al 12 de octubre de 2026. Los números son resultados calculados; las frases sobre su significado son interpretaciones que deben respetar sus límites.

Informe para practicar con las figuras: [PDF actualizado](</C:/Users/chico/Desktop/proyecyto de titulo/output/overleaf/Actualizacion_web_20261007/Tesis_Joaquin_oleaje_metadatos_20261012.pdf>). Las seis figuras temporales de las tres mallas están en las páginas PDF 34–39.

## 1. La pregunta de investigación

**Pregunta:** ¿Cómo se organizan los estados conjuntos de oleaje y viento en un punto offshore de Valparaíso y cómo cambia la frecuencia con que aparecen esos estados entre el período histórico y dos ventanas futuras bajo RCP8.5?

La unidad observada es un **registro temporal de tres horas** en un punto espacial fijo. No se está haciendo un mapa geográfico de cien lugares. Se clasifican combinaciones de condiciones meteo-oceanográficas; cada registro se asigna al prototipo SOM más parecido.

El análisis compara tres ventanas de 20 años: Historical (1985–2004), Mid RCP8.5 (2026–2045) y End RCP8.5 (2081–2100). Se usaron cinco modelos: Access1.0, CMCC-CM, EC-EARTH, MIROC5 y MRI-CGCM3. **RCP8.5 es el escenario de las simulaciones, no una predicción garantizada de lo que ocurrirá.**

## 2. El flujo completo en una frase

**Datos → control de calidad → tratamiento circular y estandarización → PCA → SOM global → asignación de registros a nodos → frecuencia, acuerdo, persistencia y variación temporal → sensibilidad a la malla.**

| Etapa | Pregunta que responde | Producto principal |
|---|---|---|
| Datos y control | ¿Qué se observa y qué registros sirven? | 876.560 registros; 876.551 válidos; nueve excluidos por Hm0 faltante, sin interpolar. |
| Preprocesamiento | ¿Cómo comparar variables con escalas y ángulos diferentes? | Nueve variables físicas transformadas en 12 dimensiones matemáticas. |
| PCA, código 27 | ¿Cómo reducir redundancia antes del SOM? | Ocho componentes, 96,40 % de varianza del espacio estandarizado y ponderado. |
| Validación, código 29 | ¿Qué tamaño de malla usar entre los evaluados? | 10×10 obtuvo los menores QE y TE de 5×5, 7×7 y 10×10. |
| SOM y BMU, código 30 | ¿Qué estado representa cada registro? | Un único SOM global, 100 prototipos, 876.551 asignaciones. |
| Tiempo, código 31 | ¿Cuánto tiempo seguido permanece cada estado? | 392.497 períodos continuos en la malla 10×10. |
| Mapas, código 32 | ¿Cómo se ve la estructura del SOM? | Mapa de Hm0 por prototipo y U-Matrix. |
| Clima, código 33 | ¿Qué estados ganan o pierden frecuencia por modelo? | Cambios en puntos porcentuales, media y acuerdo de cinco modelos. |
| Física, código 34 | ¿Cómo son los prototipos que más cambian? | Tabla de Hm0, períodos, viento y ángulos de nodos destacados. |
| Persistencia, código 35 | ¿El cambio viene de más períodos o de períodos más largos? | Número de períodos/año y duración media por modelo y nodo. |
| Tiempo anual/mensual, código 36 | ¿Hay variación entre años y estaciones? | Series anuales y ciclo mensual para el SOM 10×10. |
| Tres mallas, códigos 37 y 39 | ¿Dependen los resúmenes de la resolución elegida? | Frecuencia, acuerdo, persistencia y variación anual/mensual en 5×5, 7×7 y 10×10. |

Los códigos 38 y 40 prepararon figuras y paquetes para el informe y la revisión. No son nuevos experimentos científicos. Los análisis 33–36 no reentrenaron el SOM global; 37 y 39 reutilizaron las mallas que ya estaban entrenadas.

## 3. Qué entró al SOM y por qué se preprocesó

Las nueve variables físicas son Hm0, Tpeak, PWD, MWD, Tz, Tm10, Tm01, `windspeed` y `winddir`. PWD, MWD y `winddir` son ángulos: 359° y 1° están cerca físicamente, aunque su diferencia aritmética sea 358°. Por eso cada ángulo se representó con **seno y coseno**. Las seis variables no direccionales más dos componentes de cada una de las tres direcciones suman **12 dimensiones matemáticas**.

Luego se estandarizaron las dimensiones y se multiplicaron las componentes direccionales por **1/√2**. Esto reduce el doble peso nominal que aparece cuando una dirección ocupa dos columnas. Es una adaptación práctica: **no demuestra igualdad de importancia física entre variables ni reproduce exactamente el método de Camus et al.**

Los períodos Tz, Tm10 y Tm01 estaban correlacionados. En vez de eliminar uno arbitrariamente, se aplicó PCA al espacio preprocesado. Ocho componentes superaron el criterio de 95 % y conservaron **96,40 % de la varianza de ese espacio**, no «96,40 % de toda la física del océano». Los scores PCA entraron al SOM sin una segunda estandarización.

**Cómo contarlo:** «Primero convertimos las direcciones en variables continuas y llevamos todas las entradas a una escala comparable. Luego resumimos su redundancia con PCA, manteniendo casi toda la varianza del espacio de trabajo antes de entrenar el SOM».

## 4. Qué es un nodo SOM

El SOM aprende **prototipos**: vectores que representan combinaciones típicas de todas las variables. La malla coloca prototipos semejantes cerca. Para cada registro de tres horas se busca el prototipo más parecido, llamado **BMU** (*Best Matching Unit*). Un nodo puede recibir miles de registros de distintos años, modelos y escenarios.

Tres distinciones esenciales:

1. **Punto espacial ≠ nodo SOM.** Hay un punto offshore; los cien nodos son cien estados multivariados, no cien coordenadas geográficas.
2. **Prototipo ≠ observación individual.** El Hm0 del nodo es una propiedad del prototipo; los registros asignados al nodo varían alrededor de él.
3. **Nodo fijo ≠ frecuencia fija.** El prototipo 71 es el mismo en Historical, Mid y End dentro del SOM global 10×10. Cambia cuántas veces se ocupa.

La U-Matrix muestra distancias entre prototipos vecinos en el espacio usado por el SOM. Zonas de mayor valor sugieren transiciones más marcadas entre estados; **no son distancias geográficas**. El mapa de Hm0 ayuda a leer una propiedad física de cada prototipo, pero no basta para describirlo: también importan los períodos, el viento y los ángulos.

## 5. Por qué se eligió la malla 10×10

| Malla | Nodos | QE | TE | Nodos vacíos |
|---|---:|---:|---:|---:|
| 5×5 | 25 | 1,583845 | 0,107930 | 0 |
| 7×7 | 49 | 1,505137 | 0,049562 | 0 |
| 10×10 | 100 | 1,445573 | 0,032880 | 0 |

**QE** (*quantization error*) mide, en el espacio PCA usado para entrenar, la distancia media entre cada registro y su prototipo asignado. **TE** (*topographic error*) mide la proporción de registros cuyos dos prototipos más cercanos no son vecinos en la malla. Valores menores favorecen una mejor representación y conservación de vecindad. Entre estas tres alternativas y con el mismo espacio de entrada, 10×10 tuvo los menores QE y TE, sin nodos vacíos. **No es un óptimo universal**.

Las mallas 5×5, 7×7 y 10×10 tienen distinto número de prototipos. El «nodo 8» de 5×5 **no equivale** al «nodo 8» de 10×10. Las comparaciones Historical–Mid–End son válidas **dentro de una misma malla**, donde sus prototipos se mantienen fijos.

## 6. Cómo se midió el cambio climático proyectado

Para cada modelo, escenario y nodo:

**Frecuencia del nodo (%) = 100 × registros asignados al nodo / registros válidos del modelo y escenario.**

**Cambio (pp) = frecuencia futura (%) − frecuencia Historical (%).**

«pp» significa **puntos porcentuales**. Si un nodo pasa de 1,434 % a 0,575 %, cambia **−0,859 pp**. No es correcto decir que disminuye «0,859 %» sin aclarar que se está hablando de puntos porcentuales. Como las frecuencias de todos los nodos suman 100 % en cada modelo y escenario, las diferencias entre nodos se compensan: el resultado habla de **redistribución de estados**.

Primero se calculó el cambio de cada uno de los cinco modelos respecto de su propio Historical. Después se promediaron esos cinco cambios con **igual peso**. Se informó cuántos modelos aumentan o disminuyen en cada nodo. Por ejemplo, «5/5» significa que los cinco coinciden en el **signo**. No dice cuánto cambia cada uno ni constituye una prueba estadística.

### Dos ejemplos que conviene dominar

**Nodo 71:** en End su frecuencia media pasa de 1,699 % a 2,207 %: **+0,508 pp**. Aumenta en cuatro modelos, pero MIROC5 disminuye. Por eso la media resume una señal positiva con discrepancia entre modelos; no se debe decir que «todos coinciden».

**Nodo 100:** pasa de 1,434 % a 0,575 %: **−0,859 pp**. Disminuye en los cinco modelos. Su prototipo tiene Hm0 ≈ 3,55 m, pero eso no demuestra que disminuya *todo* el oleaje alto: otros estados con Hm0 relativamente elevado pueden ganar frecuencia. La lectura correcta es que **esta combinación concreta** de variables aparece menos.

En End los nodos 3, 4 y 5 aumentan en los cinco modelos. Los cinco mayores descensos —100, 80, 99, 70 y 98— también tienen acuerdo 5/5. En los 100 nodos, 36 presentan acuerdo unánime y 69 acuerdo de al menos cuatro modelos. En Mid las cifras son 20 y 58. El acuerdo es descriptivo: cinco modelos no son automáticamente cinco réplicas independientes.

## 7. Frecuencia, persistencia e intensidad son cosas distintas

**Frecuencia** indica qué porcentaje de registros se asigna a un estado. **Persistencia** indica cuánto duran secuencias consecutivas de ese mismo estado. **Intensidad** es una propiedad física de los registros o del prototipo, como Hm0. Una frecuencia alta no implica mayor intensidad ni mayor duración.

Un período continuo se define dentro de un mismo modelo y escenario mientras el nodo asignado no cambia y los registros conservan la separación de tres horas. Su duración representada es **3 horas × número de registros**. En 10×10 se reconstruyeron **392.497 períodos**. La mediana global de duración es de 6 h en los tres escenarios; las medias son aproximadamente 6,72 h en Historical, 6,71 h en Mid y 6,67 h en End. Eso no significa que cada nodo permanezca igual.

En el **nodo 100**, de Historical a End, la media de períodos por año baja de 7,11 a 3,33 y la duración media baja de 18,38 a 14,51 h. Ambas medidas disminuyen en los cinco modelos. Su frecuencia menor se asocia con **menos períodos y períodos más cortos**. En el **nodo 71**, períodos/año y duración aumentan en promedio, pero los modelos no presentan una respuesta idéntica.

Los períodos pueden quedar truncados por los límites de una ventana o por huecos. No se corrigió esa censura; se describen las secuencias observadas.

## 8. Qué enseñan los años, meses y tres mallas

La frecuencia anual se calcula para cada uno de los 20 años de cada ventana y modelo. **Las tres ventanas no forman una serie temporal continua**: entre 2004 y 2026, y entre 2045 y 2081, este informe no muestra una trayectoria año a año. Las líneas anuales permiten ver fluctuaciones dentro de cada ventana y diferencias entre modelos, pero no prueban significancia.

El ciclo mensual reúne, para cada mes calendario, los registros de los 20 años de una ventana. Los contrastes comparan, por ejemplo, junio End con junio Historical dentro de cada modelo. En el nodo 100 la disminución media End–Historical es mayor en **junio (−2,704 pp), julio (−2,416 pp) y agosto (−2,359 pp)**, con descenso en los cinco modelos en cada mes. Eso indica estructura estacional de la redistribución, no que todos los junios futuros sean iguales. Los cambios mensuales en pp no se suman directamente para reconstruir el cambio de toda la ventana.

Los códigos 37 y 39 repitieron los resúmenes en las tres mallas. Los períodos totales fueron **241.136 en 5×5, 309.738 en 7×7 y 392.497 en 10×10**. Una malla más fina divide la serie en más estados y genera más transiciones; por eso disminuye la duración global media de los períodos. **Esa diferencia entre mallas se debe a la resolución del clasificador y no es, por sí sola, un efecto climático.**

Las seis figuras temporales en español del informe son una anual y una mensual por cada malla. Para leerlas, identifica primero la malla, el nodo, el escenario, el denominador de la frecuencia y si la línea representa un modelo o la media de cinco modelos. En las mensuales la banda es el rango mínimo–máximo entre modelos, **no un intervalo de confianza**.

## 9. Límites que debes decir con seguridad

- **Metadatos:** los archivos fuente no documentan la unidad de `windspeed` ni si los ángulos indican «desde» o «hacia». Se habla de valores de `windspeed` en la escala original y de ángulos en grados; no se adjudica una procedencia cardinal.
- **Significancia:** 5/5 es acuerdo de signo, no significancia estadística. Las bandas mínimo–máximo tampoco son intervalos de confianza. Si se quisiera afirmar que una señal supera la variabilidad, habría que definir y ejecutar una evaluación inferencial adecuada.
- **Etiquetas físicas:** un nodo no se llama automáticamente «tormenta», «marejada» o «swell». Harían falta criterios físicos externos y un análisis de extremos específico.
- **Alcance de la proyección:** el resultado compara ventanas simuladas bajo RCP8.5; no atribuye por sí solo un mecanismo causal ni garantiza un futuro observado.
- **Comparación de mallas:** un identificador de nodo no tiene el mismo significado físico en 5×5, 7×7 y 10×10.

Reconocer estos límites es parte de defender bien el trabajo; no invalida las comparaciones descriptivas que sí se calcularon.

## 10. Guion oral de unos dos minutos

> Mi proyecto clasifica estados conjuntos de oleaje y viento en un punto offshore de Valparaíso y compara su frecuencia entre Historical y dos ventanas futuras bajo RCP8.5. Partí de 876.560 registros de cinco modelos; excluí nueve con Hm0 faltante. Transformé las tres direcciones con seno y coseno, estandaricé las variables y apliqué PCA para reducir redundancia. Ocho componentes conservan 96,40 % de la varianza del espacio preprocesado. Entrené un SOM global común a modelos y escenarios; entre 5×5, 7×7 y 10×10 elegí 10×10 por sus menores errores QE y TE entre las alternativas evaluadas, sin nodos vacíos. Cada nodo es un estado multivariado, no un lugar geográfico. Después comparé la frecuencia de esos mismos estados por modelo y escenario. Por ejemplo, el nodo 71 aumenta 0,508 puntos porcentuales en End, con cuatro modelos a favor, y el nodo 100 disminuye 0,859 puntos porcentuales en los cinco modelos. También estudié cuánto duran los períodos continuos y cómo varía la ocupación entre años y meses. Los resultados indican redistribución de estados, no un aumento uniforme de todo el oleaje. El acuerdo entre modelos es descriptivo, y la unidad original de windspeed y el sentido de las direcciones continúan sin ficha técnica.

Practica este guion hasta que puedas explicarlo sin memorizarlo palabra por palabra. Si una cifra se te olvida, conserva primero la lógica de la comparación.

## 11. Preguntas de defensa con respuestas breves

1. **¿Por qué cien nodos si solo tienes un punto espacial?** Porque cada nodo es un prototipo de condiciones distintas observadas a lo largo del tiempo; no es una ubicación.
2. **¿Qué es el BMU?** El prototipo SOM más cercano a un registro en el espacio de análisis.
3. **¿Por qué transformar direcciones con seno/coseno?** Para representar correctamente que 359° y 1° son cercanos.
4. **¿Por qué PCA?** Los períodos y otras variables presentan redundancia; PCA la resume sin eliminar una variable física arbitrariamente.
5. **¿Qué significa 96,40 %?** Varianza de las 12 dimensiones estandarizadas y ponderadas retenida en ocho componentes.
6. **¿Por qué 10×10?** Entre las tres mallas evaluadas tuvo menor QE y TE y ningún nodo vacío; no es un óptimo universal.
7. **¿Por qué un SOM global?** Para comparar la ocupación del mismo prototipo entre modelos y escenarios.
8. **¿Qué es un punto porcentual?** La resta directa de dos frecuencias expresadas en porcentaje; 1,434 % a 0,575 % da −0,859 pp.
9. **¿Por qué promediar por modelo?** Para que cada modelo aporte el mismo peso al ensamble, sin que diferencias de conteos lo dominen.
10. **¿Qué significa acuerdo 5/5?** Que cinco modelos coinciden en el signo del cambio; no que el cambio sea estadísticamente significativo.
11. **¿Qué muestra el nodo 71?** Aumento medio End–Historical de 0,508 pp con acuerdo 4/5; MIROC5 discrepa.
12. **¿Qué muestra el nodo 100?** Descenso medio de 0,859 pp con acuerdo 5/5; disminuyen tanto períodos/año como duración media.
13. **¿La pérdida del nodo 100 prueba que baja todo el oleaje alto?** No; baja la frecuencia de esa combinación multivariada concreta.
14. **¿Qué representa la U-Matrix?** Distancias entre prototipos vecinos en el espacio del SOM, no distancias espaciales.
15. **¿Qué representa la banda de las figuras mensuales?** El mínimo y máximo entre cinco modelos, no un intervalo de confianza.
16. **¿Puedo comparar el nodo 71 de 7×7 con el 71 de 10×10?** No: el 7×7 solo tiene 49 nodos, y los identificadores de mallas distintas no equivalen.
17. **¿Puedo decir que `windspeed` está en m/s?** No sin confirmar la ficha técnica. Se conserva su escala original.
18. **¿Puedo llamar «marejada» a un nodo?** No automáticamente; primero hay que definir y comprobar un criterio físico de extremos.

## 12. Autoevaluación rápida

Responde sin mirar la guía: (a) ¿Qué cambia entre escenarios si el SOM global es fijo? (b) ¿Por qué 5/5 no es significancia? (c) ¿Qué diferencia hay entre frecuencia y persistencia? (d) ¿Qué prueba el ejemplo del nodo 100 y qué no prueba? (e) ¿Por qué no sumas las diferencias mensuales para obtener la anual? (f) ¿Qué conclusión puedes defender aunque nunca aparezca la ficha de `windspeed`?

**Respuestas de control:** (a) La ocupación o frecuencia de los prototipos. (b) Es concordancia de signo entre modelos que pueden estar relacionados; falta un análisis inferencial. (c) Porcentaje de registros frente a duración de secuencias consecutivas. (d) Baja la ocupación de ese estado y, en End, bajan sus períodos/año y duración media; no prueba que baje todo el oleaje. (e) Cada mes tiene su propio denominador. (f) La redistribución descriptiva de frecuencias de estados SOM bajo las simulaciones estudiadas, manteniendo explícita la limitación de metadatos.

## 13. Orden recomendado para estudiar

1. **Sesión 1:** explica con tus palabras qué es un nodo, BMU y prototipo. Usa el mapa de Hm0 y la U-Matrix del informe.
2. **Sesión 2:** reconstruye el flujo datos → PCA → SOM y justifica el 10×10 con QE/TE.
3. **Sesión 3:** calcula a mano el cambio del nodo 100 y explica el acuerdo 5/5 y la discrepancia del nodo 71.
4. **Sesión 4:** explica frecuencia, períodos/año y persistencia con el nodo 100.
5. **Sesión 5:** interpreta una figura anual y una mensual, y ensaya los límites sin leer.

El objetivo no es recitar todas las cifras. Es poder señalar una figura, decir qué representa cada eje o color, de qué datos proviene y qué conclusión permite —y cuál no.
