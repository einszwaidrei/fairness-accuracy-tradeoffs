# Research Log

## Purpose

This log documents how my Fairness–Accuracy Trade-offs project developed, from the initial baselines to the final evaluation, repeated experiments, and analysis of group disparities.

I reconstructed it from my earlier notebooks after reorganizing the repository. The final notebooks show what I implemented, but they don't fully capture the intermediate results or the reasoning behind some of the methodological choices. I wanted to preserve that context without keeping multiple outdated versions of the same experiments in the main repository.

This is a retrospective account, not a day-by-day laboratory diary.

## 1. Establishing the Baselines

I started with two classifiers, Logistic Regression and Random Forest, using the ACSIncome task from the 2018 American Community Survey for Illinois.

I used a stratified 60/20/20 train-validation-test split with random seed 42 and tracked five metrics:

- Accuracy
- Balanced Accuracy
- Equal Opportunity Difference (EOD)
- Demographic Parity Difference (DPD)
- False Positive Rate Gap

I chose absolute EOD as the primary fairness metric. It measures the absolute difference in true positive rates between the recorded SEX groups. In this study, that means comparing how often the models correctly identify individuals whose income exceeds $50,000 across the two groups.

I kept DPD and the FPR gap as secondary metrics because I didn't want to evaluate fairness through a single number. Different metrics capture different types of disparities, and improving one does not necessarily improve the others.

## 2. Reweighing: An Unexpected Result

Reweighing was the first mitigation strategy I evaluated. It changes the importance of training examples by assigning sample weights based on the relationship between the sensitive attribute and the target label.

The two classifiers responded differently in the initial validation experiments.

| Model | Metric | Baseline | Reweighing |
|---|---|---:|---:|
| Logistic Regression | Accuracy | 0.8020 | 0.7994 |
| Logistic Regression | EOD | 0.0215 | 0.0349 |
| Logistic Regression | DPD | 0.1405 | 0.0923 |
| Logistic Regression | FPR Gap | 0.0515 | 0.0075 |
| Random Forest | Accuracy | 0.7868 | 0.7839 |
| Random Forest | EOD | 0.0294 | 0.0081 |
| Random Forest | DPD | 0.1305 | 0.1027 |
| Random Forest | FPR Gap | 0.0413 | 0.0203 |

For Logistic Regression, reweighing reduced DPD and the FPR gap, but EOD increased from 0.0215 to 0.0349. Random Forest showed a different pattern: all three measured fairness gaps decreased.

What stood out to me was that the same method could improve one fairness metric while worsening another, and that its effects differed between classifiers.

These were preliminary validation-set results, not the final held-out test results. I kept them here because they show why reporting EOD alone would have given an incomplete picture.

## 3. Adding Threshold Optimization

After reweighing, I added Fairlearn's `ThresholdOptimizer` to test a method that operates after model training.

The experiment used:

- Constraint: `true_positive_rate_parity`
- Objective: `balanced_accuracy_score`
- Threshold fitting on the validation split
- A separate held-out test split for final evaluation

Unlike reweighing, which changes the training process through sample weights, threshold optimization changes how a trained model's scores are converted into predictions.

I also had to account for a practical limitation: group-specific threshold optimization uses the sensitive attribute at prediction time. That may not be feasible or appropriate in every deployment setting, particularly when access to sensitive information is restricted.

## 4. Adding Exponentiated Gradient

An earlier version of the final-evaluation notebook compared six configurations: Baseline, Reweighing, and Threshold Optimization for each of the two classifiers.

I later expanded the study by adding Exponentiated Gradient, an in-processing fairness mitigation approach.

The implementation used Fairlearn's `TruePositiveRateParity` constraint with `eps=0.02` and `max_iter=50`.

This brought the total to eight configurations and allowed me to compare three different families of mitigation methods:

- **Preprocessing:** Reweighing
- **Postprocessing:** Threshold Optimization
- **In-processing:** Exponentiated Gradient

I wanted to compare methods that intervene at different stages of the modeling pipeline under the same experimental conditions.

## 5. Consolidating the Final Evaluation

Once all four strategies were implemented for both classifiers, I consolidated the results into a common evaluation workflow.

I evaluated all five metrics on the held-out test set, calculated bootstrap confidence intervals for accuracy and EOD, and performed an accuracy-versus-EOD Pareto analysis.

 Random Forest with Exponentiated Gradient had a higher test EOD than its baseline (0.0279 compared with 0.0180), despite the fairness constraint.

In other words, adding a fairness constraint did not automatically produce a better outcome on the primary fairness metric.

The Logistic Regression results showed a different pattern. Threshold Optimization reduced EOD from 0.0342 to 0.0117, while accuracy decreased from 0.8081 to 0.8034.

These comparisons illustrate why I wanted to examine both predictive performance and fairness rather than ranking methods using a single metric.

The bootstrap analysis also helped me distinguish observed differences from stronger statistical claims. A lower point estimate does not, by itself, establish that one configuration is reliably superior.

Similarly, the Pareto frontier identifies nondominated configurations among the evaluated results. It is a descriptive comparison, not proof that those configurations would remain optimal on other datasets.

## 6. Testing Robustness Across Random Seeds

At this point, all final results came from a single data split. The bootstrap intervals described uncertainty on the held-out test set, but they did not tell me how much the results depended on that particular split.

I therefore repeated the experiments across ten random seeds (42–51), keeping the experimental protocol unchanged. This produced 80 model-strategy evaluations.

Three patterns stood out:

- Threshold Optimization achieved the lowest mean EOD for both classifiers, although it consistently reduced accuracy.
- Reweighing reduced DPD and the FPR gap in all 20 model-seed comparisons against the corresponding baselines.
- Exponentiated Gradient improved EOD for Logistic Regression in all ten runs, but for Random Forest in only two.

The repeated experiments showed that the difference between the two classifiers under Exponentiated Gradient was not limited to the original split.

Since the data partitions overlap across seeds, I treated these runs as a robustness check rather than independent statistical replications.

## 7. Examining the Direction of Group Disparities

Until this point, I had mainly worked with absolute fairness gaps. I could see how large a disparity was, but not which group had the higher rate.

I extended the analysis to include signed differences in true positive rates, selection rates, and false positive rates, calculated as the male group rate minus the female group rate.

Reweighing reversed the direction of the baseline TPR disparity in 19 out of 20 model-seed comparisons. The male group also had a higher selection rate in all 80 evaluations, even after mitigation.

Looking only at absolute gaps, I would have missed the reversals in TPR disparities.
