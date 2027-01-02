"""Builds the D2 Stage 5 deliverables (Part A and Part B) from the aggregate results in the repository.
Run from the repository root after make_figures.py:   python report/D2/build_documents.py
Outputs: editable Word files (Times New Roman 12 pt, 1.5 spacing, 1-inch margins), Markdown copies,
an Excel workbook with the editable tables, CSV copies and two PowerPoint decks with speaker notes."""
from pathlib import Path
import re
import pandas as pd
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from pptx import Presentation
from pptx.util import Inches as PI, Pt as PP
from pptx.dml.color import RGBColor as PRGB

ROOT = Path(__file__).resolve().parents[2]
REP, SLI = ROOT / "report" / "D2", ROOT / "slides" / "D2"
FIG = REP / "figures"
SLI.mkdir(parents=True, exist_ok=True)
GH = "https://github.com/skadjei/CSCD613-Mini-Capstone/blob/main/"
R2 = ROOT / "D2" / "results"

# ------------------------------------------------------------------ tables from saved runs
cv = pd.read_csv(R2 / "stage4/cv_metrics_mean_sd.csv")
test = pd.read_csv(R2 / "stage4/final_test_scores.csv")
cuts = pd.read_csv(R2 / "stage4/cut_points_and_class_counts.csv")
far = pd.read_csv(R2 / "stage4/error_types_adjacent_vs_far.csv")
binw = pd.read_csv(R2 / "stage4/binning_comparison.csv")
cvb = pd.read_csv(R2 / "stage4/continuous_vs_binned.csv")
bal = pd.read_csv(R2 / "stage4/wilcoxon_untreated_vs_balanced.csv")
cls = pd.read_csv(ROOT / "D2/d2_results/class_distribution.csv")

DATASETS = pd.DataFrame([
    dict(Dataset="D1", Domain="Agriculture", Task="Regression: one-year-ahead crop yield",
         Source="FAO FAOSTAT Crops and Livestock Products (QCL), Africa bulk file", Licence="CC BY 4.0",
         Period="2000–2024 (history); modelling 2005–2021, test 2022–2024",
         Raw="14,750 file rows (wide: one row per country × item × element, years as columns)",
         Eligible="43,136 country-crop-years (56 countries, 138 crops) after removing regional and aggregate items, rows with zero harvested area and 192 rows without a previous-year yield",
         Sampled="No sampling; train 36,501 (2005–2021), test 6,635 (2022–2024)",
         Predictors="8: six numeric history features (last year's yield, trend, 3-year volatility, previous log area, area growth, year) and two categorical (country, crop)",
         Target="Yield_kg_ha, yield in the same year (kg/ha)",
         Missingness="Target complete; <0.5% in three history features (training-fold median imputation)",
         Distribution="Right-skewed (skewness 4.05; −0.11 after log1p), bimodal by crop group; crop explains 58% of variance; 79% of rows change by <10% from last year",
         Rationale="Long public panel for a continuous target; food-security relevance for African countries; tests ML against the persistence forecast",
         Evidence=GH + "D1/results/stage3/experiment_record.json"),
    dict(Dataset="D2", Domain="Healthcare", Task="Binned regression: annual spending band (Low / Medium / High)",
         Source="AHRQ Medical Expenditure Panel Survey (MEPS) HC-243, 2022 Full-Year Consolidated File",
         Licence="Public-use file under the MEPS data-use terms (no re-identification)",
         Period="Calendar year 2022 (released 2024)",
         Raw="22,431 persons × 1,420 variables",
         Eligible="17,909 adults (removed 4,327 aged under 18 and 195 without a valid end-of-year age); no rows removed in cleaning",
         Sampled="No sampling; 80/20 stratified split: train 14,327, test 3,582",
         Predictors="20: 3 numeric, 3 ordinal (1–5), 6 nominal, 8 binary diagnoses (37 model columns after encoding); 291 spending, payment and use columns excluded as leakage",
         Target="TOTEXP22, total 2022 health care expenditure (US$), binned into three ordered bands inside each training fold",
         Missingness="Target complete; 0.55% of predictor cells (max 1.13%, HIBPDX); 3.46% of adults have ≥1 gap (median / mode imputation in-fold)",
         Distribution="Median $2,172, mean $8,712; 14.5% spent $0; top 5% account for 44.7% of spending; skewness 17.4 (−1.08 after log1p)",
         Rationale="Nationally representative survey with a continuous, highly skewed target that suits the brief's binned-regression task",
         Evidence=GH + "D2/d2_results/class_distribution.csv"),
    dict(Dataset="D3", Domain="Healthcare", Task="Imbalanced binary classification: readmission within 30 days",
         Source="UCI Diabetes 130-US Hospitals for Years 1999–2008 (doi:10.24432/C5230J)", Licence="CC BY 4.0",
         Period="1999–2008 hospital encounters",
         Raw="101,766 encounters, 47 source features plus identifiers and outcome",
         Eligible="99,343 encounters after excluding 1,652 deaths and 771 hospice discharges",
         Sampled="No sampling; patient-grouped holdout 19,599, development 79,744 (grouped 5-fold CV × 2)",
         Predictors="42–44 usable inputs per fold (numeric utilisation counts; categorical demographics, admission codes, diagnoses, 23 medication indicators); 15 selected per fold by MI or RF",
         Target="readmitted: <30 days = 1; >30 or NO = 0",
         Missingness="weight 96.9%, medical_specialty 48.9%, payer_code 39.7%, race 2.2%, diag_3 1.4%; laboratory 'not tested' kept as its own level",
         Distribution="11,314 positives (11.39%), about 7.8 : 1",
         Rationale="Real clinical records with a rare, costly outcome: the group's imbalance study",
         Evidence=GH + "D3/results/cohort.csv"),
    dict(Dataset="D4", Domain="Agriculture", Task="Multiclass classification and big data: seven crop types",
         Source="UCI Crop Mapping Using Fused Optical-Radar Data Set (Winnipeg, Canada; RapidEye and UAVSAR)",
         Licence="CC BY 4.0 (UCI)",
         Period="Two acquisition dates, 5 and 14 July 2012",
         Raw="325,834 pixel records × 174 features",
         Eligible="325,770 after removing 64 rows in 32 identical-predictor pairs with conflicting labels",
         Sampled="No sampling; stratified 80/20: development 260,616, holdout 65,154",
         Predictors="174 numeric: radar polarimetric and optical spectral, index and texture features; 20 selected per fold (ANOVA + RF ranks)",
         Target="label, one of corn, peas, canola, soybeans, oats, wheat, broadleaf",
         Missingness="None (0 missing or non-finite values); 61 extreme EVI values flagged, kept",
         Distribution="Wheat 26.11% to broadleaf 0.35% (74.8 : 1)",
         Rationale="Largest dataset (about 56.7 million values) for the big-data and multiclass requirements",
         Evidence=GH + "D4/results/D4_Class_Distribution.png"),
    dict(Dataset="D5", Domain="Healthcare", Task="Multilabel classification: six chronic conditions",
         Source="Harmonized Chronic Disease Data (HCDD) v0.2.2, V. Thieu; BRFSS 2021 and 2023 file", Licence="CC BY 4.0",
         Period="Survey years 2021 and 2023",
         Raw="1,092,329 rows in HCDD; 872,016 in the BRFSS 2021/2023 extract used",
         Eligible="673,895 respondents with all six labels known (198,121 excluded)",
         Sampled="Simple random sample of 150,000 (seed 42): development 120,000, holdout 30,000",
         Predictors="12: age and physical-unhealthy days (numeric); sex, education, income, smoking, alcohol, activity, insurance, usual care, cost barrier, general health (categorical)",
         Target="Six binary labels: diabetes, hypertension, kidney disease, depression, high cholesterol, obesity",
         Missingness="4.23% of label cells before the complete-label rule; 2.28% of predictor cells (imputed in-fold)",
         Distribution="Prevalence 4.7% (kidney disease) to 43.3% (hypertension); 1.59 labels per person; 64 label sets; 23.9% have none",
         Rationale="Large population survey where conditions co-occur, suited to the multilabel task",
         Evidence=GH + "D5/results/stage3/cohort.json"),
])

