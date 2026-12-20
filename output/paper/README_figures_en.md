# English SOM figures for paper review

The figures in `data/processed/som/37/figures_en/` show climate-model and scenario results for the three **previously trained global SOM grids** (5×5, 7×7, 10×10). Code 37 reconstructs PCA scores from the fixed code-28 transform, assigns each valid record to the best-matching unit (BMU) using code-29 weights, and calculates frequencies and future-minus-historical differences. It does **not** retrain PCA or SOM.

Each grid has 15 separate frequency maps (five models × three scenarios), 10 model-specific change maps (five models × two future horizons), two five-model mean-change maps, and six sign-agreement maps. All maps in a given grid share a frequency scale across the 15 frequency panels and a change scale across the 10 model-specific change panels. Node numbers are **specific to a grid**: node 5 of a 5×5 SOM is not the same physical prototype as node 5 of a 10×10 SOM.

## How to read the sign-agreement map

The title **“End RCP8.5 minus Historical”** denotes a difference between two time windows, not the End scenario alone. For each model and node, calculate

`change (percentage points) = node frequency in End RCP8.5 − node frequency in Historical`.

The five-model mean change is the arithmetic mean of the five individual changes. The `agreement_mean_sign` figure counts how many of the five models have the same sign as that mean. For example, a value of **5** on a red (positive-change) node of the mean-change map means all five models show an increase for that node; a value of **3** means three show an increase and the other two do not. On a blue (negative-change) node, the agreement count refers to decreases. Read the mean-change and agreement maps together: agreement alone does not show direction or magnitude. A 5/5 sign agreement is **not a statistical significance test**, and the climate models are not assumed to be independent samples.

The corresponding **“Mid RCP8.5 minus Historical”** maps use the same calculation with the mid-century window. A standalone Historical sign-agreement map is undefined because there is no difference to sign. Historical is the baseline shown in the model-specific frequency maps.

## Ready-to-use English captions

- **Model–scenario frequency map:** Frequency of 3-hourly records assigned to each node of the global {grid} SOM for {model} under {scenario}. Percentages use all valid records from that model and scenario as the denominator. Labels identify SOM nodes, not spatial locations.
- **Model-specific change map:** Change in node frequency for {model}, {future} minus Historical, in percentage points. Positive values indicate increased occupancy of the same SOM state in the future window; negative values indicate decreased occupancy.
- **Five-model mean change:** Arithmetic mean of the five model-specific changes in node frequency for {future} minus Historical. Models receive equal weight. This map describes redistribution of SOM-state occupancy, not a uniform change in wave intensity.
- **Sign agreement:** Number of climate models (out of five) whose node-frequency change has the same sign as the five-model mean change for {future} minus Historical. The count indicates directional consistency; it is neither change magnitude nor statistical significance.

## Reproducibility

Run `codigos/37_figuras_ingles_mallas_SOM.py` with the project Python. Inputs: the definitive source CSV, code-28 preprocessing/PCA arrays, and code-29 trained weights. The script verifies BMU occupancy against code 29 for all three grids and verifies all 10×10 frequencies, changes, ensemble values, and agreement counts against code 33. The files in `data/processed/som/37/` are new outputs; the products from codes 27–36 remain unchanged. SHA-256 input hashes and counts are recorded in `37_traceability.json`.
