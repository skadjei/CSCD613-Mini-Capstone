# D2 · Stage 5 · MEPS spending bands, related work and datasets

[Board issue #13](https://github.com/skadjei/CSCD613-Mini-Capstone/issues/13) · [D2 study](../../D2/) · [Slides](../../slides/D2/) · [Report guide](../README.md)

**Owners:** bbnoni (dataset analysis and first draft) and cinccinati (shared deliverable, evidence check and slides). Both present.

## Part A · D2 only

| Deliverable | File |
|---|---|
| Write-up (problem, two annotated references, dataset description, cohort, target treatments, results, limitations) | [D2_PartA_Contribution.docx](D2_PartA_Contribution.docx) · [Markdown copy](D2_PartA_Contribution.md) |
| Editable results table (validation mean ± SD, test, cut points and counts, errors crossing two bands, binning, continuous vs binned and balancing tests) | [D2_results_table.xlsx](D2_results_table.xlsx) |
| Captioned figures with sources | [figures/](figures/) (captions below) |
| Study slides with speaker notes | [slides/D2/D2_study_slides.pptx](../../slides/D2/D2_study_slides.pptx) |

**Provisional results:** none. Every D2 number comes from the saved Stage 2–4 runs, and the D2 Stages 3–4 card is Done. The p-values are somewhat optimistic because repeated CV folds overlap. Survey weights were not used.

## Part B · Whole project (D1–D5) · Chapters 2–3

| Deliverable | File |
|---|---|
| Editable Chapters 2–3 (themed related work, comparison table, research gaps, five-row dataset table, one captioned exploratory figure per dataset, count reconciliation) | [Chapters_2_3_Related_Work_and_Datasets.docx](Chapters_2_3_Related_Work_and_Datasets.docx) · [Markdown copy](Chapters_2_3_Related_Work_and_Datasets.md) |
| Checked bibliography (APA 7): 17 distinct literature references plus 5 dataset citations | [bibliography.md](bibliography.md) |
| Five-row dataset table (also a sheet in the workbook) | [dataset_table_D1_D5.csv](dataset_table_D1_D5.csv) |
| Slides 4–5 on dataset choices and spending, with speaker notes | [slides/D2/Slides_4_5_datasets.pptx](../../slides/D2/Slides_4_5_datasets.pptx) |

**Hand-offs:** the chapter files go to D3 (#14) for report compilation, and the numbered slides with notes go to D4 (#15).

### Missing contributions (as of 2 January 2027)

D5 (#16) confirmed its row on 2 January. The Part A contributions from D1 (#12), D3 (#14) and D4 (#15) were not yet posted. I drafted their rows, references and figures from the evidence in their folders. Each pair should confirm the following:

| Pair | Please confirm |
|---|---|
| D1 | References: van Klompenburg et al. (2020) and Paudel et al. (2021). Also the dataset row and Figure 3.1 |
| D3 | References: Kansagara et al. (2011) and Strack et al. (2014). Also how weight, medical specialty and payer code were handled, and the dataset row |
| D4 | References: Khosravi & Alavipanah (2019) and Belgiu & Drăguţ (2016). Also the dataset row |
| D5 | Confirmed in #16 (PR #20): dataset row, both references and the citation year (Thieu, 2026). D5 Stages 3–4 are complete. See [the reconciliation](../../D5/validation/README.md) |

## Figures

| File | Caption | Source |
|---|---|---|
| [D2_fig_target_distribution.png](figures/D2_fig_target_distribution.png) | TOTEXP22 for 17,909 adults, raw (clipped at $50,000) and log(1 + US$). 14.5% spent $0, and the top 5% account for 44.7% of spending | [Stage 2 notebook §6](../../D2/D2_Medical_Expenditure_Preprocessing.ipynb) |
| [D2_fig_binning_comparison.png](figures/D2_fig_binning_comparison.png) | Training class counts and cut points on the log scale: equal frequency ($764 / $5,077) vs K-means ($25 / $2,474) | [d2_results/figures](../../D2/d2_results/figures/binning_comparison.png) |
| [D2_fig_test_confusion_matrix.png](figures/D2_fig_test_confusion_matrix.png) | Test confusion matrix of the chosen model: Low recall 42%, High recall 73%, 103 of 3,582 adults two bands off | [results/stage4](../../D2/results/stage4/test_confusion_matrix.png) |
| [D2_fig_far_errors.png](figures/D2_fig_far_errors.png) | Validation errors that cross two bands: 2.5–4.0% with K-means vs 7.3–7.9% with equal frequency | [error_types_adjacent_vs_far.csv](../../D2/results/stage4/error_types_adjacent_vs_far.csv) |
| [D2_fig_target_approaches.png](figures/D2_fig_target_approaches.png) | Validation macro-F1 and ordinal MAE (mean ± SD) for classifiers and regress-then-bin under both binnings | [cv_metrics_mean_sd.csv](../../D2/results/stage4/cv_metrics_mean_sd.csv) |
| [D1_fig_yield_skew_persistence.png](figures/D1_fig_yield_skew_persistence.png) | D1: yield is skewed and bimodal, and 79% of country-crop-years change by less than 10% from the previous year | FAOSTAT QCL Africa, rebuilt with `D1/d1_models.load_panel` |
| [D5_fig_label_prevalence.png](figures/D5_fig_label_prevalence.png) | D5: condition prevalence in the 150,000-person sample, from 4.7% (kidney disease) to 43.3% (hypertension) | [label_audit.csv](../../D5/results/stage3/label_audit.csv) |

Chapter 3 also uses the D3 pair's [rates_missing.png](../../D3/results/rates_missing.png) and the D4 pair's [D4_Class_Distribution.png](../../D4/results/D4_Class_Distribution.png) without changes.

## Reproduce

From the repository root, run these two commands:

```bash
python report/D2/make_figures.py path/to/Production_Crops_Livestock_E_Africa.zip   # the zip is needed only for the D1 figure
python report/D2/build_documents.py                                               # Word, Markdown, Excel and PowerPoint files
```

Tested with Python 3.9.6, pandas 2.3.3, matplotlib 3.9.4, python-docx 1.2.0, python-pptx 1.0.2 and openpyxl 3.1.5. The scripts read only aggregate CSVs and figures that are already in the repository. No person-level data, IDs, signatures or peer forms are stored here.

## Review record

| Check | Reviewer | Status |
|---|---|---|
| Figures checked against the saved runs | cinccinati | Approved in PR #18 |
| References checked | cinccinati | Approved in PR #18 |
| Chapter 3 rows and references | D1, D3, D4 | Awaiting confirmation. D5 confirmed in #16 |
| Chapters sent to D3 (#14); slides sent to D4 (#15) | bbnoni | PR #18 merged. Confirm inclusion in both final files |

**AI assistance:** this material was drafted with the assistance of Claude (Anthropic), an AI assistant, from the group's saved results. Each reference was checked against its publisher, DOI or repository record on 2 January 2027. It will be listed in the report appendix.

### Integration notes

[PR #18](https://github.com/skadjei/CSCD613-Mini-Capstone/pull/18) records the partner approval. D3 can use the [setup and notebooks](../../D2/README.md), [split protocol](../../D2/results/stage3/split_procedure.json), [selection effects](../../D2/results/stage4/wilcoxon_all_vs_selected.csv) and [weighting effects](../../D2/results/stage4/wilcoxon_untreated_vs_balanced.csv). D4 should use slides 4–5 in the combined deck and draw on the study slides for supporting details. Codex assisted with review and these integration edits.