# ------------------------------------------------------------------ references (APA 7), verified against the sources
REFS = {
 "AHRQ": "Agency for Healthcare Research and Quality. (2024). *MEPS HC-243: 2022 full year consolidated data file* [Data set]. U.S. Department of Health and Human Services. https://meps.ahrq.gov/mepsweb/data_stats/download_data_files_detail.jsp?cboPufNumber=HC-243",
 "Belgiu": "Belgiu, M., & Drăguţ, L. (2016). Random forest in remote sensing: A review of applications and future directions. *ISPRS Journal of Photogrammetry and Remote Sensing, 114*, 24–31. https://doi.org/10.1016/j.isprsjprs.2016.01.011",
 "Bergstra": "Bergstra, J., & Bengio, Y. (2012). Random search for hyper-parameter optimization. *Journal of Machine Learning Research, 13*, 281–305.",
 "Bertsimas": "Bertsimas, D., Bjarnadóttir, M. V., Kane, M. A., Kryder, J. C., Pandey, R., Vempala, S., & Wang, G. (2008). Algorithmic prediction of health-care costs. *Operations Research, 56*(6), 1382–1392. https://doi.org/10.1287/opre.1080.0619",
 "Chawla": "Chawla, N. V., Bowyer, K. W., Hall, L. O., & Kegelmeyer, W. P. (2002). SMOTE: Synthetic minority over-sampling technique. *Journal of Artificial Intelligence Research, 16*, 321–357. https://doi.org/10.1613/jair.953",
 "Demsar": "Demšar, J. (2006). Statistical comparisons of classifiers over multiple data sets. *Journal of Machine Learning Research, 7*, 1–30.",
 "Dougherty": "Dougherty, J., Kohavi, R., & Sahami, M. (1995). Supervised and unsupervised discretization of continuous features. In A. Prieditis & S. Russell (Eds.), *Machine Learning: Proceedings of the Twelfth International Conference* (pp. 194–202). Morgan Kaufmann. https://doi.org/10.1016/B978-1-55860-377-6.50032-3",
 "FAO": "Food and Agriculture Organization of the United Nations. (2025). *FAOSTAT: Crops and livestock products (QCL)* [Data set]. CC BY 4.0. https://www.fao.org/faostat/en/#data/QCL",
 "Guyon": "Guyon, I., & Elisseeff, A. (2003). An introduction to variable and feature selection. *Journal of Machine Learning Research, 3*, 1157–1182.",
 "Kansagara": "Kansagara, D., Englander, H., Salanitro, A., Kagen, D., Theobald, C., Freeman, M., & Kripalani, S. (2011). Risk prediction models for hospital readmission: A systematic review. *JAMA, 306*(15), 1688–1698. https://doi.org/10.1001/jama.2011.1515",
 "Khosravi": "Khosravi, I., & Alavipanah, S. K. (2019). A random forest-based framework for crop mapping using temporal, spectral, textural and polarimetric observations. *International Journal of Remote Sensing, 40*(19), 7221–7251. https://doi.org/10.1080/01431161.2019.1601285",
 "Klompenburg": "van Klompenburg, T., Kassahun, A., & Catal, C. (2020). Crop yield prediction using machine learning: A systematic literature review. *Computers and Electronics in Agriculture, 177*, 105709. https://doi.org/10.1016/j.compag.2020.105709",
 "Paudel": "Paudel, D., Boogaard, H., de Wit, A., Janssen, S., Osinga, S., Pylianidis, C., & Athanasiadis, I. N. (2021). Machine learning for large-scale crop yield forecasting. *Agricultural Systems, 187*, 103016. https://doi.org/10.1016/j.agsy.2020.103016",
 "Saito": "Saito, T., & Rehmsmeier, M. (2015). The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets. *PLOS ONE, 10*(3), e0118432. https://doi.org/10.1371/journal.pone.0118432",
 "Strack": "Strack, B., DeShazo, J. P., Gennings, C., Olmo, J. L., Ventura, S., Cios, K. J., & Clore, J. N. (2014). Impact of HbA1c measurement on hospital readmission rates: Analysis of 70,000 clinical database patient records. *BioMed Research International, 2014*, 781670. https://doi.org/10.1155/2014/781670",
 "Tashman": "Tashman, L. J. (2000). Out-of-sample tests of forecasting accuracy: An analysis and review. *International Journal of Forecasting, 16*(4), 437–450. https://doi.org/10.1016/S0169-2070(00)00065-0",
 "Thieu": "Thieu, V. (2026). *Harmonized Chronic Disease Data (HCDD)* (Version 0.2.2) [Data set]. Zenodo. CC BY 4.0. https://doi.org/10.5281/zenodo.24987430",
 "UCI_D3": "Clore, J., Cios, K., DeShazo, J., & Strack, B. (2014). *Diabetes 130-US hospitals for years 1999–2008* [Data set]. UCI Machine Learning Repository. https://doi.org/10.24432/C5230J",
 "UCI_D4": "*Crop mapping using fused optical-radar data set* [Data set]. (2020). UCI Machine Learning Repository. CC BY 4.0. https://doi.org/10.24432/C5G89D",
 "Xie": "Xie, Z., Nikolayeva, O., Luo, J., & Li, D. (2019). Building risk prediction models for type 2 diabetes using machine learning techniques. *Preventing Chronic Disease, 16*, E130. https://doi.org/10.5888/pcd16.190109",
 "Yang": "Yang, C., Delcher, C., Shenkman, E., & Ranka, S. (2018). Machine learning approaches for predicting high cost high need patient expenditures in health care. *BioMedical Engineering OnLine, 17*(Suppl 1), 131. https://doi.org/10.1186/s12938-018-0568-3",
 "Zhang": "Zhang, M.-L., & Zhou, Z.-H. (2014). A review on multi-label learning algorithms. *IEEE Transactions on Knowledge and Data Engineering, 26*(8), 1819–1837. https://doi.org/10.1109/TKDE.2013.39",
}
LIT = [k for k in REFS if k not in ("AHRQ", "FAO", "Thieu", "UCI_D3", "UCI_D4")]

# ------------------------------------------------------------------ simple document model
# blocks: ("h1"|"h2"|"h3"|"p"|"b"(bullet)|"table"|"fig"|"note", payload)

