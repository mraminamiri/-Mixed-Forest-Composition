# When Wildfire Models Leave Home

**Geographic transferability, calibration, and explanation stability in Mediterranean wildfire danger forecasting**

This repository contains a preliminary research workflow for testing whether wildfire danger models that perform well on future time periods remain reliable when evaluated in geographic regions excluded from model fitting and threshold selection.

> **Status:** preliminary research / work in progress. The repository reports completed experiments separately from robustness checks that are still pending. No claim of publication-ready novelty is made here.

## Research question

**Does good temporal performance imply reliable geographic generalisation?**

For each geographic holdout zone, the study compares two conditions on the **same 2021-2022 target-zone test samples**:

- **Seen geography:** historical target-zone observations are available during model development.
- **Unseen geography:** target-zone observations are excluded from both training and validation/threshold selection.

The goal is to examine four distinct aspects of transfer: discrimination, threshold-based decision performance, benchmark-sample calibration, and explanation stability.

## Data provenance and sample construction

The experiments use the **2025 Zenodo release _A dataset for time-series wildfire danger forecasting_**. The Zenodo record points to the Mesogeos resources and provides the `positives.csv` and `negatives.csv` files used here.

- Dataset DOI: <https://doi.org/10.5281/zenodo.17201754>
- Zenodo record: <https://zenodo.org/records/17201754>
- Mesogeos paper (NeurIPS 2023 Datasets and Benchmarks): <https://openreview.net/forum?id=VH1vxapUTs>
- Mesogeos repository: <https://github.com/Orion-AI-Lab/mesogeos>
- Associated uncertainty-aware wildfire forecasting study: <https://arxiv.org/abs/2509.25017>

The official loader slices each sample as **30 consecutive rows** and uses the first row for static variables. This repository follows that 30-row structure. After reconstruction, the released CSVs contain:

- **17,408 fire samples**
- **35,406 no-fire samples**
- **52,814 total samples**

### Important sampling note

This workflow uses **all positive and negative sequences in the released CSV files**. It does not re-run the Mesogeos loader's default 2:1 negative subsampling step (`neg_pos_ratio=2`). Therefore, the class prevalence and reported metrics belong to the released-sample distribution used here and should not be treated as numerically identical to results produced by every official loader configuration.

To reduce leakage risk, outcome-related fields such as `burned_areas`, `ignition_points`, and `burned_area_has` are excluded from predictors. Coordinates are used only for constructing spatial evaluation zones.

## Feature representation

The 12 dynamic and 12 static variables follow the Mesogeos fire-danger configuration used as the reference feature set for this workflow. Twelve dynamic environmental variables are summarised over the 30-day window using:

- 30-day mean, standard deviation, minimum, and maximum
- latest-day value
- recent 7-day mean
- recent change: last 7-day mean minus first 7-day mean

These 84 dynamic summaries are combined with 12 static landscape variables, producing **96 predictors**.

Available columns such as `aspect`, `curvature`, and `wind_direction` are intentionally not included in the current feature set.

## Temporal design

- **Training:** years through 2019
- **Validation:** 2020
- **Test:** 2021-2022

The sample year is defined by the final date of each 30-day sequence, matching the released loader's last-date logic. Decision thresholds are selected using validation data only and are then applied unchanged to test data.

### Temporal benchmark

Using the common XGBoost specification and the validation-selected threshold (`0.4469`), the global 2021-2022 temporal test produced:

| Metric | Test value |
|---|---:|
| ROC-AUC | **0.8860** |
| PR-AUC | **0.8070** |
| F1 | **0.7272** |
| Precision | **0.7435** |
| Recall | **0.7117** |
| Balanced accuracy | **0.7946** |
| Brier score | **0.1265** |

These values provide the temporal-performance reference for the subsequent geographic-transfer analysis.

## Geographic holdout design

Samples are first assigned to 2-degree x 2-degree spatial blocks. Block centroids are then grouped into five geographic clusters using weighted K-means, with block sample count as the weight.

K-means encourages geographic coherence but **does not guarantee mathematical contiguity, ecological homogeneity, or administrative boundaries**. The clusters are evaluation partitions, not natural wildfire regions.

