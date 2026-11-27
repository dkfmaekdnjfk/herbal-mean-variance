"""Independent checks: exact moments, quadrature convergence, grid completeness."""
import csv,json,math
from pathlib import Path
import numpy as np
from model import CASES, evaluate, components, quadrature, moments
ROOT=Path(__file__).resolve().parents[3]
out=ROOT/'results/final/261028_three_herbal_models'
assert len(list(csv.DictReader((out/'dose_grid.csv').open())))==603
assert len(list(csv.DictReader((out/'sensitivity.csv').open())))==240
assert len(list(csv.DictReader((out/'choice_grid.csv').open())))==1203
for case in CASES:
    for b in [0., .5, 1., 2.]:
        a=evaluate(case,b,n=48); z=evaluate(case,b,n=96)
        assert abs(a['mean']-z['mean'])<1e-10 and abs(a['variance']-z['variance'])<1e-10
        x,e,w=quadrature(64); ah,bh=components(case,0,x,e); ab,bb=components(case,b,x,e)
        delta=ab+bb-ah-bh
        _,va=moments(ah+bh,w); _,vd=moments(delta,w)
        cov=float(np.sum(w*((ah+bh)-np.sum(w*(ah+bh)))*(delta-np.sum(w*delta))))
        _,vz=moments(ab+bb,w)
        assert abs(vz-va-(vd+2*cov))<1e-12
        neutral=evaluate(case,b,neutral=True)
        assert abs(neutral['input_mean']-a['input_mean'])<1e-12
        if case.key=='extraction':
            expected=((.45-b*.30)**2+(b*.12)**2)/3
            assert abs(a['input_variance']-expected)<1e-12
print('PASS: counts, quadrature convergence, increment variance identity, input-mean control, extraction closed form')
