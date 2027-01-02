# Speaking notes for slides 10, 11, 13 and 14

These four inserts fit the shared 15-slide deck. D4 supplies slide 12. The proposed split gives both D5 partners a speaking role. Allow about 3 minutes in total. Use the approved D5 scores and note the sensitivity of three undersampled comparisons in PR #22.

## Slide 10 · Legacywave1 · 40 seconds

One person can report high blood pressure and high cholesterol. A single category would lose part of that answer. In our sample, 47.83% had at least two conditions.

We used only the BRFSS component. Requiring six known outcomes left 673,895 eligible people. We sampled 150,000 without replacement. These unweighted percentages describe that sample.

Binary Relevance gives each condition a score and a decision. The survey records existing conditions. It cannot tell us when a disease will begin.

- [Thieu (2026), HCDD v0.2.2](https://doi.org/10.5281/zenodo.24987430)
- [D5 cohort](https://github.com/skadjei/CSCD613-Mini-Capstone/blob/b435fac8eafc3a2030b0ba55a50f9065f4661625/D5/results/stage3/cohort.json)
- [D5 label frequencies](https://github.com/skadjei/CSCD613-Mini-Capstone/blob/b435fac8eafc3a2030b0ba55a50f9065f4661625/D5/results/stage3/label_audit.csv)
- [Review status](https://github.com/skadjei/CSCD613-Mini-Capstone/issues/16)

## Slide 11 · andy111222 · 50 seconds

F1 combines precision, the share of positive predictions that were correct, with recall, the share of positives we found. Macro-F1 averages six F1 scores. Micro-F1 pools decisions, so common conditions count more.

If we get five labels right and one wrong, exact match is zero for that person. Hamming loss counts one mistake in six. We chose cutoffs on inner training folds only.

Boosting gained 0.0040 over logistic regression. The forest comparison was inconclusive. The January rerun kept the test closed. All 70 winning scores matched. Of 200 fold rows, 69 differed elsewhere. PR #22 traced three changed Nemenyi decisions to rank swaps under undersampling. The underlying score variation remains unexplained.

- [Validation metrics](https://github.com/skadjei/CSCD613-Mini-Capstone/blob/b435fac8eafc3a2030b0ba55a50f9065f4661625/D5/results/stage4/summary.csv)
- [Original holdout](https://github.com/skadjei/CSCD613-Mini-Capstone/blob/b435fac8eafc3a2030b0ba55a50f9065f4661625/D5/results/stage4/holdout_metrics.csv)
- [Kidney disease counts](https://github.com/skadjei/CSCD613-Mini-Capstone/blob/b435fac8eafc3a2030b0ba55a50f9065f4661625/D5/results/stage4/holdout_by_label.csv)
- [Learner comparisons](https://github.com/skadjei/CSCD613-Mini-Capstone/blob/b435fac8eafc3a2030b0ba55a50f9065f4661625/D5/results/stage4/nemenyi.csv)
- [Fold comparison](https://github.com/skadjei/CSCD613-Mini-Capstone/blob/e18df731ad00b66a409b4fd4c1aa64149b3569fa/D5/execution/fold_audit.csv)

## Slide 13 · Legacywave1 · 45 seconds

Compare the direction of change within a row. A change in average precision for readmission has a different meaning from a change in macro-F1 for crops.

SMOTE creates training examples for minority classes. SMOTENC handles mixed inputs. D3 refers to the Stage 3 forest with mutual-information selection, separate from the later finalist comparison.

Keeping the original frequencies worked well for D5. In D1 the simpler forecast had lower typical error than any learner. Decide which mistake is costly before choosing a method.

- [Project paired contrasts](https://github.com/skadjei/CSCD613-Mini-Capstone/blob/b435fac8eafc3a2030b0ba55a50f9065f4661625/report/comparison/paired.csv)
- [D2 weighted training](https://github.com/skadjei/CSCD613-Mini-Capstone/blob/b435fac8eafc3a2030b0ba55a50f9065f4661625/D2/results/stage4/wilcoxon_untreated_vs_balanced.csv)
- [D1 forecasts](https://github.com/skadjei/CSCD613-Mini-Capstone/blob/b435fac8eafc3a2030b0ba55a50f9065f4661625/D1/results/stage4/recommendation.md)
- [D5 comparison](https://github.com/skadjei/CSCD613-Mini-Capstone/blob/e18df731ad00b66a409b4fd4c1aa64149b3569fa/D5/execution/fold_audit.csv)

## Slide 14 · andy111222 · 45 seconds

In D4, nearby pixels can make a random split look more reliable than it is on new farms. The preliminary holdout had already been inspected. A separate field test comes first.

For health studies, validate the decision that the score is meant to support. In D3 the original test generated 3,357 false alerts. Staff capacity matters.

For D5, excluding people with incomplete outcomes raised hypertension prevalence by 3.12 percentage points. Before transfer, check groups with different access to care and repeat the study in a new survey year.

- [D1 test](https://github.com/skadjei/CSCD613-Mini-Capstone/blob/b435fac8eafc3a2030b0ba55a50f9065f4661625/D1/results/stage4/final_test_scores.csv)
- [D2 bands](https://github.com/skadjei/CSCD613-Mini-Capstone/blob/b435fac8eafc3a2030b0ba55a50f9065f4661625/D2/README.md)
- [D3 alerts](https://github.com/skadjei/CSCD613-Mini-Capstone/blob/b435fac8eafc3a2030b0ba55a50f9065f4661625/D3/results/stage4/README.md)
- [D4 holdout limits](https://github.com/skadjei/CSCD613-Mini-Capstone/blob/b435fac8eafc3a2030b0ba55a50f9065f4661625/D4/results/stage4/recommendation.md)
- [D5 label audit](https://github.com/skadjei/CSCD613-Mini-Capstone/blob/b435fac8eafc3a2030b0ba55a50f9065f4661625/D5/results/stage3/label_audit.csv)
- [D5 review](https://github.com/skadjei/CSCD613-Mini-Capstone/issues/16)

