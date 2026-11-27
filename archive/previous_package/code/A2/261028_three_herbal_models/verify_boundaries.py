"""Verify the map without inferring biological probabilities."""
import csv,json,math
from pathlib import Path
import numpy as np
from model import CASES,evaluate,competitor
from boundary_analysis import STRENGTH,NOISE,model_grid,continuous_boundary
root=Path(__file__).resolve().parents[3]/'results/final/261028_three_herbal_models'
rows=list(csv.DictReader((root/'compensation_noise_grid.csv').open()))
assert len(rows)==3*101*121
for c in CASES:
    own=[r for r in rows if r['case']==c.key]; assert len(own)==101*121
    base=evaluate(c,0,n=96);bm,bv=competitor(c,n=96)
    for g in (0.,.5,1.,1.5,2.):
        for q in (0.,.08,.12,.3,.6):
            row=next(x for x in own if abs(float(x['strength'])-g)<1e-12 and abs(float(x['q'])-q)<1e-12)
            val=evaluate(c,1,strength=g,noise_mult=q/c.noise,n=96)
            assert abs(val['mean']-float(row['mean']))<1e-10
            assert abs(val['variance']-float(row['variance']))<1e-10
            assert (val['mean']>=base['mean'])==(row['mean_ok']=='True')
            assert (val['variance']<base['variance'])==(row['variance_ok']=='True')
            u=[base['mean']-100*base['variance'],val['mean']-100*val['variance'],bm-100*bv]
            assert ('H','H+B','H+C')[int(np.argmax(u))]==row['winner']
            if c.key=='extraction':
                expected=((.45-.3*g)**2+q*q)/(.45**2)
                assert abs(float(row['linear_variance_ratio'])-expected)<1e-10
            if c.key=='modulation':
                expected=(1/(1+1.4*g)**2)+(q*q)/(.5**2)
                assert abs(float(row['linear_variance_ratio'])-expected)<1e-10
        boundary=continuous_boundary(c,g)
        if boundary['status']=='crossing':
            val=evaluate(c,1,strength=g,noise_mult=boundary['q']/c.noise,n=96)
            assert abs(val['variance']-base['variance'])<1e-10
weak=list(csv.DictReader((root/'weak_saturation_checks.csv').open()))
assert len(weak)==3
for row in weak:
    case=next(c for c in CASES if c.key==row['case'])
    before=evaluate(case,0,K=10,n=96)
    after=evaluate(case,1,K=10,strength=float(row['strength']),noise_mult=float(row['q'])/case.noise,n=96)
    assert abs(after['variance']/before['variance']-float(row['variance_ratio']))<1e-10
    assert after['mean']>before['mean'] and after['variance']>before['variance']
print('PASS: 36663 rows; 96-point moments/choice, linear conditions, numerical boundary and weak-saturation failure checks')
