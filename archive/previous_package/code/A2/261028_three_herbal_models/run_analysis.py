"""Compute complete specified grids and comparisons, reproducibly."""
from pathlib import Path
import csv,json
import numpy as np
from model import CASES,evaluate,competitor
from plots import make_plots
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'results/final/261028_three_herbal_models'
OUT.mkdir(parents=True, exist_ok=True)

def write(name, rows):
    with (OUT/name).open('w',newline='') as f:
        w=csv.DictWriter(f, fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

doses=np.linspace(0,2,201)
rows=[];sens=[]; choices=[]; summary=[]
for case in CASES:
    base=evaluate(case,0)
    for b in doses:
        real=evaluate(case,float(b)); neutral=evaluate(case,float(b),neutral=True)
        linear=evaluate(case,float(b),linear=True); neutral_lin=evaluate(case,float(b),neutral=True,linear=True)
        rows.append(dict(case=case.key,b=float(b),**real,neutral_variance=neutral['variance'],linear_variance=linear['variance'],neutral_linear_variance=neutral_lin['variance'],variance_ratio=real['variance']/base['variance'],mean_diff=real['mean']-base['mean']))
    for strength in (0.,.5,1.,1.5,2.):
        for noise in (0.,1.,2.,4.):
            for K in (.5,1.,2.,10.):
                ref=evaluate(case,0,K=K); val=evaluate(case,1,strength=strength,noise_mult=noise,K=K)
                ctl=evaluate(case,1,strength=strength,noise_mult=noise,K=K,neutral=True)
                sens.append(dict(case=case.key,strength=strength,noise_multiplier=noise,K=K,mean_diff=val['mean']-ref['mean'],variance_ratio=val['variance']/ref['variance'],mechanism_diff=val['variance']-ctl['variance'],success=val['mean']>=ref['mean'] and val['variance']<ref['variance']))
    rr=[r for r in rows if r['case']==case.key]
    comp_mu,comp_var=competitor(case)
    for lam in np.linspace(0,1000,401):
        best=max(rr,key=lambda r:r['mean']-lam*r['variance'])
        choices.append(dict(case=case.key,lambda_=float(lam),best_b=best['b'],mean=best['mean'],variance=best['variance'],utility=best['mean']-lam*best['variance']))
    one=rr[100]; best=min(rr,key=lambda r:r['variance'])
    den=comp_var-one['variance']
    boundary=(comp_mu-one['mean'])/den if den else None
    summary.append(dict(case=case.key,baseline=base,b1=one,min_variance=best,competitor={'mean':comp_mu,'variance':comp_var},pair_lambda=boundary))
write('dose_grid.csv',rows);write('sensitivity.csv',sens);write('choice_grid.csv',choices)
(OUT/'summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False))
make_plots(rows,choices,OUT)
for s in summary:
    print(s['case'], 'baseline',s['baseline']['mean'],s['baseline']['variance'],'b1',s['b1']['mean'],s['b1']['variance'],'minimum',s['min_variance']['b'],s['min_variance']['variance'],'competitor',s['competitor'],'lambda',s['pair_lambda'])
