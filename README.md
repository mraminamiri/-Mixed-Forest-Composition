# When Wildfire Models Leave Home

**Geographic transferability, calibration, and explanation stability in Mediterranean wildfire danger forecasting**

This repository contains a reproducible research workflow for testing whether wildfire danger models that perform well over future time periods remain reliable when transferred to geographic regions excluded from historical training.

> **Status:** preliminary research / work in progress. The repository reports the current experimental evidence and explicitly separates established results from remaining robustness checks.

## Research question

**Does good temporal performance imply reliable geographic generalisation?**

The study compares two conditions on the *same* 2021–2022 test samples for each geographic zone:

- **Seen geography:** historical observations from the target zone are available during model development.
- **Unseen geography:** the target zone is completely removed from historical training and validation data.

The main goal is not merely to maximise predictive performance, but to test whether discrimination, decision performance, calibration, and model explanations remain stable when a model leaves the geography on which it was developed.

## Data and sample construction

The experiments use the open **Mesogeos** wildfire benchmark data. The raw positive and negative CSV files are **not redistributed in this repository**.

- Data source: <https://zenodo.org/records/17201754>
- Mesogeos repository: <https://github.com/Orion-AI-Lab/mesogeos>
- Benchmark paper: <https://openreview.net/forum?id=VH1vxapUTs>

Each predictive sample is represented as a **30-day sequence**. After reconstructing the 30-day blocks, the dataset contains:

- **17,408 fire samples**
- **35,406 no-fire samples**
- **52,814 total samples**

To reduce leakage risk, outcome-related fields such as `burned_areas`, `ignition_points`, and `burned_area_has` are excluded from predictors. Coordinates are used for spatial partitioning only.

## Feature representation

Twelve dynamic environmental variables are summarised over the 30-day window using:

- 30-day mean, standard deviation, minimum, and maximum
- latest-day value
- recent 7-day mean
- recent 7-day change

These are combined with static landscape variables to create an interpretable tabular representation of the 30-day sequences (**96 predictors** in the current workflow).

## Temporal design

- **Training:** years up to 2019
- **Validation:** 2020
- **Test:** 2021–2022

Decision thresholds are selected using validation data only and are then applied unchanged to test data.

## Geographic transfer experiment

The study area is partitioned into five geographic holdout zones using spatial K-means clustering. For each zone, the same future test observations are evaluated under Seen and Unseen geography conditions.

### XGBoost transfer penalty

Across all five zones, both PR-AUC and F1 decrease when the target geography is excluded from model development.

| Metric | Mean Unseen − Seen |
|---|---:|
| PR-AUC | **−0.0922** |
| F1 | **−0.0888** |

The transfer penalty is not confined to a single zone.

![XGBoost geographic transfer penalty](figures/xgb_transfer_penalty.png)

## Calibration under geographic transfer

Calibration deteriorates in **all five** held-out zones:

| Metric | Mean Unseen − Seen |
|---|---:|
| Brier score | **+0.0516** |
| Adaptive ECE | **+0.0947** |

The direction of calibration bias is region-dependent. For example, Zone 1 shows substantial underprediction in the Unseen condition, while Zone 4 shows overprediction.

![Calibration deterioration](figures/calibration_deterioration.png)

**Important calibration caveat:** the Mesogeos benchmark uses a constructed fire/no-fire sample distribution. Calibration metrics therefore describe reliability under the benchmark sampling distribution and should not be interpreted directly as calibrated real-world wildfire incidence probabilities.

## Explanation stability

SHAP analyses show that broad environmental-driver rankings remain surprisingly stable despite geographic transfer failures:

- Driver-level Spearman rank correlation: **0.935–0.973** across zones
- Feature-level Spearman rank correlation: **0.797–0.921**

This suggests that **apparently stable global feature importance does not guarantee reliable geographic transfer**.

Model-derived SHAP zero-crossing points are less stable in some regions. Examples include:

- Zone 1 `lst_day_mean7`: approximately **303.95 K → 308.68 K**
- Zone 0 `ndvi_max30`: approximately **0.452 → 0.603**
- Zone 0 `rh_last`: approximately **0.289 → 0.365**

These are **model-derived explanatory transition points**, not physical wildfire thresholds and not causal effects.

## Distribution shift diagnostics

Train-to-target Wasserstein analyses show that the magnitude of covariate shift alone does not explain transfer failure. For example, Zone 2 has the largest mean driver shift but only a small PR-AUC penalty, whereas Zone 3 has lower average shift but a much larger PR-AUC decrease.

Class-conditional analyses further indicate that the distributions of environmental drivers among fire cases can change substantially between source and target regions.

The current interpretation is therefore more nuanced than “larger covariate shift causes larger performance loss.”

## Robustness across model families

The geographic transfer penalty is also observed with CatBoost and Logistic Regression.

| Model | Mean Δ PR-AUC | Mean Δ F1 |
|---|---:|---:|
| XGBoost | **−0.0922** | **−0.0888** |
| CatBoost | **−0.0917** | **−0.0588** |
| Logistic Regression | **−0.0458** | **−0.0896** |

PR-AUC decreases in every held-out zone for both additional model families.

![Robustness across model families](figures/model_family_robustness.png)

## Current interpretation

The current evidence supports the following preliminary conclusion:

> **Good temporal performance does not guarantee geographic transferability. Wildfire danger models can retain broadly similar global explanation patterns while suffering meaningful losses in discrimination, decision performance, and calibration when applied to unseen regions.**

The experiments diagnose **zero-shot geographic generalisation**. They do **not** yet perform target-domain fine-tuning or transfer learning.

## Remaining robustness checks

Before treating the study as publication-ready, the main remaining checks are:

1. **Training-size-matched control** to separate the effect of removing a geography from the effect of reducing the number of training observations.
2. **Spatial-partition sensitivity** to test whether conclusions remain stable under alternative geographic partitions.

These checks are intentionally identified as pending rather than presented as completed results.

## Repository structure

```text
wildfire-geographic-transfer/
├── README.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── notebooks/
│   └── wildfire_geographic_transfer.ipynb
├── results/
│   ├── calibration_deltas.csv
│   ├── calibration_results.csv
│   ├── fire_weighted_shift.csv
│   ├── model_family_robustness.csv
│   ├── shap_stability.csv
│   ├── shap_transition_points.csv
│   ├── train_to_target_shift_summary.csv
│   ├── xgb_transfer_deltas.csv
│   └── xgb_transfer_results.csv
├── figures/
│   ├── calibration_deterioration.png
│   ├── model_family_robustness.png
│   └── xgb_transfer_penalty.png
└── docs/
    └── preliminary_research_brief.pdf
```

## Reproducing the notebook

1. Download `positives.csv` and `negatives.csv` from the official Mesogeos data source.
2. In Google Colab, place them at:

```text
/content/positives.csv
/content/negatives.csv
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Run `notebooks/wildfire_geographic_transfer.ipynb` from top to bottom.

The uploaded executed notebook was checked after a full run and contains no recorded execution errors in its completed code cells.

## Responsible interpretation

- SHAP values are model attributions, not causal effects.
- SHAP zero crossings are model-derived transition points, not physical wildfire thresholds.
- Geographic K-means zones are geographic clusters, not guaranteed mathematically contiguous administrative or ecological regions.
- Train-to-target distribution comparisons combine spatial and temporal differences unless explicitly controlled otherwise.
- Benchmark calibration should not be interpreted as absolute operational wildfire probability without accounting for sampling prevalence.