def part_a():
    B = []
    B += [("title", "D2 · Stage 5 Part A contribution"),
          ("subtitle", "Predicting adults' annual health care spending bands (MEPS 2022)"),
          ("p", "Benoni Bright Okaikoi (GitHub bbnoni): dataset analysis and first draft. Darkwah Junior Oware (GitHub cinccinati): shared deliverable, evidence check and slides. Board issue #13."),
          ("note", "cinccinati checked the figures and references in PR #18. The team merged the submission. Section 9 lists the remaining presentation work.")]
    B += [("h1", "1. Problem, user and objective"),
          ("p", "Health spending is highly concentrated: in MEPS 2022, 14.5% of adults spent nothing while the top 5% accounted for 44.7% of all spending. Planners, insurers and care managers usually need to know which cost band a person is likely to fall into rather than the exact dollar amount. D2 therefore predicts an adult's 2022 expenditure band (Low, Medium or High) from 20 demographic, socio-economic, insurance and health-status characteristics, without using any spending, payment or service-use variable."),
          ("p", "Objective: build a leakage-free binned-regression pipeline, compare five learners from different families under an equal tuning budget, and test how the choice of bins, feature selection and class weighting change the result.")]
    B += [("h1", "2. Two annotated references"),
          ("h3", "Bertsimas et al. (2008), Algorithmic prediction of health-care costs"),
          ("p", REFS["Bertsimas"]),
          ("b", "Data and method: insurance claims for more than 800,000 members over three years; classification trees and clustering; accuracy measured on unseen data from more than 200,000 members."),
          ("b", "Findings: the pattern of past cost was the strongest predictor of future cost; medical information mainly improved prediction for high-cost members."),
          ("b", "Gap for D2: relies on previous-year cost and claims, which a survey respondent or new enrollee may not have, and uses fixed, analyst-defined cost groups. D2 uses no prior spending and learns the band edges inside each training fold."),
          ("h3", "Yang et al. (2018), Machine learning approaches for predicting high cost high need patient expenditures"),
          ("p", REFS["Yang"]),
          ("b", "Data and method: records from a large state Medicaid programme; temporal analysis of expenditures and machine-learning forecasts, with a focus on high-cost, high-need patients."),
          ("b", "Findings: expenditures are strongly correlated over time and machine-learning models forecast them well, which can support targeted preventive care."),
          ("b", "Gap for D2: one insurer population (Medicaid), prior spending as input, and attention on the high-cost tail only. D2 covers the whole adult distribution of a national survey, scores all three bands equally (macro-F1) and checks ordinal mistakes (QWK, ordinal MAE).")]
    B += [("h1", "3. Dataset description")]
    d2row = DATASETS.set_index("Dataset").loc["D2"]
    B += [("table", (["Item", "D2 · MEPS 2022"], [
        ["Source", d2row.Source + " (" + "AHRQ, 2024)"],
        ["Licence", d2row.Licence],
        ["Period", d2row.Period],
        ["Rows before filtering", d2row.Raw],
        ["Rows after filtering", d2row.Eligible],
        ["Split", d2row.Sampled],
        ["Inputs", d2row.Predictors],
        ["Target", d2row.Target],
        ["Missingness", d2row.Missingness],
        ["Distribution", d2row.Distribution],
        ["Why this dataset", d2row.Rationale + ". The 2022 file is the latest complete year and is large enough for nested cross-validation (14,327 training adults)."],
    ], [1.6, 4.9]))]
    B += [("fig", ("D2_fig_target_distribution.png", "Figure A1. Distribution of TOTEXP22 for the 17,909 adults: raw dollars (clipped at $50,000 for display) and log(1 + spending). Finding: spending has a spike at $0 (14.5% of adults) and a roughly bell-shaped body on the log scale, so bands should follow the log scale rather than equal dollar widths. Source: " + GH + "D2/D2_Medical_Expenditure_Preprocessing.ipynb (Section 6)."))]
    B += [("h1", "4. Cohort and target"),
          ("b", "Adult cohort: persons with AGE22X ≥ 18 on 31 December 2022, because the chronic-condition questions (…DX variables) are asked of adults only. Of 22,431 persons, 4,327 children and 195 persons without a valid end-of-year age were excluded, leaving 17,909 adults. Cleaning removed no further rows (0 duplicates, 0 impossible values; 475 ages top-coded at 85 and 11 negative family incomes kept as documented by MEPS)."),
          ("b", "TOTEXP22: total 2022 payments from all sources for the person's health care (US dollars, whole dollars). The 291 variables that add up to it (spending, payments by source and counts of visits) are excluded from the predictors."),
          ("b", "Zero spending: 2,594 adults (14.5%) spent $0; 2,066 of them are in the training set. Under both binnings every $0 adult is in Low. Zeros are kept: they are real non-users, not missing values."),
          ("b", "Ties: band edges are learned on training targets only, and a value equal to an edge goes to the lower band (numpy.digitize, right = True). Because spending is recorded in whole dollars, the K-means edges ($25.41 and $2,473.79) fall between integers and no adult sits on an edge. For equal frequency, two training adults spent exactly $5,077 (the upper edge) and are placed in Medium. The stratified split uses ranked spending deciles (rank method 'first'), so tied amounts are split deterministically.")]
    B += [("h1", "5. Three ways of treating the target")]
    c = cuts.set_index("Binning")
    ef, km = c.loc["Equal frequency"], c.loc["log1p + K-means"]
    cl = cls.set_index(["Method", "Set"])
    B += [("table", (["Approach", "Cut points (training, US$)", "Training counts L / M / H", "Test counts L / M / H", "Mean validation counts"], [
        ["Continuous: regress log1p(spending) with gradient boosting, then cut with the fold's edges", "uses the edges of the bins it is scored on", "–", "–", "–"],
        ["Equal-frequency bins (training 33.3% and 66.7% quantiles)", f"${ef['Low/Medium cut, US$ (mean)']:,.0f} and ${ef['Medium/High cut, US$ (mean)']:,.0f} (fold range ${ef['min']:,.0f}–{ef['max']:,.0f} and ${ef['min ']:,.0f}–{ef['max ']:,.0f})",
         "{:,} / {:,} / {:,}".format(*cl.loc[("Equal frequency", "train"), ["Low", "Medium", "High"]]), "{:,} / {:,} / {:,}".format(*cl.loc[("Equal frequency", "test"), ["Low", "Medium", "High"]]),
         f"{ef['Val Low']:,.0f} / {ef['Val Medium']:,.0f} / {ef['Val High']:,.0f}"],
        ["Training-only log1p + K-means (3 clusters, edges at midpoints of ordered centres)", f"${km['Low/Medium cut, US$ (mean)']:,.0f} and ${km['Medium/High cut, US$ (mean)']:,.0f} (fold range ${km['min']:,.2f}–{km['max']:,.2f} and ${km['min ']:,.0f}–{km['max ']:,.0f})",
         "{:,} / {:,} / {:,}".format(*cl.loc[("log1p + K-means", "train"), ["Low", "Medium", "High"]]), "{:,} / {:,} / {:,}".format(*cl.loc[("log1p + K-means", "test"), ["Low", "Medium", "High"]]),
         f"{km['Val Low']:,.0f} / {km['Val Medium']:,.0f} / {km['Val High']:,.0f}"],
    ], [1.9, 1.6, 1.1, 1.0, 0.9]))]
    B += [("p", "Source: " + GH + "D2/results/stage4/cut_points_and_class_counts.csv and " + GH + "D2/d2_results/class_distribution.csv. Under K-means, Low is the 2,066 training adults with $0 plus 100 adults who spent $1–$25; under equal frequency, Low also includes 2,710 adults who spent up to $764."),
          ("fig", ("D2_fig_binning_comparison.png", "Figure A2. Training class counts and cut points on the log scale for the two binnings (solid: equal frequency; dashed: K-means). Source: " + GH + "D2/d2_results/figures/binning_comparison.png.")),
          ("h2", "Why three bins"),
          ("p", "Three ordered bands match the structure seen in Figure A1: no or negligible use (the spike at $0), moderate use and substantial use. K-means with k = 3 places its edges at the natural gaps of the log distribution, and the bands are easy to explain to non-specialists. More bands would shrink the smallest K-means class (already 15% of adults) and add boundaries inside the smooth body of the distribution where no natural gap exists; fewer bands would merge non-users with moderate users."),
          ("h2", "Information loss"),
          ("p", "Binning keeps the order of spending but discards variation within a band. On the log scale the K-means bands explain 91.5% of the variance of log spending (η² = 0.915) against 71.8% for equal frequency; on the dollar scale both explain little (0.122 and 0.189), because the High band still spans $2,474 to $1.34 million. The bands therefore describe levels of use, not exact cost, and the continuous benchmark is kept to check whether predicting dollars first would recover the lost information. It did not: regress-then-bin was significantly worse on macro-F1, balanced accuracy and QWK under both binnings (Holm p ≤ 0.03), with no difference in ordinal MAE (Section 6)."),
          ("h2", "Weighting scope"),
          ("b", "Survey weights (PERWT22F) were not used in training or scoring, so all results describe the 17,909 sampled adults, not the US adult population. Population estimates would need the MEPS weights and design variables."),
          ("b", "Class weights were tested as a balancing option on the K-means bands (imbalance 3.15 : 1, below the brief's 1 : 4 threshold). For gradient boosting, balanced weights lowered macro-F1 by 0.010 (Holm p = 0.012) but raised balanced accuracy by 0.033 and Low recall from 0.39 to 0.66. The untreated model is kept for the primary metric; weighting is the better option when missing a Low (non-user) adult is costlier.")]
    B += [("h1", "6. Results")]
    rows = []
    for _, r in cv[cv.Features == "All features"].iterrows():
        rows.append([r.Binning, {"REG": "Regress-then-bin (GB regressor)"}.get(r.Algorithm, r.Algorithm), r["Macro-F1 ↑"], r["Balanced accuracy ↑"], r["QWK ↑"], r["MAE (bins) ↓"]])
    B += [("p", "Table A3 gives validation means ± SD over the 10 outer folds (nested cross-validation, all 20 predictors). The full table with the selected-feature rows is in D2_results_table.xlsx."),
          ("table", (["Binning", "Model", "Macro-F1 ↑", "Balanced acc. ↑", "QWK ↑", "Ordinal MAE ↓"], rows, [1.3, 1.6, 0.95, 0.95, 0.85, 0.95])),
          ("p", "Source: " + GH + "D2/results/stage4/cv_metrics_mean_sd.csv. LR = multinomial logistic regression, KNN = k-nearest neighbours, RF = random forest, GB = histogram gradient boosting, MLP = multilayer perceptron."),
          ("h2", "Comparing the three target treatments"),
          ("b", "K-means vs equal frequency: ordinal MAE was significantly lower with K-means for all five learners (by 0.07–0.10 bands; Holm p = 0.0098, Cliff's δ = −1.00). Macro-F1 rose significantly only for RF (+0.013, Holm p = 0.049); the GB gain (+0.014) was large but not significant after Holm correction (p = 0.055), and the other learners were unchanged."),
          ("b", "Continuous vs binned: the best classifier beat regress-then-bin by 0.015–0.018 on macro-F1, balanced accuracy and QWK under both binnings (Holm p 0.016–0.029); ordinal MAE did not differ (Holm p = 0.86)."),
          ("b", "Chosen model: gradient boosting with K-means bands and all features (validation macro-F1 0.570 ± 0.012). It had the best average rank in its block and was significantly better than k-NN, and statistically tied with RF, MLP and LR (Friedman + Nemenyi, CD = 1.93)."),
          ("h2", "Untouched test set (used once)")]
    t = test.set_index("metric").test
    B += [("p", f"On the 3,582 test adults the chosen model scored macro-F1 {t['Macro-F1']:.3f}, balanced accuracy {t['Balanced accuracy']:.3f}, QWK {t['QWK']:.3f} and ordinal MAE {t['MAE (bins)']:.3f} bands (accuracy 61.3% against 47.7% for always predicting High). Test and validation agree, so there is no sign of overfitting."),
          ("fig", ("D2_fig_test_confusion_matrix.png", "Figure A3. Test confusion matrix of the chosen model (counts and row percentages). Low recall is 42% and most Low errors are predicted Medium; High recall is 73%. Source: " + GH + "D2/results/stage4/test_confusion_matrix.png.")),
          ("h2", "Errors that cross two bands"),
          ("p", "A Low adult predicted High (or the reverse) is the most serious mistake for an ordered target. On the test set this happened for 103 of 3,582 adults (2.9%): 63 Low adults predicted High and 40 High adults predicted Low. Across validation folds the rate was 2.5–4.0% with K-means bands and 7.3–7.9% with equal-frequency bands (Figure A4)."),
          ("fig", ("D2_fig_far_errors.png", "Figure A4. Share of validation adults whose predicted band is two steps from the true band, by model and binning (mean of 10 folds). Source: " + GH + "D2/results/stage4/error_types_adjacent_vs_far.csv; plotted by report/D2/make_figures.py.")),
          ("fig", ("D2_fig_target_approaches.png", "Figure A5. Validation macro-F1 and ordinal MAE (mean ± SD) for the classifiers and the continuous benchmark (REG) under both binnings. Source: " + GH + "D2/results/stage4/cv_metrics_mean_sd.csv."))]
    B += [("h1", "7. Findings and limitations for the Discussion"),
          ("b", "Main drivers (permutation importance on the test set): insurance coverage, age, high blood pressure, race/ethnicity and diabetes, which reflect access to care and need for care."),
          ("b", "Most important limitation: survey answers cannot anticipate acute events, and many low spenders look like moderate spenders (test Low recall 0.42)."),
          ("b", "The 10 outer folds come from repeated CV and overlap, so p-values are somewhat optimistic; survey weights were not used; US costs and insurance do not transfer directly to Ghana."),
          ("b", "Recommendation: use the model for screening and planning, not to ration care, because race and insurance can carry existing inequalities; add prior-year utilisation and apply survey weights in future work.")]
    B += [("h1", "8. Files for the chapter leads"),
          ("b", "Editable results table: report/D2/D2_results_table.xlsx (sheets: validation metrics, test, cut points and counts, errors crossing two bands, binning tests, continuous vs binned, balancing)."),
          ("b", "Figures with captions and sources: report/D2/figures/ (captions in report/D2/README.md)."),
          ("b", "Study slides with speaker notes: slides/D2/D2_study_slides.pptx."),
          ("b", "We reserved 20% by spending decile and used two rounds of five folds (seed 42). Each outer fold used three inner folds and 15 random search draws per learner (seed 42 + fold). Each training split fitted its own preprocessing, bins and mutual information and L1 selectors. For boosting with log K-means, selection changed macro-F1 by −0.0025 (Cliff’s δ = −0.12, Holm p = 1.00). Weighting changed it by −0.0097 (δ = −0.50, Holm p = 0.0117). See D2/README.md and D2/results/stage3/split_procedure.json.")]
    B += [("h1", "9. Checks and open items"),
          ("table", (["Check", "Who", "Status"], [
              ["Figures checked against the saved D2 runs", "cinccinati (partner check)", "PR #18 approved"],
              ["References checked in PR #18", "cinccinati", "PR #18 approved"],
              ["Study slides rehearsed; notes agreed", "bbnoni and cinccinati", "To do"],
          ], [3.6, 1.7, 1.2])),
          ("p", "AI assistance: this contribution was drafted with the assistance of Claude (Anthropic), an AI assistant, from the group's saved results, and checked by the D2 pair. To be listed in the report appendix.")]
    return B


