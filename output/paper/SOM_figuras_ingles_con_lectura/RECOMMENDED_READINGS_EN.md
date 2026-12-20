# English figure captions and readings

Each caption is followed directly by its italicized reading, without a reading heading, in the PNG plates. The combined PDF contains one figure per page.

## Figure 2: 02_correlation

**Caption:** Pearson correlation among scalar wave and wind variables.

**Reading:** Several wave-period variables are strongly associated, notably Tz, Tm01, and Tm10. This motivated PCA as a way to reduce redundancy. Correlation does not establish causation.

## Figure 3: 03_weighted_pca

**Caption:** Cumulative variance explained in the 12-dimensional standardized and weighted space; eight principal components are retained.

**Reading:** The eight components explain 96.40% of variance in the preprocessed space. This is not a percentage of each physical variable or of future climate variability.

## Figure 4: 04_grid_validation

**Caption:** Quantization error (QE) and topographic error (TE) for the 5×5, 7×7, and 10×10 grids in the same PCA space.

**Reading:** The 10×10 grid has the lowest QE and TE among these three tested grids, with no empty nodes. This supports its selection among the candidates; it does not establish a universal optimum.

## Figure 5: 05_prototype_hm0

**Caption:** Reconstructed significant wave height for each prototype in the global 10×10 SOM.

**Reading:** A cell is a multivariate state, not a location at sea. Its Hm0 value is a fixed prototype property; climate scenarios change how often that state is occupied, not the prototype itself.

## Figure 6: 06_u_matrix

**Caption:** Mean distance between each SOM prototype and its neighboring prototypes in the 10×10 grid.

**Reading:** Contrasts show where states are more or less similar in PCA space. The scale is not a geographic distance.

## Figure 7: 07_mid_change

**Caption:** Equal-weight mean of five model-specific changes in node frequency: Mid RCP8.5 minus Historical, in percentage points.

**Reading:** Historical frequency is subtracted from Mid within each model and node before averaging the five changes. For example, node 5 increases by +0.356 pp and node 100 decreases by −0.351 pp in the mean. Colors describe redistribution of states, not a uniform change in wave height.

## Figure 8: 08_end_change

**Caption:** Equal-weight mean of five model-specific changes in node frequency: End RCP8.5 minus Historical, in percentage points.

**Reading:** Node 71 increases by +0.508 pp and node 100 decreases by −0.859 pp in the mean. Higher node frequency means that state is observed more often; it does not mean its prototype has intensified. The Mid and End maps use a common color scale.

## Figure 9: 09_end_sign_agreement

**Caption:** Number of models (out of five) whose End RCP8.5 minus Historical change shares the sign of the five-model mean change.

**Reading:** Color counts agreement in direction, not change magnitude. At node 100, all five models show a decrease; the End mean-change map gives the direction and size of the change. Five-of-five agreement is not a statistical significance test.

## Figure 10: 10_persistence

**Caption:** Changes in record frequency, number of periods per year, and mean period duration for three selected nodes; diamonds: five-model means; segments: model minimum–maximum ranges.

**Reading:** A period consists of consecutive 3-hour records assigned to the same node. Frequency can change through the number of periods, their duration, or both. Ranges are not confidence intervals; persistence and intensity are distinct quantities.

## Figure 11: 11_annual_variation

**Caption:** Annual frequency of nodes 5, 71, and 100 within each 20-year window. Thin lines show individual models; the thick line shows the annual five-model mean.

**Reading:** Each column covers different calendar years. Compare levels and variability across windows; the lines do not form a continuous time series across 2004, 2026, and 2081.

## Figure 12: 12_monthly_cycle

**Caption:** Monthly frequency of nodes 5, 71, and 100. The line shows the five-model mean and the band the model minimum–maximum range.

**Reading:** Node frequency uses valid records from the relevant month and scenario as its denominator. The band describes model spread, not a confidence interval.

## Additional figure (not in the current Overleaf report): S1_mid_sign_agreement_additional

**Caption:** Number of models (out of five) whose Mid RCP8.5 minus Historical change shares the sign of the five-model mean change.

**Reading:** Node 5 increases by +0.356 pp and node 100 decreases by −0.351 pp, both with five-of-five agreement. The agreement map alone does not show those signs or magnitudes: read it alongside the Mid mean-change map. Historical is the baseline, so a Historical agreement map is undefined without another comparison window.
