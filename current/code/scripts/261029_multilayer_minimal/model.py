"""Exact linear moments and bounded Gauss quadrature for the hypothetical cascade."""
from dataclasses import dataclass
import numpy as np
from numpy.polynomial.legendre import leggauss

@dataclass(frozen=True)
class Params:
    mu_a: float = 1.0
    mu_b: float = 0.5
    a: float = 0.2
    r0: float = 0.5
    K: float = 0.5

P = Params()

def valid(d, q, s):
    root = np.sqrt(3)
    return (P.mu_a - root * P.a > 0 and P.mu_b - root * (d + q) >= 0
            and 0 <= P.r0 * (1 - root * s) and P.r0 * (1 + root * s) <= 1)

def linear(d, q, s):
    va = P.a**2
    vb = (P.a-d)**2 + q**2
    ma, mb = P.mu_a, P.mu_a + P.mu_b
    output_a = P.r0**2 * ((1+s*s)*va + s*s*ma**2)
    output_b = P.r0**2 * ((1+s*s)*vb + s*s*mb**2)
    cov = P.r0**2 * (-(1+s*s)*P.a*d + s*s*P.mu_a*P.mu_b)
    return dict(manufacture_a=va, manufacture_b=vb, mean_a=P.r0*ma,
                mean_b=P.r0*mb, var_a=output_a, var_b=output_b, covariance=cov)

def threshold(d, q):
    delta = P.a**2-((P.a-d)**2+q*q)
    M = (P.mu_a+P.mu_b)**2-P.mu_a**2
    return np.sqrt(delta/(M-delta)) if 0 < delta < M else np.nan

def quadrature(d, q, s, n=20):
    """Product Gauss-Legendre expectation for independent standardized uniforms."""
    x, w = leggauss(n)
    x = x*np.sqrt(3); w = w/2
    X, Z, Y = np.meshgrid(x,x,x,indexing='ij')
    W = w[:,None,None]*w[None,:,None]*w[None,None,:]
    ca = P.mu_a+P.a*X
    cb = P.mu_b-d*X+q*Z
    R = P.r0*(1+s*Y)
    ta=R*ca; tb=R*(ca+cb)
    fa=ta/(P.K+ta); fb=tb/(P.K+tb)
    def moment(v):
        m=np.sum(W*v); return float(m),float(np.sum(W*(v-m)**2))
    ma,va=moment(fa); mb,vb=moment(fb)
    return dict(mean_a=ma, mean_b=mb, var_a=va, var_b=vb)

def monte_carlo(d,q,s,n=500000,seed=261029):
    rng=np.random.default_rng(seed)
    x,z,y=rng.uniform(-np.sqrt(3),np.sqrt(3),(3,n))
    ca=P.mu_a+P.a*x; cb=P.mu_b-d*x+q*z; r=P.r0*(1+s*y)
    a=r*ca; b=r*(ca+cb)
    return {'mean_a':float(a.mean()),'mean_b':float(b.mean()),'var_a':float(a.var()),'var_b':float(b.var()),
            'sat_mean_a':float((a/(P.K+a)).mean()),'sat_mean_b':float((b/(P.K+b)).mean()),
            'sat_var_a':float((a/(P.K+a)).var()),'sat_var_b':float((b/(P.K+b)).var())}
