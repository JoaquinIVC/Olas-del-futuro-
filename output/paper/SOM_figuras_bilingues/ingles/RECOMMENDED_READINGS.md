# English figures: suggested captions and readings

Figures 01–11 match the 11 images referenced in the local Overleaf report as of 2 October 2026. Figure 12 is new. The filenames **match the existing Overleaf references** so switching the figure directory requires no individual `\includegraphics` edits.

## 01 · Correlation among scalar variables

File: `som_correlacion_variables.png`  
**Suggested caption:** Pearson correlation among scalar wave and wind variables.  
**Reading:** Several wave-period variables are strongly associated, notably Tz, Tm01, and Tm10. This motivated PCA as a way to reduce redundancy. Correlation does not establish causation.

## 02 · Weighted PCA cumulative variance

File: `som_pca_ponderado_varianza.png`  
**Suggested caption:** Cumulative variance explained in the 12-dimensional standardized and weighted space; eight principal components are retained.  
**Reading:** The eight components explain 96.40% of variance **in the preprocessed space**. This is not a percentage of each physical variable or of future climate variability.

## 03 · SOM grid validation

File: `som_validacion_mallas.png`  
**Suggested caption:** Quantization error (QE) and topographic error (TE) for the 5×5, 7×7, and 10×10 grids in the same PCA space.  
**Reading:** The 10×10 grid has the lowest QE and TE among these three tested grids, with no empty nodes. This supports its selection among the candidates; it does not establish a universal optimum.

## 04 · Prototype Hm0

File: `32_mapa_nodos_Hm0.png`  
**Suggested caption:** Reconstructed significant wave height for each prototype in the global 10×10 SOM.  
**Reading:** A cell is a multivariate state, not a location at sea. Its Hm0 value is a fixed prototype property; climate scenarios change how often that state is occupied, not the prototype itself.

## 05 · U-Matrix

File: `32_U_Matrix_SOM.png`  
**Suggested caption:** Mean distance between each SOM prototype and its neighboring prototypes in the 10×10 grid.  
**Reading:** Contrasts show where states are more or less similar in PCA space. The scale is not a geographic distance.

## 06 · Mid minus Historical frequency change

File: `avance_cambio_Mid.pdf`  
**Suggested caption:** Equal-weight mean of five model-specific changes in node frequency: Mid RCP8.5 minus Historical, in percentage points.  
**Reading:** Historical frequency is subtracted from Mid **within each model and node** before averaging the five changes. For example, node 5 increases by +0.356 pp and node 100 decreases by −0.351 pp in the mean. Colors describe redistribution of states, not a uniform change in wave height.

## 07 · End minus Historical frequency change

File: `avance_cambio_End.pdf`  
**Suggested caption:** Equal-weight mean of five model-specific changes in node frequency: End RCP8.5 minus Historical, in percentage points.  
**Reading:** Node 71 increases by +0.508 pp and node 100 decreases by −0.859 pp in the mean. Higher node frequency means that state is observed more often; it does not mean its prototype has intensified. Figures 06 and 07 use a common color scale.

## 08 · Sign agreement for End minus Historical

File: `avance_acuerdo_End.pdf`  
**Suggested caption:** Number of models (out of five) whose End RCP8.5 minus Historical change shares the sign of the five-model mean change.  
**Reading:** Color counts agreement in **direction**, not change magnitude. At node 100, all five models show a decrease; figure 07 supplies the direction and size of the mean change. Five-of-five agreement is not a statistical significance test.

## 09 · Frequency and persistence

File: `avance_persistencia.pdf`  
**Suggested caption:** Changes in record frequency, number of periods per year, and mean period duration for three selected nodes; diamonds: five-model means; segments: model minimum–maximum ranges.  
**Reading:** A period consists of consecutive 3-hour records assigned to the same node. Frequency can change through the number of periods, their duration, or both. Ranges are not confidence intervals; persistence and intensity are distinct quantities.

## 10 · Annual variation

File: `36_variacion_anual_nodos_5_71_100.png`  
**Suggested caption:** Annual frequency of nodes 5, 71, and 100 in three 20-year windows; thin lines: models; thick line: annual five-model mean.  
**Reading:** Each column covers different calendar years. Compare levels and variability across windows; the lines do not form a continuous time series across 2004, 2026, and 2081.

## 11 · Monthly cycle

File: `36_ciclo_mensual_nodos_5_71_100.png`  
**Suggested caption:** Monthly frequency of nodes 5, 71, and 100; line: five-model mean; band: model minimum–maximum range.  
**Reading:** Node frequency uses valid records from the relevant month and scenario as its denominator. The band describes model spread, not a confidence interval.

## 12 · Sign agreement for Mid minus Historical (new figure)

File: `avance_acuerdo_Mid.pdf`  
**Suggested caption:** Number of models (out of five) whose Mid RCP8.5 minus Historical change shares the sign of the five-model mean change.  
**Reading:** Node 5 increases by +0.356 pp and node 100 decreases by −0.351 pp, both with five-of-five agreement. The agreement map alone does not show those signs or magnitudes: read it alongside figure 06. Historical is the baseline, so “Historical agreement” is undefined without another comparison window.
