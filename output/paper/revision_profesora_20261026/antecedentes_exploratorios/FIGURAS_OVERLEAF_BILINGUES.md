# Figuras que aparecen en el informe de Overleaf

Inventario de las **11 figuras referenciadas** por `main.tex`, `avances_20260926.tex` y `avances_20261002.tex` en la copia local del proyecto. Las versiones inglesas están en `output/paper/report_figures_en/`. Este documento propone pies breves para el informe en español y para el artículo en inglés. No se han sustituido aún los archivos del proyecto Overleaf en línea.

| Figura actual en Overleaf | Versión inglesa preparada | Fuente |
|---|---|---|
| `som_correlacion_variables.png` | `som_correlation_variables.png` | Código 25 |
| `som_pca_ponderado_varianza.png` | `som_weighted_pca_variance.png` | Código 27 |
| `som_validacion_mallas.png` | `som_grid_validation.png` | Código 29 |
| `32_mapa_nodos_Hm0.png` | `32_mapa_nodos_Hm0_en.png` | Códigos 29–30 |
| `32_U_Matrix_SOM.png` | `32_U_Matrix_SOM_en.png` | Código 29 |
| `avance_cambio_Mid.pdf` | `mean_change_Mid_minus_Historical.pdf` | Códigos 33/37 |
| `avance_cambio_End.pdf` | `mean_change_End_minus_Historical.pdf` | Códigos 33/37 |
| `avance_acuerdo_End.pdf` | `sign_agreement_End_minus_Historical.pdf` | Códigos 33/37 |
| `avance_persistencia.pdf` | `persistence_changes_selected_nodes.pdf` | Código 35 |
| `36_variacion_anual_nodos_5_71_100.png` | `annual_frequency_nodes_5_71_100.png` | Códigos 31/36 |
| `36_ciclo_mensual_nodos_5_71_100.png` | `monthly_frequency_nodes_5_71_100.png` | Código 36 |

Se preparó además `sign_agreement_Mid_minus_Historical.pdf`, que responde a la petición de mostrar el acuerdo para el otro horizonte futuro, pero **no formaba parte de las 11 figuras originales**.

## Pies de figura y lectura recomendada

**1. Correlación entre variables escalares**  
ES: Correlación de Pearson entre las variables escalares de oleaje y viento. La alta asociación entre varios períodos motivó el uso de PCA; el mapa no evalúa relaciones causales.  
EN: Pearson correlation among scalar wave and wind variables. The strong association among several period variables motivated PCA; the map does not assess causal relationships.

**2. PCA ponderado**  
ES: Varianza explicada acumulada del PCA aplicado a las 12 dimensiones estandarizadas y ponderadas. Se retuvieron ocho componentes, que explican el 96,40 % de la varianza de ese espacio preprocesado.  
EN: Cumulative variance explained by PCA in the 12-dimensional standardized and weighted space. Eight components were retained, accounting for 96.40% of variance in that preprocessed space.

**3. Comparación de mallas**  
ES: Error de cuantización (QE) y error topográfico (TE) de las mallas 5×5, 7×7 y 10×10, evaluadas en el mismo espacio de ocho componentes PCA. La malla 10×10 presentó los menores valores entre estas tres alternativas; no se afirma un óptimo universal.  
EN: Quantization error (QE) and topographic error (TE) for the 5×5, 7×7, and 10×10 grids in the same eight-component PCA space. The 10×10 grid had the lowest values among these three candidates; this does not establish a universal optimum.

**4. Hm0 de los prototipos**  
ES: Altura significativa de ola reconstruida para cada prototipo del SOM global 10×10. Cada celda es un estado multivariado, no una ubicación geográfica. Los números indican el nodo y su valor Hm0 en metros.  
EN: Reconstructed significant wave height of each prototype in the global 10×10 SOM. Each cell is a multivariate state, not a geographic location. Labels show the node ID and its Hm0 value in metres.

**5. U-Matrix**  
ES: Distancia media de cada prototipo a sus vecinos en la malla 10×10, calculada en el espacio PCA usado por el SOM. Los contrastes ayudan a reconocer la estructura entre estados; no representan distancias físicas en el mar.  
EN: Mean distance from each prototype to its neighbors in the 10×10 grid, calculated in the PCA space used by the SOM. Contrasts reveal structure among states; they are not geographic distances at sea.

**6–7. Cambio medio de frecuencia (Mid y End)**  
ES: Media de los cambios de frecuencia de los cinco modelos para cada nodo, expresada en puntos porcentuales. Cada cambio es la frecuencia del escenario futuro **menos** la frecuencia Historical del mismo modelo y nodo. Los colores representan redistribución de ocupación de estados, no un aumento o descenso uniforme de Hm0.  
EN: Five-model mean change in node frequency, in percentage points. Each model-specific change is the future-scenario frequency **minus** the Historical frequency of the same model and node. Colors represent redistribution of state occupancy, not a uniform increase or decrease in Hm0.

**8. Acuerdo de signo (End; nuevo equivalente Mid)**  
ES: Número de modelos, de un total de cinco, cuyo cambio de frecuencia tiene el mismo signo que la media multimodelo para **End − Historical** (o **Mid − Historical** en la figura nueva). El mapa debe leerse junto al cambio medio, que muestra dirección y magnitud. El acuerdo de signo no es una prueba de significancia estadística.  
EN: Number of models, out of five, whose node-frequency change has the same sign as the five-model mean for **End minus Historical** (or **Mid minus Historical** in the new figure). Read this map alongside the mean-change map, which gives direction and magnitude. Sign agreement is not a statistical significance test.

**9. Frecuencia y persistencia de nodos seleccionados**  
ES: Cambios para tres nodos seleccionados en frecuencia de registros, número de períodos por año y duración media. Los rombos son medias de cinco modelos; los segmentos muestran el mínimo y máximo entre modelos, no intervalos de confianza. Persistencia e intensidad del oleaje son conceptos distintos.  
EN: Changes for three selected nodes in record frequency, number of periods per year, and mean period duration. Diamonds show five-model means; segments show the model minimum and maximum, not confidence intervals. Persistence and wave intensity are distinct quantities.

**10. Variación anual**  
ES: Frecuencia anual de los nodos 5, 71 y 100 en cada ventana de 20 años. Las líneas delgadas representan modelos individuales y la gruesa, su media anual. Las tres ventanas usan años calendario diferentes y no forman una serie continua.  
EN: Annual frequency of nodes 5, 71, and 100 within each 20-year window. Thin lines show individual models and the thick line their annual mean. The windows cover different calendar years and do not form a continuous time series.

**11. Ciclo mensual**  
ES: Frecuencia mensual de los nodos 5, 71 y 100. La línea es la media de cinco modelos y la banda muestra su rango mínimo–máximo; la banda es descriptiva y no un intervalo de confianza.  
EN: Monthly frequency of nodes 5, 71, and 100. The line shows the five-model mean and the band the model minimum–maximum range; the band is descriptive, not a confidence interval.

## Acuerdo para los tres escenarios

Historical es la referencia. Por eso hay mapas de frecuencia para **Historical, Mid y End**, pero un mapa de **cambio/acuerdo** solo tiene sentido al especificar una comparación: **Mid − Historical** o **End − Historical**. Un mapa de «acuerdo de Historical» no está definido sin elegir un segundo período.
