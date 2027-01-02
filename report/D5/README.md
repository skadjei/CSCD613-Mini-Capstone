# D5 · Stage 5 handoff

**Stages 3 and 4 are complete.** The team accepted AI-assisted validation on [#21](https://github.com/skadjei/CSCD613-Mini-Capstone/issues/21). The approved scores remain the reporting reference. [#16](https://github.com/skadjei/CSCD613-Mini-Capstone/issues/16) tracks the separate Stage 5 partner review and integration.

## Part A

[Editable D5 contribution](D5_Part_A.docx) · [All 20 validation configurations](D5_validation.csv) · [Slides 10 and 11](../../slides/D5/D5_Slides_10-11_13-14.pptx) · [Speaker notes](../../slides/D5/Speaker_Notes.md)

| Lead | What to integrate | Where to check |
|---|---|---|
| [D1 · Introduction](https://github.com/skadjei/CSCD613-Mini-Capstone/issues/12) | Page 1 gives the intended user and question. With 12 predictors at original frequencies, how much does boosting change mean macro-F1 from the logistic baseline? | Table A2 gives 0.500588 versus 0.496561, a difference of +0.004027 using [unrounded means](../../D5/results/stage4/summary.csv). |
| [D2 · Literature and data](https://github.com/skadjei/CSCD613-Mini-Capstone/issues/13) | Pages 1–2 supply two annotated sources, label definitions and the cohort. The [D5 row in the D2 draft](https://github.com/skadjei/CSCD613-Mini-Capstone/blob/63b68789c78bbe0c5238e5f534025461e28e8995/report/D2/dataset_table_D1_D5.csv) matches the saved counts and prevalence. Use 2026 for the dataset citation. | [Thieu, HCDD v0.2.2](https://doi.org/10.5281/zenodo.24987430), [NLM catalogue](https://datasetcatalog.nlm.nih.gov/dataset?q=0003545522), [cohort](../../D5/results/stage3/cohort.json) and [label audit](../../D5/results/stage3/label_audit.csv). |
| [D3 · Methods](https://github.com/skadjei/CSCD613-Mini-Capstone/issues/14) | Pages 3 and 6 give the design, run order and thresholds. Stages 3–4 used five folds twice. The pilot used two folds five times. | [Run guide](../../D5/README.md), [environment](../../D5/requirements.txt), [protocol](../../D5/results/stage3/protocol.json), [training](../../D5/D5_Stage3_Model_Training.ipynb) and [evaluation](../../D5/D5_Stage4_Evaluation.ipynb). |
| [D4 · Results](https://github.com/skadjei/CSCD613-Mini-Capstone/issues/15) | Pages 4–6 give editable Tables A2–A5, paired effects, the separate test and the importance plot. Keep the saved test separate from validation reruns. | [Mean ± SD](../../D5/results/stage4/mean_sd.csv), [paired tests](../../D5/results/stage4/paired_wilcoxon.csv), [original test](../../D5/results/stage4/holdout_metrics.csv) and [test by condition](../../D5/results/stage4/holdout_by_label.csv). |
| D5 · Discussion | Keep full boosting as a survey benchmark. Only 14.88% of validation responses had six correct labels. Check access to care and missing outcomes in a new survey year before transfer. | [Label sets](../../D5/results/stage4/cooccurrence_summary.csv) and [model selection](../../D5/results/stage4/selection.json). |

The CSV contains separate numeric mean and sample SD columns over ten matched validation folds. Coverage error counts labels. All other scores are fractions. Lower Hamming loss, ranking loss and coverage error are preferable. Fit and inference times are seconds per outer split. The Word tables are editable.

### Two annotated references for D2

1. Xie, Z., Nikolayeva, O., Luo, J., & Li, D. (2019). [Building risk prediction models for type 2 diabetes using machine learning techniques](https://doi.org/10.5888/pcd16.190109). *Preventing Chronic Disease, 16*, E130. Six classifiers using the 2014 BRFSS produced ROC areas of 0.7182–0.7949. The study addresses a single outcome. D5 measures the additional difficulty of getting six answers right together.
2. Zhang, M.-L., & Zhou, Z.-H. (2014). [A review on multi-label learning algorithms](https://doi.org/10.1109/TKDE.2013.39). *IEEE Transactions on Knowledge and Data Engineering, 26*(8), 1819–1837. The review examines eight representative algorithms and explains why Binary Relevance ignores label dependence. Whether explicit dependence improves full-set recovery on these respondents remains an empirical question.

### Captioned figures

![Hypertension was the most common label and kidney disease the least common.](figures/D5_prevalence.png)

**Figure A1.** Hypertension occurred in 43.27% and kidney disease in 4.69% of 150,000 sampled adults. Respondents can appear in several bars. [Label counts](../../D5/results/stage3/label_audit.csv) from Thieu (2026), HCDD v0.2.2, BRFSS 2021 and 2023, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We calculated unweighted sample percentages.

![Shuffling age or self-rated health produced the largest falls in macro-F1.](figures/D5_importance.png)

**Figure A2.** Shuffling age lowered validation macro-F1 by 0.0612 on average, followed by self-rated health at 0.0585. The six largest mean decreases are shown. Whiskers give one sample SD over ten permutations, five on each of two 4,000-person validation subsets. [Trials](../../D5/results/stage4/permutation_trials.csv) and [all 12 inputs](../../D5/results/stage4/permutation_summary.csv). These are associations.

## Part B

[Editable Chapters 6–8](Chapters_6-8.docx) · [Slides 13 and 14](../../slides/D5/D5_Slides_10-11_13-14.pptx) · [Speaking notes by slide](../../slides/D5/Speaker_Notes.md)

The four-slide file contains 10, 11, 13 and 14 in that order. D4 supplies slide 12. The notes propose speaking roles for both partners. The shared report can use Table 6.1 for model choices, Table 6.2 for paired differences, Table 7.1 for validity and §8.2 for priorities. Tables use [study-level summaries](../comparison/scores.csv) and [11 paired contrasts](../comparison/paired.csv). The D5-only tests adjust over 20 comparisons. Do not substitute one family’s adjusted p-values for the other’s.

### Dependencies for the combined report

| Study | Material used | What still needs confirmation |
|---|---|---|
| [D1](https://github.com/skadjei/CSCD613-Mini-Capstone/issues/12) | [Rolling forecasts](../../D1/results/stage4/recommendation.md) and [later test years](../../D1/results/stage4/final_test_scores.csv) | Part A and final Chapter 1 wording were unavailable at drafting. Confirm all four question labels, the rolling design and the distinction between persistence and the chosen learner. |
| [D2](https://github.com/skadjei/CSCD613-Mini-Capstone/issues/13) | [Part A in PR #18](https://github.com/skadjei/CSCD613-Mini-Capstone/blob/63b68789c78bbe0c5238e5f534025461e28e8995/report/D2/D2_PartA_Contribution.md), [model table](../../D2/results/stage4/model_selection_table.csv), [test matrix](../../D2/results/stage4/test_confusion_matrix.png) | The extreme errors sum to 63 + 40 = 103. Low includes small positive expenditure. Carry this wording into the integrated report. |
| [D3](https://github.com/skadjei/CSCD613-Mini-Capstone/issues/14) | [Finalist evidence](../../D3/results/stage4/README.md), [patient bootstrap](../../D3/results/stage4/holdout.csv) and [merged PR #8](https://github.com/skadjei/CSCD613-Mini-Capstone/pull/8) | Part A and an independent rerun log were unavailable. Keep the 30-configuration search separate from the three finalists and confirm the sampling terminology. |
| [D4](https://github.com/skadjei/CSCD613-Mini-Capstone/issues/15) | [Model table](../../D4/results/stage4/model_summary.csv) and [study guide](../../D4/README.md) | Part A and consolidated Chapter 5 tables were unavailable. Confirm table numbers, caption wording, timing scope and the field-level limitation. |
| [D5](https://github.com/skadjei/CSCD613-Mini-Capstone/issues/16) | Part A above and [PR #17](https://github.com/skadjei/CSCD613-Mini-Capstone/pull/17) | **andy111222** is the requested evidence reviewer. No partner sign-off has been recorded here. Check the Stage 5 figures with D3 and D4 during integration. |

## Validation reconciliation

The reporting reference is [b435fac](https://github.com/skadjei/CSCD613-Mini-Capstone/commit/b435fac8eafc3a2030b0ba55a50f9065f4661625). [PR #17](https://github.com/skadjei/CSCD613-Mini-Capstone/pull/17) merged its [executed Stage 3](https://github.com/skadjei/CSCD613-Mini-Capstone/blob/e18df731ad00b66a409b4fd4c1aa64149b3569fa/D5/execution/D5_Stage3_Model_Training.ipynb), [executed Stage 4](https://github.com/skadjei/CSCD613-Mini-Capstone/blob/e18df731ad00b66a409b4fd4c1aa64149b3569fa/D5/execution/D5_Stage4_Evaluation.ipynb), [fold audit](https://github.com/skadjei/CSCD613-Mini-Capstone/blob/e18df731ad00b66a409b4fd4c1aa64149b3569fa/D5/execution/fold_audit.csv) and [field comparison](https://github.com/skadjei/CSCD613-Mini-Capstone/blob/e18df731ad00b66a409b4fd4c1aa64149b3569fa/D5/execution/rerun_comparison.csv). The underlying approved results remain unchanged.

- **Published AI-assisted rerun.** Python 3.12.13, three workers. Matching on learner, inputs, sampling and fold at absolute tolerance 1e-10 identified 69 of 200 rows with at least one changed score. Forest contributed 40, tree 18, logistic 7, Bernoulli 2 and boosting 2. Macro-F1 moved in 65 rows, thresholds in 48 and the candidate in three. The largest shift in mean macro-F1 was 0.000293 for the selected, undersampled tree. Two forest variants exchanged places. All 70 winning scores matched.
- **Separate local AI-assisted check on 2 January.** Python 3.12.16, five workers, pinned packages, single-thread numerical libraries and D5_FINAL_TEST=0. Stages 2–4 ran in order. All 200 fold rows, 1,400 metric values, 20 sets of metric means and SDs, 1,200 condition rows, candidate choices, cutoffs and final selection matched the saved results. The Stage 4 fold CSV had SHA-256 `f3bc872f582ea50c032a2d50d7428402f152516356a69b504373368c85eeb3ac`. We excluded timings from agreement checks. This check did not isolate the cause of the differences in PR #17.
- **[PR #22 reconciliation](../../D5/validation/README.md).** The five-worker Python 3.12.13 run reproduced the earlier three-worker run. Rank swaps in three undersampled folds changed three of 40 Nemenyi decisions. With all inputs, Logistic vs Boosting and Tree vs Forest each moved from p = 0.055868 to 0.037696. With selected inputs, Tree vs Forest moved from 0.024841 to 0.055868. The mean directions and winning model held. Chapter 7 records the uncertainty. The underlying variation remains unexplained. No independent human validation is claimed.

### Reproduce the table and figures

From the repository root, install the [D5 requirements](../../D5/requirements.txt). Run the first command with the saved aggregate files and the PR #17 comparison. The second also checks a separate validation run. Substitute the path to the other checkout. Neither command trains models or reads respondent records.

```bash
python report/D5/reproduce.py --execution D5/execution
python report/D5/reproduce.py --execution D5/execution --rerun-results /path/to/other/D5/results
```

### Contributions and disclosure

Legacywave1 leads the D5 analysis and first draft. andy111222 leads integration, checks and slides with their partner. These are assigned roles. Each member should record their actual contributions and AI use after review. OpenAI ChatGPT and Codex assisted with code, aggregate checks, literature verification, drafting, figures and slides. Keep signatures, identifiers, credentials and confidential peer forms outside the repository. Confirm integration and merge before closure.
