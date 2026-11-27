"""Generate complete grids and independent numerical checks."""
from pathlib import Path
import csv, json
import numpy as np
from model import P, valid, linear, threshold, quadrature, monte_carlo
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'results/final/261029_multilayer_minimal'; OUT.mkdir(parents=True,exist_ok=True)
D=np.linspace(0,0.2,81); S=np.linspace(0,0.28,81); QS=[0,0.025,0.05]
rows=[]
for q in QS:
 for d in D:
  for s in S:
   if not valid(d,q,s): raise ValueError((d,q,s))
   r=linear(d,q,s)
   rows.append({'q':q,'d':d,'s':s,**r,'delta_v':r['var_b']-r['var_a'],
                'ratio':r['var_b']/r['var_a'],'threshold':threshold(d,q)})
with (OUT/'linear_grid.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
# Nonlinear grid: same predeclared domain; separate 20-point quadrature and 30-point convergence checks.
sat=[]
for d in D:
 for s in S:
  r=quadrature(d,0.05,s,20);sat.append({'d':d,'s':s,**r,'delta_v':r['var_b']-r['var_a'],'ratio':r['var_b']/r['var_a']})
with (OUT/'saturation_grid.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=sat[0]);w.writeheader();w.writerows(sat)
checks=[]
for d,q,s in [(0.15,.05,.1),(.15,.05,.2),(.0,.05,.1),(.2,.05,.28),(.1,.025,.15)]:
 analytic=linear(d,q,s); quad=quadrature(d,q,s,20); quad30=quadrature(d,q,s,30); mc=monte_carlo(d,q,s)
 err=max(abs(quad[k]-quad30[k]) for k in quad)
 assert err < 1e-9,err
 for k in ('mean_a','mean_b','var_a','var_b'):
  assert abs(analytic[k]-mc[k])<0.002,(k,analytic[k],mc[k])
 for k in ('mean_a','mean_b','var_a','var_b'):
  assert abs(quad[k]-mc['sat_'+k])<0.002,(k,quad[k],mc['sat_'+k])
 checks.append(dict(d=d,q=q,s=s,linear=analytic,saturation=quad,mc=mc,quadrature_max_abs_error=err))
# Independent, equal additive noise e after output: variance difference must be unchanged.
for r in rows:
 assert abs(((r['var_b']+.01)-(r['var_a']+.01))-r['delta_v'])<1e-14
summary={'domain':{'d':[0,0.2,81],'s':[0,0.28,81],'q':QS},'params':vars(P),'checks':checks,
 'quadrature':'20-point product Gauss-Legendre; 30-point checks', 'mc':'500000 per check, seed=261029',
 'grid_rows':len(rows),'sat_rows':len(sat),'noise_variance':.01}
(OUT/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
print('linear grid:',len(rows),'saturated:',len(sat),'max quad check:',max(c['quadrature_max_abs_error'] for c in checks))