The current partition was constructed from the full set of sample locations and sampling density; labels and predictor values were not used to fit K-means. Sensitivity to alternative partitions remains a required robustness check.

![Five geographic holdout zones](figures/geographic_holdout_zones.png)

## XGBoost geographic-transfer results

Across all five zones, PR-AUC and F1 are lower in the Unseen-geography condition than in the Seen-geography condition.

The values below are **unweighted means of the five per-zone differences (Unseen - Seen)**:

| Metric | Mean delta |
|---|---:|
| PR-AUC | **-0.0922** |
| F1 | **-0.0888** |

![XGBoost geographic transfer penalty](figures/xgb_transfer_penalty.png)

This is a descriptive transfer penalty. Because the Unseen model also has fewer training observations, a training-size-matched control is still required before attributing the full difference specifically to geographic exclusion.

## Calibration under geographic transfer

For XGBoost, Brier score and adaptive/equal-frequency ECE deteriorate in **all five** held-out zones.

The values below are **unweighted means of the five per-zone differences (Unseen - Seen)**:

| Metric | Mean delta |
|---|---:|
| Brier score | **+0.0516** |
| Adaptive ECE (10 quantile bins) | **+0.0947** |

The direction of calibration bias is region-dependent: Zone 1 shows substantial underprediction in the Unseen condition, whereas Zone 4 shows overprediction.

![Calibration deterioration](figures/calibration_deterioration.png)

**Calibration caveat:** the released data use a constructed fire/no-fire sampling distribution. Brier, log loss, ECE, and calibration bias therefore describe reliability under this study's released-sample distribution; they are not population-level wildfire incidence probabilities.

## Explanation stability

SHAP analyses compare Seen and Unseen models on the **same target-zone test observations**.

- Feature-level Spearman rank correlation: **0.797-0.921** across zones.
- Aggregated driver-level Spearman rank correlation: **0.935-0.973** across zones.

The driver-level aggregation sums mean absolute SHAP values across the engineered representations belonging to each driver. Because dynamic drivers have seven engineered representations while static drivers have one, this aggregation is used here specifically as a **Seen-vs-Unseen stability diagnostic under a fixed grouping**, not as an unbiased absolute ranking of dynamic versus static drivers.

Under that definition, broad aggregated driver rankings remain stable even where discrimination or calibration deteriorates. The cautious interpretation is:

> **Stable global attribution structure does not, by itself, demonstrate reliable geographic transfer.**

Selected model-derived SHAP zero-crossings also move in some zones, for example:

- Zone 1 `lst_day_mean7`: approximately **303.95 K -> 308.68 K**
- Zone 0 `ndvi_max30`: approximately **0.452 -> 0.603**
- Zone 0 `rh_last`: approximately **0.289 -> 0.365**

These are **exploratory model-derived zero-crossings**, not physical wildfire thresholds and not causal effects. Their sensitivity to binning/subsampling and uncertainty should be assessed before manuscript-level interpretation.

## Train-to-target distribution-shift diagnostics

The Wasserstein analysis compares **pre-2020 source data outside the target zone** with **2021-2022 target-zone data**. It therefore combines spatial and temporal differences and should not be described as a purely geographic covariate shift.

The overall magnitude of this train-to-target shift does not track transfer loss monotonically. For example, Zone 2 has the largest mean driver shift but a small PR-AUC penalty, whereas Zone 3 has a lower mean shift and a larger PR-AUC penalty.

Class-conditional and SHAP-weighted analyses are included as exploratory diagnostics. With only five geographic zones, these relationships are not treated as evidence of causality or as statistically established explanations of transfer failure.

## Robustness across model families

The same Seen/Unseen protocol was repeated with CatBoost and Logistic Regression.

The table reports **unweighted mean per-zone differences (Unseen - Seen)**:

| Model | Mean delta PR-AUC | Mean delta F1 |
|---|---:|---:|
| XGBoost | **-0.0922** | **-0.0888** |
| CatBoost | **-0.0917** | **-0.0588** |
| Logistic Regression | **-0.0458** | **-0.0896** |

PR-AUC decreases in every held-out zone for both additional model families.

