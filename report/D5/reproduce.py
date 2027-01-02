"""Regenerate D5's aggregate table and two figures from the saved repository files.
Run with Python 3.12 and D5/requirements.txt. No training or respondent data needed.
Optional --execution points to a local copy of D5/execution from PR 17.
"""
from pathlib import Path
import argparse
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

HERE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("--repo", type=Path, default=HERE.parents[1])
parser.add_argument("--execution", type=Path)
parser.add_argument("--rerun-results", type=Path, help="Fresh D5/results folder, outside the reference checkout")
args = parser.parse_args()
s3 = args.repo / "D5/results/stage3"
s4 = args.repo / "D5/results/stage4"
cohort = json.loads((s3 / "cohort.json").read_text())
labels = pd.read_csv(s3 / "label_audit.csv")
assert cohort["rows"] - cohort["incomplete_outcomes"] == cohort["eligible"] == 673895
assert cohort["n_sample"] == cohort["development"] + cohort["holdout"] == 150000
np.testing.assert_allclose(labels.sample_positives / 150000, labels.sample_prevalence)
np.testing.assert_allclose(labels.sample_positives.sum() / 150000, cohort["cardinality"])
keys = ["model", "features", "policy"]
idx = keys + ["fold"]
metrics = ["macro_f1","micro_f1","hamming_loss","exact_match","jaccard","ranking_loss","coverage_error"]
def indexed(path, indices=idx):
    return pd.read_csv(path).set_index(indices, verify_integrity=True).sort_index()
trained = indexed(s3 / "fold_scores.csv")
folds = indexed(s4 / "metrics_by_fold.csv")
summary = indexed(s4 / "summary.csv", keys)
assert len(folds)==200 and len(summary)==20 and folds.index.equals(trained.index)
assert folds.groupby(level=keys).size().eq(10).all() and folds.index.get_level_values("fold").nunique()==10
assert np.isfinite(folds[metrics].values).all()
np.testing.assert_allclose(folds[metrics], trained[metrics], rtol=0, atol=1e-10)
per_label = indexed(s4 / "per_label_by_fold.csv", idx+["label"])
assert len(per_label) == 1200
np.testing.assert_allclose(per_label.groupby(level=idx).f1.mean(),folds.macro_f1,rtol=0,atol=1e-10)
for col in metrics + ["fit_s","inference_s"]:
    for stat in ["mean","std"]:
        values = (folds if col in metrics else trained).groupby(level=keys)[col].agg(stat)
        np.testing.assert_allclose(values,summary[col+"_"+stat],rtol=0,atol=1e-10)
test = pd.read_csv(s4 / "holdout_by_label.csv")
assert (test.tp+test.tn+test.fp+test.fn).eq(30000).all()
assert (test.tp+test.fn).eq(test.positive).all()
h = pd.read_csv(s4 / "holdout_metrics.csv").iloc[0]
np.testing.assert_allclose([test.f1.mean(), (test.fp+test.fn).sum()/180000,
                            2*test.tp.sum()/(2*test.tp+test.fp+test.fn).sum()],
                           [h.macro_f1,h.hamming_loss,h.micro_f1],rtol=0,atol=1e-10)
chosen = ("Boosting","all","original")
assert summary.macro_f1_mean.idxmax()==chosen
print("Matched 200 rows, 1,400 metrics, 1,200 label rows, 20 summaries and the saved test aggregates.")
if args.execution:
    audit=indexed(args.execution / "fold_audit.csv")
    assert audit.index.equals(folds.index)
    np.testing.assert_allclose(audit.saved_macro_f1, folds.macro_f1, rtol=0, atol=1e-10)
    np.testing.assert_allclose(abs(audit.rerun_macro_f1 - folds.macro_f1), audit.abs_delta_macro_f1, rtol=0, atol=1e-10)
    cols = ["abs_delta_"+m for m in metrics]
    delta = audit[cols]
    assert np.isfinite(delta.values).all() and (delta>=0).all().all()
    comp = indexed(args.execution/"rerun_comparison.csv",["table","metric"])
    for f in ["stage3/fold_scores.csv","stage4/metrics_by_fold.csv"]:
        for m in metrics:
            row = comp.loc[(f,m)]
            d=delta["abs_delta_"+m]
            assert row.matched_rows==200 and (d>1e-10).sum()==row["outside_1e-10"]
            np.testing.assert_allclose(d.max(),row.max_absolute_difference,rtol=0,atol=1e-10)
    changed = delta.max(axis=1)>1e-10
    assert not changed.loc[chosen].any()
    rerun=audit.groupby(level=keys).rerun_macro_f1.mean()
    assert rerun.idxmax()==chosen
    print("Rows over tolerance by learner", changed.groupby(level="model").sum().to_dict())
    print("Any metric, macro-F1, thresholds, candidates", int(changed.sum()),
          int((audit.abs_delta_macro_f1>1e-10).sum()),int((audit.changed_threshold_count>0).sum()),
          int(audit.candidate_changed.sum()))
    print("Largest absolute change in mean macro-F1",abs(rerun-summary.macro_f1_mean).nlargest(1))
