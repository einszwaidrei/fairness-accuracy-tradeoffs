# Fairness–Accuracy Trade-offs Across Models and Mitigation Strategies

**An empirical comparison of bias mitigation strategies on ACSIncome**

## Overview

This project investigates how fairness interventions affect predictive performance and group disparities in binary income classification. Using the ACSIncome task from the American Community Survey, it compares two classifiers and three bias mitigation strategies against their unmitigated baselines.

The study addresses three research questions:

- Do fairness improvements persist across different data splits?
- Does the effectiveness of mitigation depend on the underlying classifier?
- Does mitigation reduce group disparities, reverse their direction, or both?

The evaluation covers eight model–strategy configurations across ten random seeds, yielding 80 model–strategy evaluations.

## Research Paper

**Beyond Accuracy: Evaluating Fairness Trade-offs Across Models and Mitigation Strategies**

Angelina Vaganova, November 2026.

[Read the preprint on Zenodo](https://doi.org/10.5281/zenodo.24814013)

DOI: 10.5281/zenodo.24814013

The paper presents the experimental methodology, bootstrap uncertainty analysis, repeated-seed evaluation, signed group disparities, and limitations of the study.

## Dataset

The experiments use the **ACSIncome** task provided by [Folktables](https://github.com/socialfoundations/folktables), based on the 2018 American Community Survey (ACS) 1-Year Public Use Microdata Sample for Illinois.

| Property | Description |
|---|---|
| Task | Binary income classification |
| Target | Annual income above $50,000 |
| Observations | 67,016 after ACSIncome preprocessing |
| Predictive features | 9 |
| Protected attribute | `SEX` |
| Training set | 40,209 observations (60%) |
| Validation set | 13,403 observations (20%) |
| Test set | 13,404 observations (20%) |
| Random seeds | 42-51 |

The protected attribute is excluded from the predictive features but retained for group-level fairness evaluation and for mitigation methods that require group information.

Additional dataset documentation is available in [`docs/dataset_notes.md`](docs/dataset_notes.md).

## Experimental Design

### Classifiers

Two supervised learning models are evaluated:

- **Logistic Regression**, with standardized numerical features and one-hot encoded categorical features.
- **Random Forest**, using the same preprocessing pipeline.

### Bias Mitigation Strategies

| Strategy | Approach |
|---|---|
| Baseline | Training without a fairness intervention |
| Reweighing | Adjusting training sample weights based on group and target-label frequencies |
| Threshold Optimization | Applying group-specific decision thresholds to model predictions |
| Exponentiated Gradient | Training under a fairness constraint using a reduction-based optimization method |

Baseline, reweighing, and exponentiated gradient models are fitted on the training set. The validation set is used for intermediate evaluation and fitting threshold optimization rules. The held-out test set is reserved for final evaluation.

### Evaluation Metrics

**Predictive performance**
- Accuracy
- Balanced Accuracy

**Group fairness**
- Equal Opportunity Difference (EOD): absolute difference in true positive rates
- Demographic Parity Difference (DPD): absolute difference in positive prediction rates
- False Positive Rate Gap: absolute difference in false positive rates

### Uncertainty and Robustness

The initial experiment (seed 42) uses 1,000 paired bootstrap resamples to estimate 95% confidence intervals for accuracy, EOD, and their changes relative to the corresponding baselines. Pareto analysis examines trade-offs between accuracy and EOD.

All eight configurations are evaluated across ten random seeds (42–51). Results are summarized using means, standard deviations, and the number of runs in which each metric improves relative to its baseline.

### Direction of Group Disparities

Signed disparities are calculated as the male group rate minus the female group rate for true positive rates, false positive rates, and positive prediction rates. This analysis distinguishes changes in disparity magnitude from changes in disparity direction.

## Results

### Held-out Test Performance (Seed 42)

| Model | Strategy | Accuracy | Balanced Accuracy | EOD | DPD | FPR Gap |
|---|---|---:|---:|---:|---:|---:|
| Logistic Regression | Baseline | 0.8081 | 0.7938 | 0.0342 | 0.1385 | 0.0506 |
| Logistic Regression | Reweighing | 0.8058 | 0.7911 | 0.0312 | 0.0906 | 0.0128 |
| Logistic Regression | Threshold Optimization | 0.8034 | 0.8013 | 0.0117 | 0.1274 | 0.0420 |
| Logistic Regression | Exponentiated Gradient | 0.8066 | 0.7923 | 0.0155 | 0.1245 | 0.0398 |
| Random Forest | Baseline | 0.7931 | 0.7754 | 0.0180 | 0.1221 | 0.0434 |
| Random Forest | Reweighing | 0.7940 | 0.7758 | 0.0118 | 0.1019 | 0.0280 |
| Random Forest | Threshold Optimization | 0.7856 | 0.7896 | 0.0080 | 0.1054 | 0.0238 |
| Random Forest | Exponentiated Gradient | 0.7945 | 0.7766 | 0.0279 | 0.1262 | 0.0434 |

Higher Accuracy and Balanced Accuracy are preferable; lower absolute fairness gaps indicate smaller observed disparities.

### Robustness Across Ten Random Seeds

Mean results across seeds 42–51:

| Model | Strategy | Accuracy | Balanced Accuracy | EOD | DPD | FPR Gap |
|---|---|---:|---:|---:|---:|---:|
| LR | Baseline | 0.8042 | 0.7921 | 0.0291 | 0.1401 | 0.0506 |
| LR | Reweighing | 0.8025 | 0.7900 | 0.0301 | 0.0931 | 0.0110 |
| LR | Threshold Optimization | 0.7942 | 0.7969 | 0.0085 | 0.1200 | 0.0340 |
| LR | Exponentiated Gradient | 0.8039 | 0.7919 | 0.0187 | 0.1312 | 0.0425 |
| RF | Baseline | 0.7890 | 0.7727 | 0.0238 | 0.1243 | 0.0385 |
| RF | Reweighing | 0.7884 | 0.7713 | 0.0107 | 0.0997 | 0.0192 |
| RF | Threshold Optimization | 0.7795 | 0.7847 | 0.0088 | 0.1194 | 0.0354 |
| RF | Exponentiated Gradient | 0.7895 | 0.7732 | 0.0274 | 0.1268 | 0.0402 |

LR = Logistic Regression; RF = Random Forest.

### Main Findings

**1. Fairness improvements depend on the classifier.**

Exponentiated Gradient reduced EOD in all ten runs for Logistic Regression but in only two for Random Forest. Mean EOD decreased from 0.0291 to 0.0187 for Logistic Regression and increased from 0.0238 to 0.0274 for Random Forest.

**2. Fairness–accuracy trade-offs depend on the performance metric.**

Threshold Optimization achieved the lowest mean absolute EOD for both classifiers. Accuracy decreased in all 20 comparisons with the baselines, while balanced accuracy increased in 19 of them.

**3. Reducing one disparity does not necessarily reduce others.**

Reweighing reduced DPD and the FPR gap in all 20 comparisons with the baselines. Its effect on EOD was less consistent, with mean absolute EOD increasing slightly for Logistic Regression.

**4. Mitigation can reverse disparities without reducing their magnitude.**

Reweighing reversed the true positive rate disparity in 19 of 20 paired comparisons. For Logistic Regression, mean signed EOD changed from +2.91 to −3.01 percentage points without a reduction in mean absolute EOD.

No single mitigation strategy performed best across all classifiers and evaluation metrics.

### Visualizations

**Accuracy–fairness Pareto frontier**

![Accuracy–EOD Pareto frontier](results/pareto_frontier.png)

**Robustness across ten random seeds**

![EOD distributions across random seeds](results/robustness/eod_robustness.png)

**Predictive accuracy comparison**

![Accuracy comparison](results/accuracy_comparison.png)

**Additional visualizations**

- [Equal opportunity difference comparison](results/eod_comparison.png)
- [Secondary fairness metrics comparison](results/secondary_metrics_comparison.png)

## Repository Structure

```text
fairness-accuracy-tradeoffs/
├── docs/
│   ├── dataset_notes.md
│   └── research_log.md
├── notebooks/
│   ├── 01_eda.ipynb
│   ├── 02_baseline.ipynb
│   ├── 03_reweighing.ipynb
│   ├── 04_threshold_optimization.ipynb
│   ├── 05_exponentiated_gradient.ipynb
│   ├── 06_final_evaluation.ipynb
│   ├── 07_pareto_frontier.ipynb
│   ├── 08_results_visualization.ipynb
│   └── 09_robustness_analysis.ipynb
├── results/
│   └── robustness/
│       ├── repeated_test_results.csv
│       ├── robustness_summary.csv
│       ├── paired_summary.csv
│       ├── improvement_counts.csv
│       ├── group_disparity_summary.csv
│       ├── disparity_direction_counts.csv
│       └── eod_robustness.png
├── src/
│   ├── data.py
│   ├── experiment.py
│   ├── mitigation.py
│   └── models.py
├── .gitignore
├── requirements.txt
└── README.md
```

The notebooks cover exploratory data analysis, baseline training, bias mitigation, held-out test evaluation, visualization, and robustness analysis across ten random seeds.

## Reproducibility

The project uses Python, Folktables, scikit-learn, Fairlearn, pandas, NumPy, and Matplotlib.

### 1. Clone the repository

```bash
git clone https://github.com/einszwaidrei/fairness-accuracy-tradeoffs.git
cd fairness-accuracy-tradeoffs
```

### 2. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Run the notebooks

Open the `notebooks/` directory in VS Code or Jupyter and execute the notebooks in numerical order. Notebooks `01`–`08` reproduce the initial experiment. Notebook `09_robustness_analysis.ipynb` repeats the evaluation across ten random seeds and generates robustness summaries, paired comparisons, and signed disparity analyses.

The ACS data are downloaded automatically through Folktables and stored locally in the ignored `data/` directory. Generated tables and figures are saved to `results/`.

The initial experiment uses seed 42, while the robustness analysis uses seeds 42–51. Within each seed, all configurations share the same data partitions.


## Practical Implications

The results suggest that mitigation strategies should be selected according to the relative importance of predictive performance and fairness objectives.

Threshold Optimization achieved the lowest mean EOD for both classifiers, but its effect on predictive performance depended on whether accuracy or balanced accuracy was considered.

The signed disparity analysis also shows why absolute fairness gaps should be examined alongside group-specific rates. A mitigation method can reverse a disparity without reducing its magnitude.

Deployment requirements matter as well: group-specific threshold optimization requires access to sensitive group membership at prediction time.

However, no single strategy performed best across all models and fairness metrics. In practice, organizations should choose mitigation methods based on the specific application, the costs of different prediction errors, relevant fairness requirements, and validation on representative deployment data. The results should not be interpreted as direct recommendations for credit lending, hiring, or other high-stakes decisions.


## Limitations

Group fairness metrics summarize differences in observed model outcomes. They do not independently establish discriminatory causation or resolve normative questions about which fairness criterion should be prioritized.

The Accuracy–EOD Pareto frontier is descriptive of the evaluated configurations and does not imply statistical separation between nearby points.

The findings are based on ACSIncome data from Illinois in 2018 and may not generalize to other states, time periods, populations, or deployment settings. Only two classifiers and three mitigation strategies are evaluated, and sensitivity to alternative hyperparameter choices is not examined.

Fairness evaluation is limited to binary sex categories and does not examine intersectional disparities.

Bootstrap confidence intervals are conditional on the fitted models and fixed test predictions. Repeated data splits overlap and do not constitute independent statistical replications.

## Research Log
For a detailed retrospective on the methodological decisions, intermediate findings, and refactoring process, see [Research Log](docs/research_log.md).

## References

- Ding, F., Hardt, M., Miller, J., & Schmidt, L. (2021). *Retiring Adult: New Datasets for Fair Machine Learning*. NeurIPS.
- Bird, S., et al. (2020). *Fairlearn: A Toolkit for Assessing and Improving Fairness in AI*. Microsoft Research.
- U.S. Census Bureau. *American Community Survey Public Use Microdata Sample (PUMS)*.
