"""Compare fixed-marginal correlated added noise with the original model."""
from pathlib import Path
import csv
import sys
import numpy as np

MODULE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MODULE))
from model import CASES, quadrature, components, response, moments, evaluate, competitor

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / 'results/final/261028_correlated_noise'
RHO = np.linspace(-1, 1, 41)
Q = np.linspace(0, .6, 61)
LAMBDA = 100.

def joint_moments(case, q, rho, *, neutral=False, linear=False, n=48):
    """Mixture of independent uniforms and eta=sign(rho)*X; rho is exact correlation."""
    x, eta, weights = quadrature(n)
    x1 = x[:, 0]
    w1 = np.polynomial.legendre.leggauss(n)[1] / 2
    ax, add = components(case, 1, x, eta, noise_mult=q/case.noise, neutral=neutral)
    z = ax + add
    diag_a, diag_add = components(case, 1, x1, np.sign(rho)*x1,
                                   noise_mult=q/case.noise, neutral=neutral)
    diag_z = diag_a + diag_add
    f = response(z, linear=linear)
    fd = response(diag_z, linear=linear)
    frac = abs(rho)
    m = (1-frac)*np.sum(weights*f) + frac*np.sum(w1*fd)
    second = (1-frac)*np.sum(weights*f*f) + frac*np.sum(w1*fd*fd)
    return float(m), float(max(0., second-m*m))

def calc(case, q, rho, n=48):
    base = evaluate(case, 0, n=n)
    before_linear = evaluate(case, 0, n=n, linear=True)
    cm, cv = competitor(case, n=n)
    mean, var = joint_moments(case, q, rho, n=n)
    neutral_mean, neutral_var = joint_moments(case, q, rho, neutral=True, n=n)
    _, linear_var = joint_moments(case, q, rho, linear=True, n=n)
    choices = [base['mean']-LAMBDA*base['variance'], mean-LAMBDA*var, cm-LAMBDA*cv]
    # Worst-case B increment over [-1,1]^2. For |rho|=1 this is conservative.
    x=np.array([-1.,1.])[:,None]; eta=np.array([-1.,1.])[None,:]
    _, increment=components(case,1,x,eta,noise_mult=q/case.noise)
    return dict(case=case.key,q=q,rho=rho,mean_before=base['mean'],mean_after=mean,
        variance_before=base['variance'],variance_after=var,variance_ratio=var/base['variance'],
        neutral_mean=neutral_mean,neutral_variance_ratio=neutral_var/base['variance'],
        linear_variance_ratio=linear_var/before_linear['variance'],
        mean_ok=mean>=base['mean'],variance_ok=var<base['variance'],
        winner=('H','H+B','H+C')[int(np.argmax(choices))],
        increment_lower_bound=float(np.min(increment)))

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows=[calc(case,float(q),float(rho)) for case in CASES for q in Q for rho in RHO]
    with (OUT/'correlation_grid.csv').open('w',newline='') as file:
        writer=csv.DictWriter(file,fieldnames=rows[0].keys());writer.writeheader();writer.writerows(rows)
    print('Saved',len(rows),'rows')
    for case in CASES:
        for q in (.12,.3,.6):
            for rho in (-1.,0.,1.):
                r=calc(case,q,rho)
                print(case.key,q,rho,'mean',round(r['mean_after'],5),'ratio',round(r['variance_ratio'],5),'linear',round(r['linear_variance_ratio'],5),'neutral',round(r['neutral_variance_ratio'],5),'winner',r['winner'],'Bmin',round(r['increment_lower_bound'],3))

if __name__=='__main__': main()
