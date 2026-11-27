"""Independent vectorized audit of every saved grid row and analytic boundaries."""
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];OUT=ROOT/'results/final/261029_multilayer_minimal'
g=np.genfromtxt(OUT/'linear_grid.csv',delimiter=',',names=True)
h=np.genfromtxt(OUT/'saturation_grid.csv',delimiter=',',names=True)
assert len(g)==19683 and len(h)==6561
assert len(set(zip(g['d'],g['s'],g['q'])))==len(g)
d,s,q=g['d'],g['s'],g['q']
va=.25*(.04+s*s*1.04);vb=.25*((1+s*s)*((.2-d)**2+q*q)+s*s*2.25)
assert np.max(np.abs(g['var_a']-va))<1e-14
assert np.max(np.abs(g['var_b']-vb))<1e-14
assert np.max(np.abs(g['delta_v']-(vb-va)))<1e-14
assert np.max(np.abs(g['ratio']-vb/va))<1e-13
assert np.all(h['mean_b']>h['mean_a'])
z=g[g['q']==.05]
assert np.array_equal(z['d'],h['d']) and np.array_equal(z['s'],h['s'])
assert (sum(z['delta_v']<0),sum(h['delta_v']<0),sum((z['delta_v']>=0)&(h['delta_v']<0)))==(3112,6561,3449)
D=.04-(.05**2+.05**2); M=1.5**2-1
s0=np.sqrt(D/(M-D)); assert abs(s0-.1697250257391052)<1e-14
# At small noise, Jacobian prediction omits only the product's fourth-order term.
for s0test in [.01,.02]:
 exact=.25*((1+s0test**2)*.04+s0test**2)
 delta=.25*(.04+s0test**2)
 assert np.isclose(exact-delta,.25*s0test**2*.04)
print('PASS: 19,683 linear rows, 6,561 saturation rows, counts, boundary and local Jacobian')
