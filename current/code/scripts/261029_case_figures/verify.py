"""Check the plotted grids, model summaries and sign boundary."""
from pathlib import Path
import csv, sys
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'code/scripts/261028_three_herbal_models'))
from model import CASES,evaluate,competitor
rows=list(csv.DictReader((ROOT/'results/final/261028_three_herbal_models/compensation_noise_grid.csv').open()))
assert len(rows)==36663
rows=[r for r in rows if r['case']=='extraction']
assert len(rows)==101*121
pairs={(float(r['strength']),float(r['q'])) for r in rows}
assert len(pairs)==len(rows)
assert all(r['mean_ok']=='True' for r in rows)
fail=[r for r in rows if r['variance_ok']=='False']
assert len(fail)==28
assert sum(float(r['q']) <= .6-.3*float(r['strength'])+1e-12 for r in fail)==13
for c,g in [(CASES[0],.8),(CASES[2],1.)]:
    h=evaluate(c,0,n=96); b=evaluate(c,1,strength=g,n=96)
    print(c.key,'mean',h['mean'],b['mean'],'variance ratio',b['variance']/h['variance'])
for g,q in [(0,0),(.8,.12),(.2,.32),(0,.6),(2,.6)]:
    row=next(r for r in rows if abs(float(r['strength'])-g)<1e-10 and abs(float(r['q'])-q)<1e-10)
    a=evaluate(CASES[0],1,strength=g,noise_mult=q/CASES[0].noise,n=96)
    assert np.isclose(float(row['mean']),a['mean'],atol=1e-10)
    assert np.isclose(float(row['variance']),a['variance'],atol=1e-10)
print('PASS: all 12,221 extraction cells unique; mean flags; 28 variance failures, 13 with nonnegative B support; 5 grid points vs 96-point quadrature.')

# The input variance boundary is exact for independent uniform X and eta.
for r in rows:
    g,q=float(r['strength']),float(r['q'])
    ratio=((.45-.30*g)**2+q*q)/(.45**2)
    assert np.isclose(ratio,float(r['linear_variance_ratio']),atol=1e-10)
    assert np.isclose(ratio<1, q*q<.27*g-.09*g*g) or np.isclose(ratio,1,atol=1e-12)

h=evaluate(CASES[0],0,n=96); cm,cv=competitor(CASES[0],n=96)
assert cm>h['mean'] and cv<h['variance'] # C dominates H for all lambda >= 0.
for g,q,wanted in [(.8,.12,.2888888888889),(.2,.32,1.2567901234568)]:
    z=evaluate(CASES[0],1,strength=g,noise_mult=q/.12,n=96)
    assert np.isclose(z['input_variance']/h['input_variance'],wanted,atol=1e-10)
    assert .6-.3*g-q >= 0
b=evaluate(CASES[0],1,strength=.8,noise_mult=1,n=96)
lambda_star=(cm-b['mean'])/(cv-b['variance'])
assert 31.65<lambda_star<31.67
assert np.isclose((b['mean']-lambda_star*b['variance'])-(cm-lambda_star*cv),0,atol=1e-12)
assert all(float(r['mean'])<cm for r in rows if abs(float(r['strength'])-.8)<1e-9 and float(r['q'])<=.36+1e-10)
print('PASS: exact linear boundary vs all 12,221 saved values; nonnegative examples; C dominates H; lambda* at q=.12 =',lambda_star)
