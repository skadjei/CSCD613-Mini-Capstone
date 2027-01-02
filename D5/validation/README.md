# D5 | Validation and statistical reconciliation

**Reporting decision.** Retain the [approved results](../results/stage4/) and their original p-values. In Stage 5 describe the three undersampling comparisons below as sensitive to the run. The direction of each mean macro-F1 difference held, but significance at 5% did not persist across both runs. Do not combine the two sets of folds or select the smaller p-value.

Boosting with all inputs and the original distribution led both runs with mean validation macro-F1 **0.500588**. All seven metrics matched across ten folds for that configuration. The holdout stayed closed.

## Why the three decisions changed

The five learners were ranked within each of ten matched folds, with rank 1 assigned to the highest macro-F1. All four Friedman tests passed the Holm gate in both runs. The Nemenyi critical difference was 1.928828 ranks. A one-place swap in one fold changes each affected learner’s average rank by 0.1, enough to move a gap from 1.9 to 2.0.

| Undersampled panel | Pair | Approved gap → rerun | Approved p → rerun | Higher mean in both |
|---|---|---:|---:|---|
| All inputs | Logistic vs Boosting | 1.9 → 2.0 | 0.055868 → 0.037696 | Boosting |
| All inputs | Tree vs Forest | 1.9 → 2.0 | 0.055868 → 0.037696 | Forest |
| Selected inputs | Tree vs Forest | 2.1 → 1.9 | 0.024841 → 0.055868 | Forest |

- **All inputs, r1_f3.** Forest rose from third to second (0.497251 → 0.498652), displacing Logistic (0.497399 → 0.497405). This widened both gaps by 0.1.
- **Selected inputs, r2_f3 and r2_f5.** Forest slipped from first to second behind Boosting twice. Its scores moved from 0.492921 to 0.492776 and from 0.495562 to 0.495439. The Tree–Forest gap shrank by 0.2.
- **Original distribution.** Opposing Forest and Logistic rank swaps in r1_f1 and r1_f3 cancelled out. No decisions changed in either original-distribution panel.

Independent recalculation from fold scores confirmed all 40 rank gaps and p-values per run. The 37 other decisions agreed, as did all Friedman gate and Holm-adjusted Wilcoxon decisions. The three affected Forest fits kept the same tuning candidate but had changed decision thresholds. The cause of the underlying score differences remains unconfirmed. A Python patch difference alone does not establish a cause.

## Evidence and scope

Codex ran an AI-assisted check on 2 January 2027 from commit 14d299b. Human sign-off remains pending. Fresh kernels ran preprocessing, training and evaluation with preinstalled pinned dependencies, CPython 3.12.13 (approved run 3.12.16), five workers, one thread per worker and D5_FINAL_TEST=0. The BRFSS parquet SHA-256 was 86999978cb1f214afbe107dd7bed43fc70c65016b885861ef072359a3f6c3e4b.

At absolute tolerance 1e-10 the new validation matched the [earlier three-worker rerun](../execution/) on 200 fold rows, 20 summaries and 1,200 label rows. Against the approved run, 69 fold rows, 15 summaries and 290 label rows differed. The largest change in mean macro-F1 was 0.0002935. Times are excluded. Stage 4 reproduces the same 200 Stage 3 rows from predictions, so count them once.

## Reproduce the check

From the repository root with [D5 dependencies](../requirements.txt) installed, run `python D5/validation/check_ranks.py`. This read-only check uses the approved and rerun fold scores, recalculates Friedman statistics, checks the recorded Holm gates and recomputes every Nemenyi comparison. It prints the rank changes. No raw survey data is needed for this check.

- [Three changed comparisons](nemenyi_changes.csv) · [Rerun Nemenyi table](rerun_nemenyi.csv) · [Rerun Friedman table](rerun_friedman.csv)
- [Fold scores](fold_scores.csv) · [Evaluation](metrics_by_fold.csv) · [Summary](summary.csv) · [Label comparisons](per_label_by_fold.csv) · [Check log](evidence_log.txt)
- [Executed training](D5_Stage3_Model_Training.ipynb) · [Executed evaluation](D5_Stage4_Evaluation.ipynb)

For fresh training, follow the [D5 setup](../README.md) using a separate clean copy and the original notebooks in D5. Keep the approved output directory intact and the holdout disabled. The executed copies here are for inspection. No individual records or predictions are included.
