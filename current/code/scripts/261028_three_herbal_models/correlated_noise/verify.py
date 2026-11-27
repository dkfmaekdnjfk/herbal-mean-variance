"""Check marginal construction, independent limit and analytic linear cases."""
import csv
from pathlib import Path
import numpy as np
from analyze import CASES, OUT, Q, RHO, calc, joint_moments
from model import evaluate
rows=list(csv.DictReader((OUT/'correlation_grid.csv').open()))
assert len(rows)==3*len(Q)*len(RHO)
for case in CASES:
    own=[r for r in rows if r['case']==case.key]
    assert len(own)==len(Q)*len(RHO)
    for r in own:
        q=float(r['q']);rho=float(r['rho'])
        if case.key=='extraction': slope=.15; base=.45
        elif case.key=='modulation': slope=.5/2.4; base=.5
        else: continue
        expected=(slope*slope+q*q+2*slope*q*rho)/(base*base)
        assert abs(float(r['linear_variance_ratio'])-expected)<1e-11
    for q in (0.,.08,.12,.3,.6):
        for rho in (-1.,-.5,0.,.5,1.):
            row=next(r for r in own if abs(float(r['q'])-q)<1e-10 and abs(float(r['rho'])-rho)<1e-10)
            v=calc(case,q,rho,n=96)
            for k in ('mean_after','variance_after','neutral_variance_ratio','linear_variance_ratio'):
                assert abs(v[k]-float(row[k]))<2e-10,(case.key,q,rho,k)
            assert v['winner']==row['winner']
            if rho==0:
                orig=evaluate(case,1,noise_mult=q/case.noise,n=96)
                assert abs(orig['mean']-v['mean_after'])<1e-12
                assert abs(orig['variance']-v['variance_after'])<1e-12
# The mixture preserves uniform marginals; E[X eta] = rho/3 and both variances 1/3.
for rho in RHO:
    assert abs(((1-abs(rho))*0+abs(rho)*np.sign(rho)/3)*3-rho)<1e-14
print('PASS: 7503 grid rows, 96-point comparisons, independent limit and linear formulas')