if args.rerun_results:
    reference = (args.repo/"D5/results").resolve()
    rerun = args.rerun_results.resolve()
    if rerun.samefile(reference):
        raise ValueError("Use a separate validation checkout")
    checks = [
        ("stage3/fold_scores.csv",idx,metrics),
        ("stage3/best_settings.csv",idx,["candidate"]+cohort["labels"]),
        ("stage4/metrics_by_fold.csv",idx,metrics),
        ("stage4/summary.csv",keys,[m+"_"+stat for m in metrics for stat in ["mean","std"]]),
        ("stage4/per_label_by_fold.csv",idx+["label"],["threshold","precision","recall","f1","positive","tn","fp","fn","tp"]),
        ("stage4/permutation_summary.csv",["feature"],["drop_f1_mean","drop_f1_std"])
    ]
    for file, index, cols in checks:
        left = indexed(reference/file,index)[cols]
        right = indexed(rerun/file,index)[cols]
        if not left.index.equals(right.index) or not np.isfinite(right.to_numpy()).all():
            raise ValueError("Mismatched keys or missing results in "+file)
        diff=(left-right).abs()
        bad=diff.max(axis=1)>1e-10
        print(file, "rows",len(bad),"changed",int(bad.sum()),"largest absolute difference",float(diff.max().max()))
        if bad.any():
            print(diff[bad].to_string())
    saved_config=json.loads((reference/"stage4/selection.json").read_text())
    rerun_config=json.loads((rerun/"stage4/selection.json").read_text())
    print("Full development selection matches",saved_config==rerun_config)
report=summary.sort_values("macro_f1_mean",ascending=False).reset_index()
report.insert(0,"status","Approved reference")
report.insert(4,"outer_folds",10)
report.insert(5,"input_count",report.features.map({"all":12,"selected":8}))
report.to_csv(HERE/"D5_validation.csv",index=False,encoding="utf-8-sig",float_format="%.10f")
folder=HERE/"figures"
folder.mkdir(exist_ok=True)
blue,teal,grey="#173A57","#007369","#415569"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":11.5,"text.color":blue,
                     "xtick.color":grey,"ytick.color":blue,"axes.labelcolor":grey})
def graph(values,names,units,name,tag,xmax,ticks,fmt,labels,err=None):
    fig,ax=plt.subplots(figsize=(9.6,4.2),dpi=200)
    fig.subplots_adjust(left=.245,right=.95,top=.88,bottom=.21)
    y=np.arange(len(names))
    ax.barh(y,values,height=.55,color=[teal if i in tag else blue for i in y],
            xerr=err,error_kw=dict(ecolor=grey,capsize=3,elinewidth=1.1))
    ax.set_yticks(y,names)
    ax.set_xlim(0,xmax)
    ax.set_xticks(ticks,[fmt(v) for v in ticks])
    ax.invert_yaxis()
    ax.tick_params(axis="both",length=0,pad=7)
    ax.spines[:].set_visible(False)
    ax.set_axisbelow(True)
    ax.xaxis.grid(color="#d8e1e5",linewidth=.7)
    for i,label in enumerate(labels):
        ax.text(values[i]+(0 if err is None else err[i])+.014*xmax,i,label,va="center",fontsize=11,weight="bold")
    ax.set_xlabel(units,labelpad=9,fontsize=11)
    fig.text(.245,.94,"D5    /    APPROVED REFERENCE",fontsize=10,weight="bold",color="#9A3C25")
    fig.savefig(folder/name,facecolor="white",metadata={"Software":"Matplotlib"})
    plt.close(fig)
a=labels.sort_values("sample_prevalence",ascending=False)
graph(a.sample_prevalence.to_numpy()*100,a.condition,"Respondents with the condition (%)",
      "D5_prevalence.png",[0,5],52,range(0,51,10),lambda x:str(x),
      [f"{v:.2%}" for v in a.sample_prevalence])
perm=indexed(s4/"permutation_summary.csv",["feature"])
trials=pd.read_csv(s4/"permutation_trials.csv").groupby("feature").drop_f1
np.testing.assert_allclose(perm.drop_f1_mean,trials.mean(),rtol=0,atol=1e-10)
np.testing.assert_allclose(perm.drop_f1_std,trials.std(),rtol=0,atol=1e-10)
most=perm.nlargest(6,"drop_f1_mean")
names={"age_years":"Age","general_health":"Self-rated health","physical_unhealthy_days_30d":"Poor physical health days",
       "sex":"Sex","alcohol_any_30d":"Alcohol use","usual_care_place":"Regular care"}
graph(most.drop_f1_mean.to_numpy(),[names[x] for x in most.index],"Decrease in validation macro-F1 after shuffling",
      "D5_importance.png",[0,1],.079,np.arange(0,.071,.01),lambda x:f"{x:.2f}",
      [f"{v:.4f}" for v in most.drop_f1_mean],most.drop_f1_std.to_numpy())
