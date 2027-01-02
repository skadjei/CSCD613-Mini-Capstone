# Chapters 2–3 · Related work and datasets

**CSCD 613 Mini Capstone · Group report draft · Led by D2 (bbnoni and cinccinati), board issue #13**

> Draft for the chapter integration (D3, #14). Built from the Part A material available on 2 January 2027 and from each pair's repository evidence. D5 (#16) has confirmed its row and references; Part A contributions from D1 (#12), D3 (#14) and D4 (#15) had not yet been posted, so their rows and the two references per pair were proposed by D2 and must be confirmed by those pairs. See the 'Missing contributions' table at the end.

## 2. Related work

This chapter reviews prior studies on the five prediction problems and on the techniques shared by all five studies. It is organised by theme rather than by dataset: health care prediction, agricultural prediction, target design, feature selection, class imbalance and model evaluation. Each theme ends with the gap this project addresses.

### 2.1 Prediction in health care

Cost prediction. Bertsimas et al. (2008) predicted next-year health care costs for more than 800,000 insured members using classification trees and clustering, and found that the pattern of past costs was the strongest single predictor; medical information mainly helped for high-cost members. Yang et al. (2018) showed, on state Medicaid data, that expenditures are strongly correlated over time and that machine-learning models can forecast the costs of high-cost, high-need patients. Both studies rely on previous claims and spending. D2 asks a harder question: how well can a person's spending band be predicted from survey characteristics alone, with every spending and utilisation variable excluded as leakage.

Hospital readmission. In a systematic review of 26 validated readmission models, Kansagara et al. (2011) concluded that most had poor predictive ability, with only a few suitable for flagging high-risk patients early. Strack et al. (2014) assembled the Diabetes 130-US Hospitals database used by D3 and analysed about 70,000 first encounters; HbA1c was measured in only 18.4% of admissions, and its association with readmission depended on the primary diagnosis. Their analysis was explanatory (logistic regression on first encounters). D3 uses the same source predictively, keeps all eligible encounters with patient-grouped splits and evaluates with average precision, which suits a rare outcome (Saito & Rehmsmeier, 2015).

Chronic conditions from surveys. Xie et al. (2019) built six classifiers for type 2 diabetes on 138,146 respondents of the 2014 Behavioral Risk Factor Surveillance System (BRFSS), reaching AUCs of 0.72–0.79. Like most survey studies they modelled one condition at a time, although chronic conditions co-occur. Multilabel learning predicts a set of labels per person; Zhang and Zhou (2014) review the main algorithm families and note that Binary Relevance, one classifier per label, is simple and scalable but ignores label dependence. D5 applies these methods to six conditions in harmonised BRFSS 2021 and 2023 data (Thieu, 2026).

### 2.2 Prediction in agriculture

Crop yield. van Klompenburg et al. (2020) reviewed 50 machine-learning yield studies and found that temperature, rainfall and soil type were the most common inputs and neural networks the most common models. Paudel et al. (2021) designed a reusable machine-learning baseline for large-scale regional yield forecasting in Europe, motivated by operational systems that still rely on simpler methods. Most studies use weather and soil data and rarely report a naive persistence forecast. D1 forecasts African country-level yields from FAOSTAT history alone (FAO, 2025) and tests every learner against last year's yield.

Crop mapping. Khosravi and Alavipanah (2019) mapped crops with stacked random forests on bi-temporal optical and radar features, the same sensor fusion used in the D4 dataset, and reported fewer mixed-pixel errors than single-forest maps. Belgiu and Drăguţ (2016) review random forests in remote sensing: they cope well with many correlated features, but results depend on how training samples are drawn. Pixel-level random splits can therefore overstate accuracy for new fields, a limitation D4 reports explicitly.

### 2.3 Target design: discretisation and forecasting

Dougherty et al. (1995) compared unsupervised binning (equal width, equal frequency) with supervised discretisation and showed that the choice of cut points changes classifier performance. Their work concerns input features; D2 applies the same question to the target, comparing equal-frequency bins with bins learned by K-means on log spending, and keeps a continuous regress-then-bin benchmark. For time-ordered data, Tashman (2000) recommends rolling-origin out-of-sample evaluation instead of random splits, which D1 adopts.

### 2.4 Feature selection

Guyon and Elisseeff (2003) distinguish filter, wrapper and embedded methods and warn that selection must be validated on data not used to choose the features. All five studies pair two methods from different families (for example, mutual information with L1 regularisation or random-forest importance) and refit them inside every training fold, then report selection stability.

### 2.5 Class imbalance

SMOTE (Chawla et al., 2002) creates synthetic minority examples by interpolating between neighbours, and class weighting changes the cost of errors without new data. Saito and Rehmsmeier (2015) show that precision-recall measures are more informative than ROC curves when positives are rare. D3 (11.4% positive) compares SMOTENC with the original data; D4 (74.8 : 1) compares SMOTE and class weights; D2 (3.15 : 1) tests class weights; D5 compares original and rebalanced label frequencies.

### 2.6 Tuning and model comparison

Random search finds good hyperparameters with fewer trials than grid search (Bergstra & Bengio, 2012), which allows equal, modest budgets for every learner. Demšar (2006) recommends the Friedman test with Nemenyi post-hoc comparisons and critical-difference diagrams for comparing several classifiers; this project applies them per dataset over repeated folds or forecast years, with paired Wilcoxon tests, Holm correction and effect sizes for specific contrasts.

### 2.7 Summary of prior studies


| Study | Domain · data | Methods | Metrics | Weakness or gap | Used for |
|---|---|---|---|---|---|
| Bertsimas et al. (2008) | Health cost · insurance claims, >800,000 members | Classification trees, clustering | Out-of-sample accuracy on cost groups | Needs prior cost history; fixed cost groups | D2 |
| Yang et al. (2018) | Health cost · state Medicaid | Temporal analysis, ML forecasts | Forecast error | One insurer; high-cost tail only | D2 |
| Kansagara et al. (2011) | Readmission · review of 26 models | Systematic review | Discrimination (C statistic) | Most models poor; few usable early | D3 |
| Strack et al. (2014) | Readmission · 130 US hospitals | Logistic regression | Association (odds) | Explanatory, first encounters only | D3 |
| Xie et al. (2019) | Diabetes · BRFSS 2014, 138,146 adults | Six classifiers | AUC 0.72–0.79 | One condition at a time | D5 |
| Zhang & Zhou (2014) | Multilabel learning · review | 8 algorithm families | Multilabel metrics | Binary Relevance ignores label links | D5 |
| van Klompenburg et al. (2020) | Crop yield · review of 50 studies | Systematic review | RMSE, R² and others | Weather-heavy inputs; few naive baselines | D1 |
| Paudel et al. (2021) | Crop yield · European regions | ML baseline workflow | Forecast error | Europe only; needs weather inputs | D1 |
| Khosravi & Alavipanah (2019) | Crop mapping · bi-temporal optical and radar | Stacked random forests | Mixed-pixel errors, accuracy | Not tested on new regions | D4 |
| Belgiu & Drăguţ (2016) | Remote sensing · review | Random forests | Accuracy | Sensitive to training sampling | D4 |
| Dougherty et al. (1995) | Methods · discretisation | Equal-frequency, entropy binning | Accuracy | Inputs only, not targets | D2 |
| Tashman (2000) | Methods · forecasting | Rolling-origin evaluation | Out-of-sample error | General guidance | D1 |

### 2.8 Research gaps addressed

- Prior cost and yield studies lean on rich historical or weather inputs; D1 and D2 measure what history-only or survey-only inputs can achieve, against explicit baselines.
- Readmission and chronic-disease studies often use single outcomes, first encounters or ROC-based metrics; D3 and D5 use patient-grouped or multilabel designs with metrics suited to rare outcomes.
- Remote-sensing accuracy is often reported from pixel-level random splits; D4 states the spatial limitation and the need for field-level tests.
- Across all five problems, the project applies one protocol: in-fold preprocessing and selection, equal tuning budgets, repeated evaluation and non-parametric statistical comparison (Demšar, 2006).

## 3. Datasets

The five datasets cover two domains, health care (D2, D3, D5) and agriculture (D1, D4), and five task types required by the brief. All are real, publicly documented sources. Table 3.1 summarises them and separates raw, eligible (filtered) and sampled counts; Sections 3.1–3.5 explain why each dataset fits its task and give one exploratory finding.


|  | D1 · Crop yield | D2 · Spending bands | D3 · Readmission | D4 · Crop mapping | D5 · Chronic conditions |
|---|---|---|---|---|---|
| Domain | Agriculture | Healthcare | Healthcare | Agriculture | Healthcare |
| Task | Regression: one-year-ahead crop yield | Binned regression: annual spending band (Low / Medium / High) | Imbalanced binary classification: readmission within 30 days | Multiclass classification and big data: seven crop types | Multilabel classification: six chronic conditions |
| Source | FAO FAOSTAT Crops and Livestock Products (QCL), Africa bulk file | AHRQ Medical Expenditure Panel Survey (MEPS) HC-243, 2022 Full-Year Consolidated File | UCI Diabetes 130-US Hospitals for Years 1999–2008 (doi:10.24432/C5230J) | UCI Crop Mapping Using Fused Optical-Radar Data Set (Winnipeg, Canada; RapidEye and UAVSAR) | Harmonized Chronic Disease Data (HCDD) v0.2.2, V. Thieu; BRFSS 2021 and 2023 file |
| Licence | CC BY 4.0 | Public-use file under the MEPS data-use terms (no re-identification) | CC BY 4.0 | CC BY 4.0 (UCI) | CC BY 4.0 |
| Period | 2000–2024 (history); modelling 2005–2021, test 2022–2024 | Calendar year 2022 (released 2024) | 1999–2008 hospital encounters | Two acquisition dates, 5 and 14 July 2012 | Survey years 2021 and 2023 |
| Raw | 14,750 file rows (wide: one row per country × item × element, years as columns) | 22,431 persons × 1,420 variables | 101,766 encounters, 47 source features plus identifiers and outcome | 325,834 pixel records × 174 features | 1,092,329 rows in HCDD; 872,016 in the BRFSS 2021/2023 extract used |
| Eligible | 43,136 country-crop-years (56 countries, 138 crops) after removing regional and aggregate items, rows with zero harvested area and 192 rows without a previous-year yield | 17,909 adults (removed 4,327 aged under 18 and 195 without a valid end-of-year age); no rows removed in cleaning | 99,343 encounters after excluding 1,652 deaths and 771 hospice discharges | 325,770 after removing 64 rows in 32 identical-predictor pairs with conflicting labels | 673,895 respondents with all six labels known (198,121 excluded) |
| Sampled | No sampling; train 36,501 (2005–2021), test 6,635 (2022–2024) | No sampling; 80/20 stratified split: train 14,327, test 3,582 | No sampling; patient-grouped holdout 19,599, development 79,744 (grouped 5-fold CV × 2) | No sampling; stratified 80/20: development 260,616, holdout 65,154 | Simple random sample of 150,000 (seed 42): development 120,000, holdout 30,000 |
| Predictors | 8: six numeric history features (last year's yield, trend, 3-year volatility, previous log area, area growth, year) and two categorical (country, crop) | 20: 3 numeric, 3 ordinal (1–5), 6 nominal, 8 binary diagnoses (37 model columns after encoding); 291 spending, payment and use columns excluded as leakage | 42–44 usable inputs per fold (numeric utilisation counts; categorical demographics, admission codes, diagnoses, 23 medication indicators); 15 selected per fold by MI or RF | 174 numeric: radar polarimetric and optical spectral, index and texture features; 20 selected per fold (ANOVA + RF ranks) | 12: age and physical-unhealthy days (numeric); sex, education, income, smoking, alcohol, activity, insurance, usual care, cost barrier, general health (categorical) |
| Target | Yield_kg_ha, yield in the same year (kg/ha) | TOTEXP22, total 2022 health care expenditure (US$), binned into three ordered bands inside each training fold | readmitted: <30 days = 1; >30 or NO = 0 | label, one of corn, peas, canola, soybeans, oats, wheat, broadleaf | Six binary labels: diabetes, hypertension, kidney disease, depression, high cholesterol, obesity |
| Missingness | Target complete; <0.5% in three history features (training-fold median imputation) | Target complete; 0.55% of predictor cells (max 1.13%, HIBPDX); 3.46% of adults have ≥1 gap (median / mode imputation in-fold) | weight 96.9%, medical_specialty 48.9%, payer_code 39.7%, race 2.2%, diag_3 1.4%; laboratory 'not tested' kept as its own level | None (0 missing or non-finite values); 61 extreme EVI values flagged, kept | 4.23% of label cells before the complete-label rule; 2.28% of predictor cells (imputed in-fold) |
| Distribution | Right-skewed (skewness 4.05; −0.11 after log1p), bimodal by crop group; crop explains 58% of variance; 79% of rows change by <10% from last year | Median $2,172, mean $8,712; 14.5% spent $0; top 5% account for 44.7% of spending; skewness 17.4 (−1.08 after log1p) | 11,314 positives (11.39%), about 7.8 : 1 | Wheat 26.11% to broadleaf 0.35% (74.8 : 1) | Prevalence 4.7% (kidney disease) to 43.3% (hypertension); 1.59 labels per person; 64 label sets; 23.9% have none |
| Rationale | Long public panel for a continuous target; food-security relevance for African countries; tests ML against the persistence forecast | Nationally representative survey with a continuous, highly skewed target that suits the brief's binned-regression task | Real clinical records with a rare, costly outcome: the group's imbalance study | Largest dataset (about 56.7 million values) for the big-data and multiclass requirements | Large population survey where conditions co-occur, suited to the multilabel task |

Table 3.1. The five datasets. Raw = rows as acquired; Eligible = rows after the study's inclusion rules; Sampled = rows used for modelling and their split. Sources: each study's README and results folder (links in report/D2/dataset_table_D1_D5.csv).

### 3.1 D1 · FAOSTAT crop yield (agriculture, regression)

FAOSTAT is the official international record of crop area, production and yield, with a long annual history for every African country (FAO, 2025). One-year-ahead yield is a continuous target, and the panel structure allows a strict rolling-origin evaluation (Tashman, 2000). Only history-based inputs are used; same-year production and area are excluded because they define yield.


![Figure 3](figures/D1_fig_yield_skew_persistence.png)

*Figure 3.1. D1 · Yield across 43,136 country-crop-years (log10 scale, left) and the year-on-year log change (right). Finding: yield is skewed and bimodal by crop group, but 79% of rows change by less than 10% from the previous year, so last year's yield is a strong baseline. Source: FAOSTAT QCL Africa; plotted by report/D2/make_figures.py.*

### 3.2 D2 · MEPS 2022 health care spending (health care, binned regression)

MEPS is a nationally representative US household survey linked to provider records, with complete annual spending for every respondent (AHRQ, 2024). TOTEXP22 is continuous and extremely skewed, which makes the choice of bins a real design question. The 17,909 adults provide enough data for nested cross-validation while keeping training fast.


![Figure 3](figures/D2_fig_target_distribution.png)

*Figure 3.2. D2 · Adult spending in 2022, raw and log(1 + US$). Finding: 14.5% spent $0 and the top 5% account for 44.7% of spending; on the log scale a spike at $0 sits beside a bell-shaped body, which motivates log-scale K-means bands. Source: https://github.com/skadjei/CSCD613-Mini-Capstone/blob/main/D2/d2_results/figures/target_distribution.png.*

### 3.3 D3 · Diabetes 130-US hospitals (health care, imbalanced classification)

The database records ten years of encounters for patients with diabetes across 130 US hospitals (Clore et al., 2014; Strack et al., 2014). Early readmission is uncommon (11.4%) and costly, so it fits the imbalance task. Repeated visits by the same patient require patient-grouped splits.


![Figure 3](../../D3/results/rates_missing.png)

*Figure 3.3. D3 · Early readmission rate by age band, prior inpatient visits and number of medications, and missingness by variable. Finding: the readmission rate rises steeply with prior inpatient visits (from about 9% to over 60%), while weight, medical specialty and payer code are largely missing. Source: https://github.com/skadjei/CSCD613-Mini-Capstone/blob/main/D3/results/rates_missing.png (D3 pair).*

### 3.4 D4 · Winnipeg optical-radar crop mapping (agriculture, multiclass and big data)

The dataset fuses RapidEye optical and UAVSAR radar measurements for 325,834 pixels on two dates in July 2012 ("Crop Mapping Using Fused Optical-Radar Data Set," 2020). With 174 features and seven crops it is the project's big-data and multiclass study; its 74.8 : 1 class ratio also tests balancing.


![Figure 3](../../D4/results/D4_Class_Distribution.png)

*Figure 3.4. D4 · Crop records in the cleaned dataset (325,770). Finding: wheat, canola and soybeans make up 72% of records, while peas (1.10%) and broadleaf (0.35%) are rare. Source: https://github.com/skadjei/CSCD613-Mini-Capstone/blob/main/D4/results/D4_Class_Distribution.png (D4 pair).*

### 3.5 D5 · Harmonized BRFSS chronic conditions (health care, multilabel)

HCDD harmonises the CDC BRFSS questionnaires into consistent condition labels (Thieu, 2026). Each respondent can report several of six conditions, which makes it a natural multilabel task, and the survey's size allows a 150,000-person random sample with complete labels.


![Figure 3](figures/D5_fig_label_prevalence.png)

*Figure 3.5. D5 · Share of the 150,000 sampled respondents reporting each condition. Finding: prevalence ranges from 4.7% (kidney disease) to 43.3% (hypertension), and respondents report 1.59 conditions on average, so rare labels need attention. Source: https://github.com/skadjei/CSCD613-Mini-Capstone/blob/main/D5/results/stage3/label_audit.csv; plotted by report/D2/make_figures.py.*

### 3.6 Reconciling acquisition and modelling counts

- D1: the Stage 1 form gave '5,000+' rows; the Africa file has 14,750 wide rows, reshaped into 43,136 eligible country-crop-years.
- D2: 22,431 persons acquired; 17,909 adults modelled; no sampling.
- D3: 101,766 encounters acquired; 99,343 eligible; the independent replication's holdout differs (19,870 vs 19,599) because of a scikit-learn version change and is reported separately.
- D4: 325,834 acquired; 325,770 after removing conflicting duplicates.
- D5: 1,092,329 HCDD rows at acquisition; 872,016 in the BRFSS 2021/2023 file; 673,895 eligible; 150,000 sampled.

## Missing contributions and confirmations


| Pair | Needed for Chapters 2–3 | Status on 2 Jan 2027 |
|---|---|---|
| D1 (#12) | Confirm two references (van Klompenburg et al., 2020; Paudel et al., 2021), dataset row and Figure 3.1 | Part A not yet posted; drafted from D1 results |
| D2 (#13) | Own row, references and figures | Supplied (Part A) |
| D3 (#14) | Confirm references (Kansagara et al., 2011; Strack et al., 2014), missing-data handling for weight, specialty and payer code, dataset row | Part A not yet posted; drafted from D3 results |
| D4 (#15) | Confirm references (Khosravi & Alavipanah, 2019; Belgiu & Drăguţ, 2016), licence, dataset row | Part A not yet posted; drafted from D4 results |
| D5 (#16) | References (Xie et al., 2019; Zhang & Zhou, 2014), HCDD citation year, dataset row | D5 confirmed its row and references in #16. PR #22 reconciles the statistical differences. |

## References

Agency for Healthcare Research and Quality. (2024). *MEPS HC-243: 2022 full year consolidated data file* [Data set]. U.S. Department of Health and Human Services. https://meps.ahrq.gov/mepsweb/data_stats/download_data_files_detail.jsp?cboPufNumber=HC-243

Belgiu, M., & Drăguţ, L. (2016). Random forest in remote sensing: A review of applications and future directions. *ISPRS Journal of Photogrammetry and Remote Sensing, 114*, 24–31. https://doi.org/10.1016/j.isprsjprs.2016.01.011

Bergstra, J., & Bengio, Y. (2012). Random search for hyper-parameter optimization. *Journal of Machine Learning Research, 13*, 281–305.

Bertsimas, D., Bjarnadóttir, M. V., Kane, M. A., Kryder, J. C., Pandey, R., Vempala, S., & Wang, G. (2008). Algorithmic prediction of health-care costs. *Operations Research, 56*(6), 1382–1392. https://doi.org/10.1287/opre.1080.0619

Chawla, N. V., Bowyer, K. W., Hall, L. O., & Kegelmeyer, W. P. (2002). SMOTE: Synthetic minority over-sampling technique. *Journal of Artificial Intelligence Research, 16*, 321–357. https://doi.org/10.1613/jair.953

Clore, J., Cios, K., DeShazo, J., & Strack, B. (2014). *Diabetes 130-US hospitals for years 1999–2008* [Data set]. UCI Machine Learning Repository. https://doi.org/10.24432/C5230J

*Crop mapping using fused optical-radar data set* [Data set]. (2020). UCI Machine Learning Repository. CC BY 4.0. https://doi.org/10.24432/C5G89D

Demšar, J. (2006). Statistical comparisons of classifiers over multiple data sets. *Journal of Machine Learning Research, 7*, 1–30.

Dougherty, J., Kohavi, R., & Sahami, M. (1995). Supervised and unsupervised discretization of continuous features. In A. Prieditis & S. Russell (Eds.), *Machine Learning: Proceedings of the Twelfth International Conference* (pp. 194–202). Morgan Kaufmann. https://doi.org/10.1016/B978-1-55860-377-6.50032-3

Food and Agriculture Organization of the United Nations. (2025). *FAOSTAT: Crops and livestock products (QCL)* [Data set]. CC BY 4.0. https://www.fao.org/faostat/en/#data/QCL

Guyon, I., & Elisseeff, A. (2003). An introduction to variable and feature selection. *Journal of Machine Learning Research, 3*, 1157–1182.

Kansagara, D., Englander, H., Salanitro, A., Kagen, D., Theobald, C., Freeman, M., & Kripalani, S. (2011). Risk prediction models for hospital readmission: A systematic review. *JAMA, 306*(15), 1688–1698. https://doi.org/10.1001/jama.2011.1515

Khosravi, I., & Alavipanah, S. K. (2019). A random forest-based framework for crop mapping using temporal, spectral, textural and polarimetric observations. *International Journal of Remote Sensing, 40*(19), 7221–7251. https://doi.org/10.1080/01431161.2019.1601285

Paudel, D., Boogaard, H., de Wit, A., Janssen, S., Osinga, S., Pylianidis, C., & Athanasiadis, I. N. (2021). Machine learning for large-scale crop yield forecasting. *Agricultural Systems, 187*, 103016. https://doi.org/10.1016/j.agsy.2020.103016

Saito, T., & Rehmsmeier, M. (2015). The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets. *PLOS ONE, 10*(3), e0118432. https://doi.org/10.1371/journal.pone.0118432

Strack, B., DeShazo, J. P., Gennings, C., Olmo, J. L., Ventura, S., Cios, K. J., & Clore, J. N. (2014). Impact of HbA1c measurement on hospital readmission rates: Analysis of 70,000 clinical database patient records. *BioMed Research International, 2014*, 781670. https://doi.org/10.1155/2014/781670

Tashman, L. J. (2000). Out-of-sample tests of forecasting accuracy: An analysis and review. *International Journal of Forecasting, 16*(4), 437–450. https://doi.org/10.1016/S0169-2070(00)00065-0

Thieu, V. (2026). *Harmonized Chronic Disease Data (HCDD)* (Version 0.2.2) [Data set]. Zenodo. CC BY 4.0. https://doi.org/10.5281/zenodo.24987430

van Klompenburg, T., Kassahun, A., & Catal, C. (2020). Crop yield prediction using machine learning: A systematic literature review. *Computers and Electronics in Agriculture, 177*, 105709. https://doi.org/10.1016/j.compag.2020.105709

Xie, Z., Nikolayeva, O., Luo, J., & Li, D. (2019). Building risk prediction models for type 2 diabetes using machine learning techniques. *Preventing Chronic Disease, 16*, E130. https://doi.org/10.5888/pcd16.190109

Yang, C., Delcher, C., Shenkman, E., & Ranka, S. (2018). Machine learning approaches for predicting high cost high need patient expenditures in health care. *BioMedical Engineering OnLine, 17*(Suppl 1), 131. https://doi.org/10.1186/s12938-018-0568-3

Zhang, M.-L., & Zhou, Z.-H. (2014). A review on multi-label learning algorithms. *IEEE Transactions on Knowledge and Data Engineering, 26*(8), 1819–1837. https://doi.org/10.1109/TKDE.2013.39