def part_b():
    B = []
    c = lambda *k: "(" + "; ".join(k) + ")"
    B += [("title", "Chapters 2–3 · Related work and datasets"),
          ("subtitle", "CSCD 613 Mini Capstone · Group report draft · Led by D2 (bbnoni and cinccinati), board issue #13"),
          ("note", "Draft for the chapter integration (D3, #14). Built from the Part A material available on 2 January 2027 and from each pair's repository evidence. D5 (#16) has confirmed its row and references; Part A contributions from D1 (#12), D3 (#14) and D4 (#15) had not yet been posted, so their rows and the two references per pair were proposed by D2 and must be confirmed by those pairs. See the 'Missing contributions' table at the end.")]
    B += [("h1", "2. Related work"),
          ("p", "This chapter reviews prior studies on the five prediction problems and on the techniques shared by all five studies. It is organised by theme rather than by dataset: health care prediction, agricultural prediction, target design, feature selection, class imbalance and model evaluation. Each theme ends with the gap this project addresses."),
          ("h2", "2.1 Prediction in health care"),
          ("p", "Cost prediction. Bertsimas et al. (2008) predicted next-year health care costs for more than 800,000 insured members using classification trees and clustering, and found that the pattern of past costs was the strongest single predictor; medical information mainly helped for high-cost members. Yang et al. (2018) showed, on state Medicaid data, that expenditures are strongly correlated over time and that machine-learning models can forecast the costs of high-cost, high-need patients. Both studies rely on previous claims and spending. D2 asks a harder question: how well can a person's spending band be predicted from survey characteristics alone, with every spending and utilisation variable excluded as leakage."),
          ("p", "Hospital readmission. In a systematic review of 26 validated readmission models, Kansagara et al. (2011) concluded that most had poor predictive ability, with only a few suitable for flagging high-risk patients early. Strack et al. (2014) assembled the Diabetes 130-US Hospitals database used by D3 and analysed about 70,000 first encounters; HbA1c was measured in only 18.4% of admissions, and its association with readmission depended on the primary diagnosis. Their analysis was explanatory (logistic regression on first encounters). D3 uses the same source predictively, keeps all eligible encounters with patient-grouped splits and evaluates with average precision, which suits a rare outcome (Saito & Rehmsmeier, 2015)."),
          ("p", "Chronic conditions from surveys. Xie et al. (2019) built six classifiers for type 2 diabetes on 138,146 respondents of the 2014 Behavioral Risk Factor Surveillance System (BRFSS), reaching AUCs of 0.72–0.79. Like most survey studies they modelled one condition at a time, although chronic conditions co-occur. Multilabel learning predicts a set of labels per person; Zhang and Zhou (2014) review the main algorithm families and note that Binary Relevance, one classifier per label, is simple and scalable but ignores label dependence. D5 applies these methods to six conditions in harmonised BRFSS 2021 and 2023 data (Thieu, 2026)."),
          ("h2", "2.2 Prediction in agriculture"),
          ("p", "Crop yield. van Klompenburg et al. (2020) reviewed 50 machine-learning yield studies and found that temperature, rainfall and soil type were the most common inputs and neural networks the most common models. Paudel et al. (2021) designed a reusable machine-learning baseline for large-scale regional yield forecasting in Europe, motivated by operational systems that still rely on simpler methods. Most studies use weather and soil data and rarely report a naive persistence forecast. D1 forecasts African country-level yields from FAOSTAT history alone (FAO, 2025) and tests every learner against last year's yield."),
          ("p", "Crop mapping. Khosravi and Alavipanah (2019) mapped crops with stacked random forests on bi-temporal optical and radar features, the same sensor fusion used in the D4 dataset, and reported fewer mixed-pixel errors than single-forest maps. Belgiu and Drăguţ (2016) review random forests in remote sensing: they cope well with many correlated features, but results depend on how training samples are drawn. Pixel-level random splits can therefore overstate accuracy for new fields, a limitation D4 reports explicitly."),
          ("h2", "2.3 Target design: discretisation and forecasting"),
          ("p", "Dougherty et al. (1995) compared unsupervised binning (equal width, equal frequency) with supervised discretisation and showed that the choice of cut points changes classifier performance. Their work concerns input features; D2 applies the same question to the target, comparing equal-frequency bins with bins learned by K-means on log spending, and keeps a continuous regress-then-bin benchmark. For time-ordered data, Tashman (2000) recommends rolling-origin out-of-sample evaluation instead of random splits, which D1 adopts."),
          ("h2", "2.4 Feature selection"),
          ("p", "Guyon and Elisseeff (2003) distinguish filter, wrapper and embedded methods and warn that selection must be validated on data not used to choose the features. All five studies pair two methods from different families (for example, mutual information with L1 regularisation or random-forest importance) and refit them inside every training fold, then report selection stability."),
          ("h2", "2.5 Class imbalance"),
          ("p", "SMOTE (Chawla et al., 2002) creates synthetic minority examples by interpolating between neighbours, and class weighting changes the cost of errors without new data. Saito and Rehmsmeier (2015) show that precision-recall measures are more informative than ROC curves when positives are rare. D3 (11.4% positive) compares SMOTENC with the original data; D4 (74.8 : 1) compares SMOTE and class weights; D2 (3.15 : 1) tests class weights; D5 compares original and rebalanced label frequencies."),
          ("h2", "2.6 Tuning and model comparison"),
          ("p", "Random search finds good hyperparameters with fewer trials than grid search (Bergstra & Bengio, 2012), which allows equal, modest budgets for every learner. Demšar (2006) recommends the Friedman test with Nemenyi post-hoc comparisons and critical-difference diagrams for comparing several classifiers; this project applies them per dataset over repeated folds or forecast years, with paired Wilcoxon tests, Holm correction and effect sizes for specific contrasts."),
          ("h2", "2.7 Summary of prior studies")]
    B += [("table", (["Study", "Domain · data", "Methods", "Metrics", "Weakness or gap", "Used for"], [
        ["Bertsimas et al. (2008)", "Health cost · insurance claims, >800,000 members", "Classification trees, clustering", "Out-of-sample accuracy on cost groups", "Needs prior cost history; fixed cost groups", "D2"],
        ["Yang et al. (2018)", "Health cost · state Medicaid", "Temporal analysis, ML forecasts", "Forecast error", "One insurer; high-cost tail only", "D2"],
        ["Kansagara et al. (2011)", "Readmission · review of 26 models", "Systematic review", "Discrimination (C statistic)", "Most models poor; few usable early", "D3"],
        ["Strack et al. (2014)", "Readmission · 130 US hospitals", "Logistic regression", "Association (odds)", "Explanatory, first encounters only", "D3"],
        ["Xie et al. (2019)", "Diabetes · BRFSS 2014, 138,146 adults", "Six classifiers", "AUC 0.72–0.79", "One condition at a time", "D5"],
        ["Zhang & Zhou (2014)", "Multilabel learning · review", "8 algorithm families", "Multilabel metrics", "Binary Relevance ignores label links", "D5"],
        ["van Klompenburg et al. (2020)", "Crop yield · review of 50 studies", "Systematic review", "RMSE, R² and others", "Weather-heavy inputs; few naive baselines", "D1"],
        ["Paudel et al. (2021)", "Crop yield · European regions", "ML baseline workflow", "Forecast error", "Europe only; needs weather inputs", "D1"],
        ["Khosravi & Alavipanah (2019)", "Crop mapping · bi-temporal optical and radar", "Stacked random forests", "Mixed-pixel errors, accuracy", "Not tested on new regions", "D4"],
        ["Belgiu & Drăguţ (2016)", "Remote sensing · review", "Random forests", "Accuracy", "Sensitive to training sampling", "D4"],
        ["Dougherty et al. (1995)", "Methods · discretisation", "Equal-frequency, entropy binning", "Accuracy", "Inputs only, not targets", "D2"],
        ["Tashman (2000)", "Methods · forecasting", "Rolling-origin evaluation", "Out-of-sample error", "General guidance", "D1"],
    ], [1.2, 1.35, 1.05, 0.95, 1.25, 0.5]))]
    B += [("h2", "2.8 Research gaps addressed"),
          ("b", "Prior cost and yield studies lean on rich historical or weather inputs; D1 and D2 measure what history-only or survey-only inputs can achieve, against explicit baselines."),
          ("b", "Readmission and chronic-disease studies often use single outcomes, first encounters or ROC-based metrics; D3 and D5 use patient-grouped or multilabel designs with metrics suited to rare outcomes."),
          ("b", "Remote-sensing accuracy is often reported from pixel-level random splits; D4 states the spatial limitation and the need for field-level tests."),
          ("b", "Across all five problems, the project applies one protocol: in-fold preprocessing and selection, equal tuning budgets, repeated evaluation and non-parametric statistical comparison (Demšar, 2006).")]
    B += [("h1", "3. Datasets"),
          ("p", "The five datasets cover two domains, health care (D2, D3, D5) and agriculture (D1, D4), and five task types required by the brief. All are real, publicly documented sources. Table 3.1 summarises them and separates raw, eligible (filtered) and sampled counts; Sections 3.1–3.5 explain why each dataset fits its task and give one exploratory finding.")]
    B += [("table", (["", "D1 · Crop yield", "D2 · Spending bands", "D3 · Readmission", "D4 · Crop mapping", "D5 · Chronic conditions"],
                     [[f] + DATASETS[f].tolist() for f in ["Domain", "Task", "Source", "Licence", "Period", "Raw", "Eligible", "Sampled", "Predictors", "Target", "Missingness", "Distribution", "Rationale"]],
                     [0.85, 1.13, 1.13, 1.13, 1.13, 1.13], "small")),
          ("p", "Table 3.1. The five datasets. Raw = rows as acquired; Eligible = rows after the study's inclusion rules; Sampled = rows used for modelling and their split. Sources: each study's README and results folder (links in report/D2/dataset_table_D1_D5.csv).")]
    secs = [
        ("3.1 D1 · FAOSTAT crop yield (agriculture, regression)",
         "FAOSTAT is the official international record of crop area, production and yield, with a long annual history for every African country (FAO, 2025). One-year-ahead yield is a continuous target, and the panel structure allows a strict rolling-origin evaluation (Tashman, 2000). Only history-based inputs are used; same-year production and area are excluded because they define yield.",
         ("D1_fig_yield_skew_persistence.png", "Figure 3.1. D1 · Yield across 43,136 country-crop-years (log10 scale, left) and the year-on-year log change (right). Finding: yield is skewed and bimodal by crop group, but 79% of rows change by less than 10% from the previous year, so last year's yield is a strong baseline. Source: FAOSTAT QCL Africa; plotted by report/D2/make_figures.py.")),
        ("3.2 D2 · MEPS 2022 health care spending (health care, binned regression)",
         "MEPS is a nationally representative US household survey linked to provider records, with complete annual spending for every respondent (AHRQ, 2024). TOTEXP22 is continuous and extremely skewed, which makes the choice of bins a real design question. The 17,909 adults provide enough data for nested cross-validation while keeping training fast.",
         ("D2_fig_target_distribution.png", "Figure 3.2. D2 · Adult spending in 2022, raw and log(1 + US$). Finding: 14.5% spent $0 and the top 5% account for 44.7% of spending; on the log scale a spike at $0 sits beside a bell-shaped body, which motivates log-scale K-means bands. Source: " + GH + "D2/d2_results/figures/target_distribution.png.")),
        ("3.3 D3 · Diabetes 130-US hospitals (health care, imbalanced classification)",
         "The database records ten years of encounters for patients with diabetes across 130 US hospitals (Clore et al., 2014; Strack et al., 2014). Early readmission is uncommon (11.4%) and costly, so it fits the imbalance task. Repeated visits by the same patient require patient-grouped splits.",
         ("rates_missing.png", "Figure 3.3. D3 · Early readmission rate by age band, prior inpatient visits and number of medications, and missingness by variable. Finding: the readmission rate rises steeply with prior inpatient visits (from about 9% to over 60%), while weight, medical specialty and payer code are largely missing. Source: " + GH + "D3/results/rates_missing.png (D3 pair).")),
        ("3.4 D4 · Winnipeg optical-radar crop mapping (agriculture, multiclass and big data)",
         "The dataset fuses RapidEye optical and UAVSAR radar measurements for 325,834 pixels on two dates in July 2012 (\"Crop Mapping Using Fused Optical-Radar Data Set,\" 2020). With 174 features and seven crops it is the project's big-data and multiclass study; its 74.8 : 1 class ratio also tests balancing.",
         ("D4_Class_Distribution.png", "Figure 3.4. D4 · Crop records in the cleaned dataset (325,770). Finding: wheat, canola and soybeans make up 72% of records, while peas (1.10%) and broadleaf (0.35%) are rare. Source: " + GH + "D4/results/D4_Class_Distribution.png (D4 pair).")),
        ("3.5 D5 · Harmonized BRFSS chronic conditions (health care, multilabel)",
         "HCDD harmonises the CDC BRFSS questionnaires into consistent condition labels (Thieu, 2026). Each respondent can report several of six conditions, which makes it a natural multilabel task, and the survey's size allows a 150,000-person random sample with complete labels.",
         ("D5_fig_label_prevalence.png", "Figure 3.5. D5 · Share of the 150,000 sampled respondents reporting each condition. Finding: prevalence ranges from 4.7% (kidney disease) to 43.3% (hypertension), and respondents report 1.59 conditions on average, so rare labels need attention. Source: " + GH + "D5/results/stage3/label_audit.csv; plotted by report/D2/make_figures.py.")),
    ]
    for h, p, f in secs:
        B += [("h2", h), ("p", p), ("fig", f)]
    B += [("h2", "3.6 Reconciling acquisition and modelling counts"),
          ("b", "D1: the Stage 1 form gave '5,000+' rows; the Africa file has 14,750 wide rows, reshaped into 43,136 eligible country-crop-years."),
          ("b", "D2: 22,431 persons acquired; 17,909 adults modelled; no sampling."),
          ("b", "D3: 101,766 encounters acquired; 99,343 eligible; the independent replication's holdout differs (19,870 vs 19,599) because of a scikit-learn version change and is reported separately."),
          ("b", "D4: 325,834 acquired; 325,770 after removing conflicting duplicates."),
          ("b", "D5: 1,092,329 HCDD rows at acquisition; 872,016 in the BRFSS 2021/2023 file; 673,895 eligible; 150,000 sampled.")]
    B += [("h1", "Missing contributions and confirmations"),
          ("table", (["Pair", "Needed for Chapters 2–3", "Status on 2 Jan 2027"], [
              ["D1 (#12)", "Confirm two references (van Klompenburg et al., 2020; Paudel et al., 2021), dataset row and Figure 3.1", "Part A not yet posted; drafted from D1 results"],
              ["D2 (#13)", "Own row, references and figures", "Supplied (Part A)"],
              ["D3 (#14)", "Confirm references (Kansagara et al., 2011; Strack et al., 2014), missing-data handling for weight, specialty and payer code, dataset row", "Part A not yet posted; drafted from D3 results"],
              ["D4 (#15)", "Confirm references (Khosravi & Alavipanah, 2019; Belgiu & Drăguţ, 2016), licence, dataset row", "Part A not yet posted; drafted from D4 results"],
              ["D5 (#16)", "References (Xie et al., 2019; Zhang & Zhou, 2014), HCDD citation year, dataset row", "D5 confirmed its row and references in #16. PR #22 reconciles the statistical differences."],
          ], [0.9, 3.6, 2.0]))]
    B += [("h1", "References"), ("refs", sorted(REFS.values(), key=lambda s: s.lower().replace("*", "")))]
    return B

