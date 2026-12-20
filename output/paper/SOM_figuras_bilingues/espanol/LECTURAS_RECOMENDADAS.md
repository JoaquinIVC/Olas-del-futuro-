# Figuras en español: pies y lecturas recomendadas

Las figuras 01–11 corresponden a las 11 imágenes referenciadas en la copia local del informe de Overleaf del 2 de octubre de 2026. La 12 es nueva. Los nombres de archivo son **exactamente los que usa el informe**, para facilitar el cambio de carpeta de imágenes.

## 01 · Correlación entre variables escalares

Archivo: `som_correlacion_variables.png`  
**Pie sugerido:** Correlación de Pearson entre variables escalares de oleaje y viento.  
**Lectura:** Los períodos del oleaje presentan asociaciones altas, especialmente Tz, Tm01 y Tm10. Esto motivó el PCA para reducir redundancia. La correlación no implica causalidad.

## 02 · Varianza acumulada del PCA ponderado

Archivo: `som_pca_ponderado_varianza.png`  
**Pie sugerido:** Varianza explicada acumulada en el espacio estandarizado y ponderado de 12 dimensiones; se retienen ocho componentes.  
**Lectura:** Las ocho componentes explican el 96,40 % de la varianza **del espacio preprocesado**, no directamente el 96,40 % de cada variable física ni de la variabilidad climática futura.

## 03 · Validación de mallas

Archivo: `som_validacion_mallas.png`  
**Pie sugerido:** Errores de cuantización (QE) y topográfico (TE) para las mallas 5×5, 7×7 y 10×10 en el mismo espacio PCA.  
**Lectura:** La malla 10×10 obtiene los menores QE y TE entre las tres evaluadas y no tiene nodos vacíos. Esto justifica su selección dentro de estas alternativas; no demuestra un óptimo universal.

## 04 · Hm0 de los prototipos

Archivo: `32_mapa_nodos_Hm0.png`  
**Pie sugerido:** Altura significativa de ola reconstruida para cada prototipo del SOM global 10×10.  
**Lectura:** Cada celda representa un estado multivariado, no un lugar en el mar. El Hm0 mostrado es una propiedad del prototipo y permanece fijo al comparar escenarios; lo que cambia entre escenarios es la frecuencia con que se ocupa el nodo.

## 05 · U-Matrix

Archivo: `32_U_Matrix_SOM.png`  
**Pie sugerido:** Distancia media entre cada prototipo y sus vecinos en la malla SOM 10×10.  
**Lectura:** Los contrastes indican zonas de mayor o menor semejanza entre estados en el espacio PCA. La distancia de la barra no es una distancia geográfica.

## 06 · Cambio de frecuencia Mid menos Historical

Archivo: `avance_cambio_Mid.pdf`  
**Pie sugerido:** Media de cinco cambios por modelo en la frecuencia de cada nodo: Mid RCP8.5 menos Historical, en puntos porcentuales.  
**Lectura:** Se resta, **para cada modelo y nodo**, la frecuencia Historical a la de Mid; después se promedian los cinco cambios con igual peso. Por ejemplo, el nodo 5 aumenta +0,356 pp y el 100 disminuye −0,351 pp en la media. Los colores describen redistribución de estados, no un cambio uniforme en la altura de ola.

## 07 · Cambio de frecuencia End menos Historical

Archivo: `avance_cambio_End.pdf`  
**Pie sugerido:** Media de cinco cambios por modelo en la frecuencia de cada nodo: End RCP8.5 menos Historical, en puntos porcentuales.  
**Lectura:** El nodo 71 aumenta +0,508 pp y el 100 disminuye −0,859 pp en la media. Un aumento de frecuencia indica que el estado se observa más veces, no que su prototipo se haya intensificado. La escala de color es común con la figura 06.

## 08 · Acuerdo de signo para End menos Historical

Archivo: `avance_acuerdo_End.pdf`  
**Pie sugerido:** Número de modelos (de cinco) cuyo cambio End RCP8.5 menos Historical comparte el signo del cambio medio.  
**Lectura:** El color cuenta coincidencias de **dirección**, no magnitud. Por ejemplo, en el nodo 100 los cinco modelos muestran una disminución; se necesita la figura 07 para ver la dirección y el tamaño del cambio. Un acuerdo 5/5 no es una prueba de significancia estadística.

## 09 · Frecuencia y persistencia

Archivo: `avance_persistencia.pdf`  
**Pie sugerido:** Cambios de frecuencia, número de períodos por año y duración media en tres nodos seleccionados; rombos: media de cinco modelos; segmentos: mínimo y máximo entre modelos.  
**Lectura:** Un período reúne registros consecutivos de 3 horas asignados al mismo nodo. Los cambios de frecuencia pueden relacionarse con el número de períodos, su duración o ambos. Los segmentos no son intervalos de confianza; persistencia e intensidad son conceptos distintos.

## 10 · Variación anual

Archivo: `36_variacion_anual_nodos_5_71_100.png`  
**Pie sugerido:** Frecuencia anual de los nodos 5, 71 y 100 en tres ventanas de 20 años; líneas tenues: modelos; línea gruesa: media anual de cinco modelos.  
**Lectura:** Cada columna corresponde a años calendario distintos. Se comparan niveles y variabilidad de las tres ventanas; las líneas no forman una serie continua entre 2004, 2026 y 2081.

## 11 · Ciclo mensual

Archivo: `36_ciclo_mensual_nodos_5_71_100.png`  
**Pie sugerido:** Frecuencia mensual de los nodos 5, 71 y 100; línea: media de cinco modelos; banda: rango mínimo–máximo entre modelos.  
**Lectura:** La frecuencia de cada nodo usa los registros válidos del mes y escenario como denominador. La banda representa dispersión descriptiva entre modelos, no un intervalo de confianza.

## 12 · Acuerdo de signo para Mid menos Historical (figura nueva)

Archivo: `avance_acuerdo_Mid.pdf`  
**Pie sugerido:** Número de modelos (de cinco) cuyo cambio Mid RCP8.5 menos Historical comparte el signo del cambio medio.  
**Lectura:** El nodo 5 aumenta +0,356 pp y el 100 disminuye −0,351 pp, ambos con acuerdo 5/5. El mapa de acuerdo no muestra esos signos ni magnitudes por sí solo: debe leerse junto a la figura 06. Historical es la referencia; no existe un «acuerdo de Historical» sin definir otra ventana de comparación.
