# D2 · Stage 5 Part A contribution

**Predicting adults' annual health care spending bands (MEPS 2022)**

Benoni Bright Okaikoi (GitHub bbnoni): dataset analysis and first draft. Darkwah Junior Oware (GitHub cinccinati): shared deliverable, evidence check and slides. Board issue #13.

> cinccinati checked the figures and references in PR #18. The team merged the submission. Section 9 lists the remaining presentation work.

## 1. Problem, user and objective

Health spending is highly concentrated: in MEPS 2022, 14.5% of adults spent nothing while the top 5% accounted for 44.7% of all spending. Planners, insurers and care managers usually need to know which cost band a person is likely to fall into rather than the exact dollar amount. D2 therefore predicts an adult's 2022 expenditure band (Low, Medium or High) from 20 demographic, socio-economic, insurance and health-status characteristics, without using any spending, payment or service-use variable.

Objective: build a leakage-free binned-regression pipeline, compare five learners from different families under an equal tuning budget, and test how the choice of bins, feature selection and class weighting change the result.

## 2. Two annotated references

#### Bertsimas et al. (2008), Algorithmic prediction of health-care costs

Bertsimas, D., Bjarnadóttir, M. V., Kane, M. A., Kryder, J. C., Pandey, R., Vempala, S., & Wang, G. (2008). Algorithmic prediction of health-care costs. *Operations Research, 56*(6), 1382–1392. https://doi.org/10.1287/opre.1080.0619

- Data and method: insurance claims for more than 800,000 members over three years; classification trees and clustering; accuracy measured on unseen data from more than 200,000 members.
- Findings: the pattern of past cost was the strongest predictor of future cost; medical information mainly improved prediction for high-cost members.
- Gap for D2: relies on previous-year cost and claims, which a survey respondent or new enrollee may not have, and uses fixed, analyst-defined cost groups. D2 uses no prior spending and learns the band edges inside each training fold.

#### Yang et al. (2018), Machine learning approaches for predicting high cost high need patient expenditures

Yang, C., Delcher, C., Shenkman, E., & Ranka, S. (2018). Machine learning approaches for predicting high cost high need patient expenditures in health care. *BioMedical Engineering OnLine, 17*(Suppl 1), 131. https://doi.org/10.1186/s12938-018-0568-3

- Data and method: records from a large state Medicaid programme; temporal analysis of expenditures and machine-learning forecasts, with a focus on high-cost, high-need patients.
- Findings: expenditures are strongly correlated over time and machine-learning models forecast them well, which can support targeted preventive care.
- Gap for D2: one insurer population (Medicaid), prior spending as input, and attention on the high-cost tail only. D2 covers the whole adult distribution of a national survey, scores all three bands equally (macro-F1) and checks ordinal mistakes (QWK, ordinal MAE).

## 3. Dataset description


| Item | D2 · MEPS 2022 |
|---|---|
| Source | AHRQ Medical Expenditure Panel Survey (MEPS) HC-243, 2022 Full-Year Consolidated File (AHRQ, 2024) |
| Licence | Public-use file under the MEPS data-use terms (no re-identification) |
| Period | Calendar year 2022 (released 2024) |
| Rows before filtering | 22,431 persons × 1,420 variables |
| Rows after filtering | 17,909 adults (removed 4,327 aged under 18 and 195 without a valid end-of-year age); no rows removed in cleaning |
| Split | No sampling; 80/20 stratified split: train 14,327, test 3,582 |
| Inputs | 20: 3 numeric, 3 ordinal (1–5), 6 nominal, 8 binary diagnoses (37 model columns after encoding); 291 spending, payment and use columns excluded as leakage |
| Target | TOTEXP22, total 2022 health care expenditure (US$), binned into three ordered bands inside each training fold |
| Missingness | Target complete; 0.55% of predictor cells (max 1.13%, HIBPDX); 3.46% of adults have ≥1 gap (median / mode imputation in-fold) |
| Distribution | Median $2,172, mean $8,712; 14.5% spent $0; top 5% account for 44.7% of spending; skewness 17.4 (−1.08 after log1p) |
| Why this dataset | Nationally representative survey with a continuous, highly skewed target that suits the brief's binned-regression task. The 2022 file is the latest complete year and is large enough for nested cross-validation (14,327 training adults). |


