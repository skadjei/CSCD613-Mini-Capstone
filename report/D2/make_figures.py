"""Stage 5 figures for D2 Part A and Chapter 3 (Part B).
Run from the repository root:  python report/D2/make_figures.py
Inputs are the aggregate CSVs already in the repository. The D1 panel figure also needs the
FAOSTAT Africa zip (downloaded by the D1 notebooks) and is skipped if it is not available."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "report" / "D2" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
BLUE, ORANGE, GREY, DARK = "#2b6cb0", "#dd6b20", "#a0aec0", "#1a202c"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})


def save(fig, name):
    fig.tight_layout(); fig.savefig(OUT / name, dpi=200, bbox_inches="tight"); plt.close(fig); print("wrote", name)


# ---------- D2: errors that cross two bands (Low <-> High), validation folds ----------
e = pd.read_csv(ROOT / "D2/results/stage4/error_types_adjacent_vs_far.csv")
e = e[e.Features == "All features"]
algs = ["LR", "KNN", "RF", "GB", "MLP", "REG"]
fig, ax = plt.subplots(figsize=(7.5, 3.6))
x = np.arange(len(algs))
for k, (b, c) in enumerate([("Equal frequency", GREY), ("log1p + K-means", BLUE)]):
    v = e[e.Binning == b].set_index("Algorithm").loc[algs, "Low ↔ High errors %"]
    bars = ax.bar(x + (k - .5) * .38, v, .38, color=c, label=b)
    ax.bar_label(bars, fmt="%.1f", fontsize=8)
ax.set_xticks(x, ["LR", "k-NN", "RF", "GB", "MLP", "Regress-\nthen-bin"])
ax.set(ylabel="% of validation adults", title="Errors that cross two bands (true Low ↔ predicted High, or reverse)")
ax.legend(frameon=False)
save(fig, "D2_fig_far_errors.png")

# ---------- D2: three target approaches, macro-F1 and ordinal MAE (validation mean ± SD) ----------
m = pd.read_csv(ROOT / "D2/results/stage4/cv_metrics_mean_sd.csv")
m = m[m.Features == "All features"]
def split(col):
    s = m[col].str.split(" ± ", expand=True).astype(float); return s[0], s[1]
m["f1"], m["f1sd"] = split("Macro-F1 ↑"); m["mae"], m["maesd"] = split("MAE (bins) ↓")
fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
for ax, (col, sd, lab) in zip(axes, [("f1", "f1sd", "Macro-F1 (higher is better)"), ("mae", "maesd", "Ordinal MAE in bands (lower is better)")]):
    for k, (b, c) in enumerate([("Equal frequency", GREY), ("log1p + K-means", BLUE)]):
        d = m[m.Binning == b].set_index("Algorithm").loc[algs]
        ax.bar(x + (k - .5) * .38, d[col], .38, yerr=d[sd], color=c, label=b, capsize=2)
    ax.set_xticks(x, ["LR", "k-NN", "RF", "GB", "MLP", "REG"]); ax.set_title(lab)
    lo = (m[col] - m[sd]).min(); hi = (m[col] + m[sd]).max(); ax.set_ylim(lo - .02, hi + .01)
axes[0].legend(frameon=False, fontsize=8)
save(fig, "D2_fig_target_approaches.png")

# ---------- Chapter 3: D5 label prevalence ----------
la = pd.read_csv(ROOT / "D5/results/stage3/label_audit.csv")
la = la.sort_values("sample_prevalence")
fig, ax = plt.subplots(figsize=(7, 3.2))
bars = ax.barh(la.condition, la.sample_prevalence * 100, color=[ORANGE if p < .05 else BLUE for p in la.sample_prevalence])
ax.bar_label(bars, labels=[f"{p*100:.1f}%  ({n:,})" for p, n in zip(la.sample_prevalence, la.sample_positives)], fontsize=8, padding=3)
ax.set(xlabel="% of the 150,000 sampled respondents", title="D5 · Share of respondents with each condition (BRFSS 2021/2023 via HCDD)")
ax.set_xlim(0, 55)
save(fig, "D5_fig_label_prevalence.png")

# ---------- Chapter 3: D1 yield skew and persistence (needs the FAOSTAT zip) ----------
d1 = ROOT / "D1"
zip_candidates = [d1 / "Production_Crops_Livestock_E_Africa.zip", Path("Production_Crops_Livestock_E_Africa.zip")] + [Path(a) for a in sys.argv[1:]]
zp = next((p for p in zip_candidates if p.is_file()), None)
if zp is None:
    print("D1 figure skipped: FAOSTAT zip not found (pass its path as an argument)")
else:
    sys.path.insert(0, str(d1))
    import d1_models as M
    D = M.load_panel(zp)
    panel = pd.concat([D["train"], D["test"]])
    y, lag = panel["Yield_kg_ha"].to_numpy(float), panel["Yield_lag1"].to_numpy(float)
    ch = np.log(y / lag)[(y > 0) & (lag > 0)]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.5))
    axes[0].hist(np.log10(y[y > 0]), bins=60, color=BLUE)
    axes[0].set(xlim=(1, 5.5), title="Yield is right-skewed (log10 scale)", xlabel="log10 yield (kg/ha)", ylabel="Country-crop-years")
    axes[1].hist(np.clip(ch * 100, -60, 60), bins=80, color=BLUE)
    within = (np.abs(ch) < np.log(1.10)).mean() * 100
    axes[1].axvspan(-10, 10, color=ORANGE, alpha=.15)
    axes[1].set(title=f"Year-on-year change: {within:.0f}% of rows within ±10%", xlabel="log change from last year (%, clipped at ±60)")
    save(fig, "D1_fig_yield_skew_persistence.png")
    json.dump({"rows": int(len(panel)), "within_10pct": round(within, 1)}, open(OUT / "D1_fig_numbers.json", "w"))
