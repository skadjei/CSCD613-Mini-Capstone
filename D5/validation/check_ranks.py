"""Read only. Run with the D5 pinned packages from any working directory."""
from pathlib import Path
from itertools import combinations
import numpy as np
import pandas as pd
from scipy.stats import studentized_range, friedmanchisquare

base = Path(__file__).resolve().parent
def read(path):
    return pd.read_csv(base/path, float_precision='round_trip')

scores = read('fold_scores.csv')
keys = ['features','policy','fold','model']
ref = read('../results/stage3/fold_scores.csv')
def ordered(df):
    return df.set_index(keys,verify_integrity=True).sort_index()
s, r = ordered(scores), ordered(ref)
assert len(s)==200 and s.index.equals(r.index)
np.testing.assert_allclose(s.approved_macro_f1,r.macro_f1,atol=1e-12,rtol=0)
pairs = ['features','policy','model_a','model_b']
def indexed(path):
    return read(path).set_index(pairs,verify_integrity=True).sort_index()
approved = indexed('../results/stage4/nemenyi.csv')
rerun = indexed('rerun_nemenyi.csv')
assert approved.index.equals(rerun.index) and len(approved)==40
k,n = 5,10
se = np.sqrt(k*(k+1)/(6*n))
cd = studentized_range.ppf(.95,k,np.inf)*se/np.sqrt(2)
print('Critical difference', cd)
for label,table,source in [('approved',approved,'../results/stage4/friedman.csv'),('new',rerun,'rerun_friedman.csv')]:
    gates=read(source).set_index(['features','policy'],verify_integrity=True)
    for panel,rows in scores.groupby(['features','policy']):
        matrix=rows.pivot(index='fold',columns='model',values=label+'_macro_f1')
        assert matrix.shape==(n,k) and np.isfinite(matrix.values).all()
        gate=gates.loc[panel]
        np.testing.assert_allclose(friedmanchisquare(*matrix.values.T).statistic,gate.friedman,atol=1e-10)
        assert gate.p_holm<.05 and gate.gate_passed
        mean=matrix.rank(axis=1,ascending=False,method='average').mean()
        subset=table.loc[panel]
        assert {frozenset(p) for p in subset.index}=={frozenset(p) for p in combinations(matrix.columns,2)}
        for (a,b),row in subset.iterrows():
            gap=abs(mean[a]-mean[b])
            p=studentized_range.sf(gap*np.sqrt(2)/se,k,np.inf)
            np.testing.assert_allclose([gap,p],[row.absolute_rank_gap,row.p_nemenyi],rtol=0,atol=1e-10)
            assert (gap>cd)==(p<.05)==row.supported_in_panel
    scores[label+'_rank']=scores.groupby(keys[:3])[label+'_macro_f1'].rank(ascending=False)
changed=approved.supported_in_panel!=rerun.supported_in_panel
assert changed.sum()==3 and approved[changed].index.equals(indexed('nemenyi_changes.csv').index)
print('Verified 40 Nemenyi comparisons in each run. Changed decisions:')
for key in approved[changed].index:
    print(key, approved.loc[key].p_nemenyi,rerun.loc[key].p_nemenyi)
print(scores.loc[scores.approved_rank!=scores.new_rank,keys+['approved_rank','new_rank']].to_string(index=False))