![Figure A1](figures/D2_fig_target_distribution.png)

*Figure A1. Distribution of TOTEXP22 for the 17,909 adults: raw dollars (clipped at $50,000 for display) and log(1 + spending). Finding: spending has a spike at $0 (14.5% of adults) and a roughly bell-shaped body on the log scale, so bands should follow the log scale rather than equal dollar widths. Source: https://github.com/skadjei/CSCD613-Mini-Capstone/blob/main/D2/D2_Medical_Expenditure_Preprocessing.ipynb (Section 6).*

## 4. Cohort and target

- Adult cohort: persons with AGE22X ≥ 18 on 31 December 2022, because the chronic-condition questions (…DX variables) are asked of adults only. Of 22,431 persons, 4,327 children and 195 persons without a valid end-of-year age were excluded, leaving 17,909 adults. Cleaning removed no further rows (0 duplicates, 0 impossible values; 475 ages top-coded at 85 and 11 negative family incomes kept as documented by MEPS).
- TOTEXP22: total 2022 payments from all sources for the person's health care (US dollars, whole dollars). The 291 variables that add up to it (spending, payments by source and counts of visits) are excluded from the predictors.
- Zero spending: 2,594 adults (14.5%) spent $0; 2,066 of them are in the training set. Under both binnings every $0 adult is in Low. Zeros are kept: they are real non-users, not missing values.
- Ties: band edges are learned on training targets only, and a value equal to an edge goes to the lower band (numpy.digitize, right = True). Because spending is recorded in whole dollars, the K-means edges ($25.41 and $2,473.79) fall between integers and no adult sits on an edge. For equal frequency, two training adults spent exactly $5,077 (the upper edge) and are placed in Medium. The stratified split uses ranked spending deciles (rank method 'first'), so tied amounts are split deterministically.

## 5. Three ways of treating the target


| Approach | Cut points (training, US$) | Training counts L / M / H | Test counts L / M / H | Mean validation counts |
|---|---|---|---|---|
| Continuous: regress log1p(spending) with gradient boosting, then cut with the fold's edges | uses the edges of the bins it is scored on | – | – | – |
| Equal-frequency bins (training 33.3% and 66.7% quantiles) | $764 and $5,076 (fold range $755–768 and $5,056–5,087) | 4,776 / 4,776 / 4,775 | 1,195 / 1,188 / 1,199 | 955 / 955 / 955 |
| Training-only log1p + K-means (3 clusters, edges at midpoints of ordered centres) | $25 and $2,475 (fold range $24.82–25.77 and $2,439–2,529) | 2,166 / 5,341 / 6,820 | 543 / 1,331 / 1,708 | 433 / 1,070 / 1,362 |

Source: https://github.com/skadjei/CSCD613-Mini-Capstone/blob/main/D2/results/stage4/cut_points_and_class_counts.csv and https://github.com/skadjei/CSCD613-Mini-Capstone/blob/main/D2/d2_results/class_distribution.csv. Under K-means, Low is the 2,066 training adults with $0 plus 100 adults who spent $1–$25; under equal frequency, Low also includes 2,710 adults who spent up to $764.


![Figure A2](figures/D2_fig_binning_comparison.png)

*Figure A2. Training class counts and cut points on the log scale for the two binnings (solid: equal frequency; dashed: K-means). Source: https://github.com/skadjei/CSCD613-Mini-Capstone/blob/main/D2/d2_results/figures/binning_comparison.png.*

### Why three bins

Three ordered bands match the structure seen in Figure A1: no or negligible use (the spike at $0), moderate use and substantial use. K-means with k = 3 places its edges at the natural gaps of the log distribution, and the bands are easy to explain to non-specialists. More bands would shrink the smallest K-means class (already 15% of adults) and add boundaries inside the smooth body of the distribution where no natural gap exists; fewer bands would merge non-users with moderate users.

### Information loss