![Robustness across model families](figures/model_family_robustness.png)

## Current interpretation

The current evidence supports the following **preliminary descriptive conclusion**:

> **Good temporal performance does not guarantee geographic transferability. In this evaluation, wildfire danger models retained broadly similar global attribution structure while showing meaningful losses in discrimination, threshold-based performance, and benchmark-sample calibration in target zones excluded from model development.**

The experiments diagnose **zero-shot geographic generalisation**. They do **not** perform target-domain fine-tuning, transfer learning, or domain adaptation.

## Positioning relative to related work

Geographic robustness in wildfire modelling is **not an unexplored topic**, so this repository deliberately avoids a novelty claim before a systematic literature review. Relevant recent work includes:

- Zhao et al. (2026), *Causal Graph Neural Networks for robust wildfire forecasting across geographic shifts*: <https://doi.org/10.1016/j.isprsjprs.2026.03.018>
- Kondylatos et al. (2025/2026), *Uncertainty-Aware Deep Learning for Wildfire Danger Forecasting*: <https://arxiv.org/abs/2509.25017>
- Liu & Mostafavi (2025), *WildfireGenome: Interpretable Machine Learning Reveals Local Drivers of Wildfire Risk and Their Cross-County Variation*: <https://arxiv.org/abs/2511.11589>

The present study's working angle is the **joint diagnosis of zero-shot geographic transfer, benchmark-sample calibration, and explanation stability on the released Mediterranean time-series wildfire danger data**. Whether that combination constitutes a publishable gap remains to be established by a dedicated literature review.

## Remaining robustness checks

Before manuscript-level claims, the main remaining checks are:

1. **Training-size-matched control** to separate geographic exclusion from reduced training volume; ideally repeated over multiple random subsamples.
2. **Spatial-partition sensitivity**, including alternative K values and/or predefined geographic/ecological holdouts.
3. **Paired uncertainty estimates**, e.g. paired bootstrap confidence intervals for per-zone PR-AUC/F1 differences on the same test observations.
4. **SHAP aggregation sensitivity**, e.g. mean rather than sum across engineered representations and separate dynamic/static stability analyses.
5. **Transition-point sensitivity/uncertainty**, including binning and bootstrap checks before interpreting zero-crossing shifts.

These checks are intentionally listed as pending rather than presented as completed results.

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
│   ├── geographic_holdout_zones.png
│   ├── calibration_deterioration.png
│   ├── model_family_robustness.png
│   └── xgb_transfer_penalty.png
├── scripts/
│   └── make_figures.py
└── docs/
    └── preliminary_research_brief.pdf
```

## Reproducing the analysis

### Google Colab

The committed notebook is designed to run from top to bottom in Colab. Its setup cell installs the additional modelling packages and downloads `positives.csv` and `negatives.csv` directly from the Zenodo release into `/content/`. Raw data are not redistributed in this repository.

1. Open `notebooks/wildfire_geographic_transfer.ipynb` in Colab.
2. Run all cells from top to bottom.
3. Core CSV outputs are written to `/content/wildfire_transfer_results/`.

The committed executed notebook completed all non-empty standard-analysis code cells without recorded execution errors. The optional size-matched control is disabled by default and is explicitly reported as pending.

### Local environment

For local execution, install the dependencies in `requirements.txt` and adjust the data paths in the setup cell as needed.

To regenerate the three summary figures from the committed CSV outputs:

```bash
python scripts/make_figures.py
```

## Responsible interpretation

- SHAP values are model attributions, not causal effects.
- SHAP zero-crossings are exploratory model-derived transition points, not physical wildfire thresholds.
- Geographic K-means zones are evaluation clusters, not guaranteed contiguous administrative or ecological regions.
- The current train-to-target distribution comparison combines spatial and temporal differences.
- Calibration metrics refer to the released-sample distribution, not absolute operational wildfire probabilities.
- The current transfer comparison is not yet controlled for training-set size.

## Author

**Mohammad Amin Amiri**  
Preliminary independent research project, August 2026.

## License

Code in this repository is released under the MIT License. The source wildfire data are not redistributed here and remain subject to the terms of their original providers.