# ------------------------------------------------------------------ writers

def _runs(par, text, size=None, bold=False, italic_all=False):
    # *text* -> italic (APA titles), plain otherwise
    for i, chunk in enumerate(re.split(r"\*(.+?)\*", text)):
        if not chunk:
            continue
        r = par.add_run(chunk)
        r.italic = (i % 2 == 1) or italic_all
        r.bold = bold
        if size:
            r.font.size = Pt(size)


def write_docx(blocks, path):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Inches(1))
    st = doc.styles["Normal"]
    st.font.name = "Times New Roman"; st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    st.paragraph_format.line_spacing = 1.5
    st.paragraph_format.space_after = Pt(6)
    for name, size in [("Heading 1", 14), ("Heading 2", 12), ("Heading 3", 12), ("Title", 16)]:
        s = doc.styles[name]; s.font.name = "Times New Roman"; s.font.size = Pt(size); s.font.bold = True
        s.font.color.rgb = RGBColor(0, 0, 0)
        s.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        s.paragraph_format.keep_with_next = True
    doc.styles["Heading 3"].font.italic = True
    for kind, val in blocks:
        if kind == "title":
            doc.add_paragraph(val, style="Title")
        elif kind == "subtitle":
            p = doc.add_paragraph(); _runs(p, val, bold=True)
        elif kind in ("h1", "h2", "h3"):
            doc.add_heading(val, level=int(kind[1]))
        elif kind == "p":
            p = doc.add_paragraph(); _runs(p, val)
        elif kind == "note":
            p = doc.add_paragraph(); _runs(p, val, italic_all=True)
        elif kind == "b":
            p = doc.add_paragraph(style="List Bullet"); _runs(p, val)
        elif kind == "refs":
            for ref in val:
                p = doc.add_paragraph(); _runs(p, ref)
                p.paragraph_format.left_indent = Inches(0.5); p.paragraph_format.first_line_indent = Inches(-0.5)
        elif kind == "fig":
            name, cap = val
            src = FIG / name if (FIG / name).exists() else next(ROOT.glob(f"D*/results/{name}"))
            doc.add_picture(str(src), width=Inches(6.0))
            doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
            p = doc.add_paragraph(); _runs(p, cap, size=10)
            p.paragraph_format.line_spacing = 1.0
        elif kind == "table":
            head, rows, widths, *opt = val
            small = bool(opt)
            t = doc.add_table(rows=1, cols=len(head)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
            for j, h in enumerate(head):
                cell = t.rows[0].cells[j]; cell.text = ""
                _runs(cell.paragraphs[0], str(h), size=8 if small else 10, bold=True)
            for r in rows:
                cells = t.add_row().cells
                for j, v in enumerate(r):
                    cells[j].text = ""
                    _runs(cells[j].paragraphs[0], str(v), size=8 if small else 10, bold=(small and j == 0))
            for row in t.rows:
                for j, w in enumerate(widths):
                    row.cells[j].width = Inches(w)
                    for p in row.cells[j].paragraphs:
                        p.paragraph_format.line_spacing = 1.0; p.paragraph_format.space_after = Pt(0)
            doc.add_paragraph()
    doc.save(path)
    print("wrote", path.relative_to(ROOT))


def write_md(blocks, path, fig_prefix):
    out = []
    for kind, val in blocks:
        if kind == "title":
            out.append(f"# {val}\n")
        elif kind == "subtitle":
            out.append(f"**{val}**\n")
        elif kind == "h1":
            out.append(f"## {val}\n")
        elif kind == "h2":
            out.append(f"### {val}\n")
        elif kind == "h3":
            out.append(f"#### {val}\n")
        elif kind == "p":
            out.append(val + "\n")
        elif kind == "note":
            out.append(f"> {val}\n")
        elif kind == "b":
            out.append(f"- {val}")
        elif kind == "refs":
            out.append("\n".join(val) .replace("\n", "\n\n") + "\n")
        elif kind == "fig":
            name, cap = val
            rel = f"{fig_prefix}{name}" if (FIG / name).exists() else "../../" + str(next(ROOT.glob(f"D*/results/{name}")).relative_to(ROOT))
            out.append(f"\n![{cap.split('.')[0]}]({rel})\n\n*{cap}*\n")
        elif kind == "table":
            head, rows, *_ = val
            out.append("\n| " + " | ".join(head) + " |\n|" + "---|" * len(head))
            for r in rows:
                out.append("| " + " | ".join(str(v).replace("|", "/") for v in r) + " |")
            out.append("")
    txt = "\n".join(out)
    txt = re.sub(r"\n(- .*)\n(?!- )", r"\n\1\n\n", txt)
    path.write_text(txt)
    print("wrote", path.relative_to(ROOT))


# ------------------------------------------------------------------ Excel / CSV tables

def write_tables():
    DATASETS.to_csv(REP / "dataset_table_D1_D5.csv", index=False)
    with pd.ExcelWriter(REP / "D2_results_table.xlsx") as xw:
        cv.to_excel(xw, sheet_name="Validation mean ± SD", index=False)
        test.rename(columns={"metric": "Metric", "test": "Test (3,582 adults)"}).to_excel(xw, sheet_name="Test (used once)", index=False)
        cuts.to_excel(xw, sheet_name="Cut points by fold", index=False)
        cls.to_excel(xw, sheet_name="Class counts", index=False)
        far.to_excel(xw, sheet_name="Errors adjacent vs far", index=False)
        binw.to_excel(xw, sheet_name="K-means vs equal freq", index=False)
        cvb.to_excel(xw, sheet_name="Continuous vs binned", index=False)
        bal.to_excel(xw, sheet_name="Untreated vs balanced", index=False)
        DATASETS.to_excel(xw, sheet_name="Dataset table D1-D5", index=False)
        pd.DataFrame({"Source file": ["D2/results/stage4/cv_metrics_mean_sd.csv", "D2/results/stage4/final_test_scores.csv",
                      "D2/results/stage4/cut_points_and_class_counts.csv", "D2/d2_results/class_distribution.csv",
                      "D2/results/stage4/error_types_adjacent_vs_far.csv", "D2/results/stage4/binning_comparison.csv",
                      "D2/results/stage4/continuous_vs_binned.csv", "D2/results/stage4/wilcoxon_untreated_vs_balanced.csv"]}
                     ).to_excel(xw, sheet_name="Sources", index=False)
    print("wrote tables")


# ------------------------------------------------------------------ slides

def deck(path, slides):
    prs = Presentation(); prs.slide_width, prs.slide_height = PI(13.333), PI(7.5)
    for s in slides:
        sl = prs.slides.add_slide(prs.slide_layouts[6])
        tb = sl.shapes.add_textbox(PI(0.5), PI(0.3), PI(12.3), PI(0.9)).text_frame
        tb.text = s["title"]; tb.paragraphs[0].runs[0].font.size = PP(30); tb.paragraphs[0].runs[0].font.bold = True
        tb.paragraphs[0].runs[0].font.color.rgb = PRGB(0x1a, 0x36, 0x5d)
        left_w = PI(5.6) if s.get("image") else PI(12.3)
        if s.get("table"):
            head, rows = s["table"]
            shp = sl.shapes.add_table(len(rows) + 1, len(head), PI(0.5), PI(1.3), PI(12.3), PI(5.2)).table
            for j, h in enumerate(head):
                shp.cell(0, j).text = h
            for i, r in enumerate(rows, 1):
                for j, v in enumerate(r):
                    shp.cell(i, j).text = v
            for row in shp.rows:
                for cell in row.cells:
                    for p in cell.text_frame.paragraphs:
                        for run in p.runs:
                            run.font.size = PP(13)
        if s.get("bullets"):
            tf = sl.shapes.add_textbox(PI(0.5), PI(1.4), left_w, PI(5.3)).text_frame; tf.word_wrap = True
            for i, b in enumerate(s["bullets"]):
                p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                p.text = "• " + b; p.runs[0].font.size = PP(17); p.space_after = PP(10)
        if s.get("image"):
            from PIL import Image
            w, h = Image.open(s["image"]).size
            width = min(6.6, 5.3 * w / h)
            sl.shapes.add_picture(str(s["image"]), PI(6.3 + (6.6 - width) / 2), PI(1.4), width=PI(width))
        foot = sl.shapes.add_textbox(PI(0.5), PI(6.9), PI(12.3), PI(0.4)).text_frame
        foot.text = s["source"]; foot.paragraphs[0].runs[0].font.size = PP(10)
        foot.paragraphs[0].runs[0].font.color.rgb = PRGB(0x71, 0x80, 0x96)
        sl.notes_slide.notes_text_frame.text = s["notes"]
    prs.save(path); print("wrote", path.relative_to(ROOT))


def write_slides():
    deck(SLI / "Slides_4_5_datasets.pptx", [
        dict(title="4 · Five real datasets, two domains, five tasks",
             table=(["", "Domain · task", "Source", "Rows used", "Target"], [
                 ["D1", "Agriculture · regression", "FAOSTAT QCL Africa", "43,136 country-crop-years", "Yield (kg/ha), one year ahead"],
                 ["D2", "Health · binned regression", "MEPS 2022 (AHRQ)", "17,909 adults", "Spending band: Low / Medium / High"],
                 ["D3", "Health · imbalanced binary", "UCI Diabetes 130-US", "99,343 encounters", "Readmitted < 30 days (11.4%)"],
                 ["D4", "Agriculture · multiclass, big data", "UCI optical-radar, Winnipeg", "325,770 pixels × 174", "7 crop types"],
                 ["D5", "Health · multilabel", "HCDD (BRFSS 2021/23)", "150,000 sampled of 673,895", "6 chronic conditions"]]),
             source="Sources: each study's README and results folder; Table 3.1 of the report.",
             notes="Slide 4 (about 1 minute). We chose five real, public datasets: three in health care and two in agriculture, one for each task type in the brief. Point to the 'Rows used' column: these are the modelling counts after each pair's eligibility rules, not the raw downloads. D1 is a time-ordered panel, so it is evaluated by rolling forecast years. D2's target is continuous spending that we turn into bands. D3 is the imbalance study, D4 the big-data study with 174 sensor features, and D5 the multilabel study. Hand over: 'The next slide shows why the spending data needed special treatment.'"),
        dict(title="5 · Why these datasets, and why spending needs bands",
             bullets=["Each dataset matches one task: continuous yield, skewed spending, a rare readmission outcome, many crops from many sensors, and co-occurring conditions",
                      "All are documented and openly licensed; person-level files stay off GitHub",
                      "MEPS 2022: 14.5% of adults spent $0; the top 5% account for 44.7% of spending",
                      "So D2 predicts three ordered bands learned on the log scale: ≤ $25, $25–$2,474, > $2,474"],
             image=FIG / "D2_fig_target_distribution.png",
             source="Figure: D2/d2_results/figures/target_distribution.png (MEPS HC-243, 17,909 adults).",
             notes="Slide 5 (about 1 minute). Each dataset was chosen because its structure forces the technique the brief asks for. Spending is the clearest example: on the left, raw dollars are extremely skewed; on the right, on the log scale, there is a spike of people who spent nothing next to a bell-shaped body. Equal-width bins would put almost everyone in one band, so we learn three bands on the log scale inside each training fold. Low is essentially no use of care, Medium is some use and High is substantial use. Hand over to the methodology slides."),
    ])
    deck(SLI / "D2_study_slides.pptx", [
        dict(title="D2 · Spending bands: how the target was built",
             bullets=["17,909 adults, MEPS 2022; 20 survey predictors; 291 spending and use columns excluded",
                      "Compared: continuous (regress then bin), equal-frequency bins, log1p + K-means bins",
                      "Edges learned inside every training fold: K-means ≈ $25 and $2,474; equal frequency ≈ $764 and $5,077",
                      "K-means bands explain 91.5% of the variance of log spending (equal frequency 71.8%)",
                      "Survey weights not used: results describe the sample"],
             image=FIG / "D2_fig_binning_comparison.png",
             source="Sources: D2/d2_results/class_distribution.csv, D2/results/stage4/cut_points_and_class_counts.csv.",
             notes="D2 slide 1 (1 minute, Benoni). Our question is whether survey answers alone can place an adult in a low, medium or high spending band. We removed every spending, payment and visit variable, because they add up to the target. We compared three ways of handling the target. Equal-frequency bins give three equal groups but cut through the middle of the distribution. K-means on log spending finds the natural gaps: Low is essentially people who used no care, Medium is up to about $2,474 and High is above that. All edges are learned on training folds only. We did not apply the survey weights, so the results describe our sample, not the US population."),
        dict(title="D2 · Results: gradient boosting, and few far mistakes",
             bullets=["Best: gradient boosting, K-means bands, all features: validation macro-F1 0.570 ± 0.012",
                      "Test (used once): macro-F1 0.575, balanced accuracy 0.564, QWK 0.521, accuracy 61.3%",
                      "Statistically tied with RF, MLP and LR; k-NN significantly worst",
                      "K-means bands cut Low ↔ High mistakes from 7–8% to about 3% (test: 103 of 3,582)",
                      "Predicting dollars first was significantly worse (macro-F1 −0.015)"],
             image=FIG / "D2_fig_test_confusion_matrix.png",
             source="Sources: D2/results/stage4/cv_metrics_mean_sd.csv, final_test_scores.csv, error_types_adjacent_vs_far.csv, test_confusion_matrix.png.",
             notes="D2 slide 2 (1 minute, Darkwah). Gradient boosting with K-means bands had the highest macro-F1, 0.570, and scored 0.575 on the untouched test set, so it is not overfitting. It is statistically tied with random forest, the MLP and logistic regression, so logistic regression is a good transparent alternative. Look at the corners of the matrix: only 63 low spenders were predicted high and 40 high spenders predicted low, 2.9% of adults. Most errors are between neighbouring bands. The main weakness is the Low band: 42% recall, because many light users look like non-users. Balanced class weights raise Low recall to 0.66 if missing non-users matters more."),
    ])


if __name__ == "__main__":
    write_tables()
    A, Bk = part_a(), part_b()
    write_docx(A, REP / "D2_PartA_Contribution.docx"); write_md(A, REP / "D2_PartA_Contribution.md", "figures/")
    write_docx(Bk, REP / "Chapters_2_3_Related_Work_and_Datasets.docx"); write_md(Bk, REP / "Chapters_2_3_Related_Work_and_Datasets.md", "figures/")
    (REP / "bibliography.md").write_text("# Bibliography (APA 7) · Chapters 2–3\n\nEach entry was checked against the publisher, DOI or repository record on 2 January 2027. "
        f"{len(LIT)} distinct literature references plus {len(REFS) - len(LIT)} dataset citations.\n\n" +
        "\n\n".join(sorted(REFS.values(), key=lambda s: s.lower().replace('*', ''))) + "\n")
    print("wrote bibliography")
    write_slides()