Binning keeps the order of spending but discards variation within a band. On the log scale the K-means bands explain 91.5% of the variance of log spending (η² = 0.915) against 71.8% for equal frequency; on the dollar scale both explain little (0.122 and 0.189), because the High band still spans $2,474 to $1.34 million. The bands therefore describe levels of use, not exact cost, and the continuous benchmark is kept to check whether predicting dollars first would recover the lost information. It did not: regress-then-bin was significantly worse on macro-F1, balanced accuracy and QWK under both binnings (Holm p ≤ 0.03), with no difference in ordinal MAE (Section 6).

### Weighting scope

- Survey weights (PERWT22F) were not used in training or scoring, so all results describe the 17,909 sampled adults, not the US adult population. Population estimates would need the MEPS weights and design variables.
- Class weights were tested as a balancing option on the K-means bands (imbalance 3.15 : 1, below the brief's 1 : 4 threshold). For gradient boosting, balanced weights lowered macro-F1 by 0.010 (Holm p = 0.012) but raised balanced accuracy by 0.033 and Low recall from 0.39 to 0.66. The untreated model is kept for the primary metric; weighting is the better option when missing a Low (non-user) adult is costlier.

## 6. Results

Table A3 gives validation means ± SD over the 10 outer folds (nested cross-validation, all 20 predictors). The full table with the selected-feature rows is in D2_results_table.xlsx.


| Binning | Model | Macro-F1 ↑ | Balanced acc. ↑ | QWK ↑ | Ordinal MAE ↓ |
|---|---|---|---|---|---|
| Equal frequency | LR | 0.562 ± 0.007 | 0.565 ± 0.007 | 0.521 ± 0.008 | 0.508 ± 0.008 |
| Equal frequency | KNN | 0.546 ± 0.007 | 0.548 ± 0.008 | 0.486 ± 0.011 | 0.530 ± 0.010 |
| Equal frequency | RF | 0.552 ± 0.010 | 0.557 ± 0.010 | 0.510 ± 0.010 | 0.522 ± 0.011 |
| Equal frequency | GB | 0.556 ± 0.007 | 0.559 ± 0.007 | 0.512 ± 0.011 | 0.516 ± 0.009 |
| Equal frequency | MLP | 0.557 ± 0.010 | 0.561 ± 0.008 | 0.517 ± 0.011 | 0.513 ± 0.013 |
| log1p + K-means | LR | 0.562 ± 0.010 | 0.551 ± 0.014 | 0.514 ± 0.012 | 0.419 ± 0.024 |
| log1p + K-means | KNN | 0.554 ± 0.010 | 0.540 ± 0.008 | 0.492 ± 0.010 | 0.429 ± 0.007 |
| log1p + K-means | RF | 0.565 ± 0.009 | 0.577 ± 0.017 | 0.518 ± 0.011 | 0.448 ± 0.017 |
| log1p + K-means | GB | 0.570 ± 0.012 | 0.557 ± 0.011 | 0.517 ± 0.013 | 0.415 ± 0.010 |
| log1p + K-means | MLP | 0.563 ± 0.012 | 0.549 ± 0.013 | 0.515 ± 0.015 | 0.415 ± 0.011 |
| Equal frequency | Regress-then-bin (GB regressor) | 0.545 ± 0.008 | 0.547 ± 0.009 | 0.505 ± 0.012 | 0.510 ± 0.012 |
| log1p + K-means | Regress-then-bin (GB regressor) | 0.555 ± 0.012 | 0.541 ± 0.011 | 0.500 ± 0.015 | 0.417 ± 0.012 |

Source: https://github.com/skadjei/CSCD613-Mini-Capstone/blob/main/D2/results/stage4/cv_metrics_mean_sd.csv. LR = multinomial logistic regression, KNN = k-nearest neighbours, RF = random forest, GB = histogram gradient boosting, MLP = multilayer perceptron.

### Comparing the three target treatments

- K-means vs equal frequency: ordinal MAE was significantly lower with K-means for all five learners (by 0.07–0.10 bands; Holm p = 0.0098, Cliff's δ = −1.00). Macro-F1 rose significantly only for RF (+0.013, Holm p = 0.049); the GB gain (+0.014) was large but not significant after Holm correction (p = 0.055), and the other learners were unchanged.
- Continuous vs binned: the best classifier beat regress-then-bin by 0.015–0.018 on macro-F1, balanced accuracy and QWK under both binnings (Holm p 0.016–0.029); ordinal MAE did not differ (Holm p = 0.86).
- Chosen model: gradient boosting with K-means bands and all features (validation macro-F1 0.570 ± 0.012). It had the best average rank in its block and was significantly better than k-NN, and statistically tied with RF, MLP and LR (Friedman + Nemenyi, CD = 1.93).

### Untouched test set (used once)

On the 3,582 test adults the chosen model scored macro-F1 0.575, balanced accuracy 0.564, QWK 0.521 and ordinal MAE 0.416 bands (accuracy 61.3% against 47.7% for always predicting High). Test and validation agree, so there is no sign of overfitting.


![Figure A3](figures/D2_fig_test_confusion_matrix.png)

*Figure A3. Test confusion matrix of the chosen model (counts and row percentages). Low recall is 42% and most Low errors are predicted Medium; High recall is 73%. Source: https://github.com/skadjei/CSCD613-Mini-Capstone/blob/main/D2/results/stage4/test_confusion_matrix.png.*

### Errors that cross two bands

A Low adult predicted High (or the reverse) is the most serious mistake for an ordered target. On the test set this happened for 103 of 3,582 adults (2.9%): 63 Low adults predicted High and 40 High adults predicted Low. Across validation folds the rate was 2.5–4.0% with K-means bands and 7.3–7.9% with equal-frequency bands (Figure A4).


![Figure A4](figures/D2_fig_far_errors.png)

*Figure A4. Share of validation adults whose predicted band is two steps from the true band, by model and binning (mean of 10 folds). Source: https://github.com/skadjei/CSCD613-Mini-Capstone/blob/main/D2/results/stage4/error_types_adjacent_vs_far.csv; plotted by report/D2/make_figures.py.*


![Figure A5](figures/D2_fig_target_approaches.png)

*Figure A5. Validation macro-F1 and ordinal MAE (mean ± SD) for the classifiers and the continuous benchmark (REG) under both binnings. Source: https://github.com/skadjei/CSCD613-Mini-Capstone/blob/main/D2/results/stage4/cv_metrics_mean_sd.csv.*

## 7. Findings and limitations for the Discussion

- Main drivers (permutation importance on the test set): insurance coverage, age, high blood pressure, race/ethnicity and diabetes, which reflect access to care and need for care.
- Most important limitation: survey answers cannot anticipate acute events, and many low spenders look like moderate spenders (test Low recall 0.42).
- The 10 outer folds come from repeated CV and overlap, so p-values are somewhat optimistic; survey weights were not used; US costs and insurance do not transfer directly to Ghana.
- Recommendation: use the model for screening and planning, not to ration care, because race and insurance can carry existing inequalities; add prior-year utilisation and apply survey weights in future work.

## 8. Files for the chapter leads

- Editable results table: report/D2/D2_results_table.xlsx (sheets: validation metrics, test, cut points and counts, errors crossing two bands, binning tests, continuous vs binned, balancing).
- Figures with captions and sources: report/D2/figures/ (captions in report/D2/README.md).
- Study slides with speaker notes: slides/D2/D2_study_slides.pptx.
- We reserved 20% by spending decile and used two rounds of five folds (seed 42). Each outer fold used three inner folds and 15 random search draws per learner (seed 42 + fold). Each training split fitted its own preprocessing, bins and mutual information and L1 selectors. For boosting with log K-means, selection changed macro-F1 by −0.0025 (Cliff’s δ = −0.12, Holm p = 1.00). Weighting changed it by −0.0097 (δ = −0.50, Holm p = 0.0117). See D2/README.md and D2/results/stage3/split_procedure.json.

## 9. Checks and open items


| Check | Who | Status |
|---|---|---|
| Figures checked against the saved D2 runs | cinccinati (partner check) | PR #18 approved |
| References checked in PR #18 | cinccinati | PR #18 approved |
| Study slides rehearsed; notes agreed | bbnoni and cinccinati | To do |

AI assistance: this contribution was drafted with the assistance of Claude (Anthropic), an AI assistant, from the group's saved results, and checked by the D2 pair. To be listed in the report appendix.
