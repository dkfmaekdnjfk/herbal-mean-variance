"""Hypothetical fixed-baseline herb add-on models; no fitted herbal parameters."""
from dataclasses import dataclass
import numpy as np

@dataclass(frozen=True)
class Case:
    key: str
    title: str
    signal: float
    noise: float
    direct: float

CASES = (
    Case('extraction', 'Extraction temperature', .30, .12, .60),
    Case('ph', 'Local pH', .40, .12, .60),
    Case('modulation', 'Exposure modulation', 1.4, .08, .12),
)

def quadrature(n=48):
    nodes, weights = np.polynomial.legendre.leggauss(n)
    return nodes[:, None], nodes[None, :], weights[:, None] * weights[None, :] / 4

def components(case, b, x, eta, strength=1., noise_mult=1., neutral=False):
    """Signal of H and B in dimensionless units, conditional on same (x,eta)."""
    if case.key == 'extraction':
        a = 1 + .45*x
        dependence = 0 if neutral else case.signal*strength*x
        added = b*(case.direct - dependence + case.noise*noise_mult*eta)
    elif case.key == 'ph':
        a = 1 + .50*np.tanh(1.2*x)/np.tanh(1.2)
        dependence = 0 if neutral else case.signal*strength*np.tanh(.8*x)/np.tanh(.8)
        added = b*(case.direct - dependence + case.noise*noise_mult*eta)
    elif case.key == 'modulation':
        a = 1 + .50*x/(1 + (0 if neutral else case.signal*strength)*b)
        added = b*(case.direct + case.noise*noise_mult*eta)
    else:
        raise ValueError(case.key)
    return a, added

def response(z, K=1., linear=False):
    if linear:
        return 1/(K+1) + K/(K+1)**2*(z-1)
    if np.any(z <= 0):
        raise ValueError('Signal must be strictly positive')
    return z/(K+z)

def moments(value, weights):
    mean = np.sum(value*weights)
    return float(mean), float(np.sum(weights*(value-mean)**2))

def evaluate(case, b, *, strength=1., noise_mult=1., K=1., neutral=False, linear=False, n=48):
    x, eta, w = quadrature(n)
    a, add = components(case,b,x,eta,strength,noise_mult,neutral)
    z = a + add
    mu, var = moments(response(z,K,linear),w)
    zm, zv = moments(z,w)
    return {'mean':mu, 'variance':var, 'input_mean':zm, 'input_variance':zv}

def competitor(case, b=1., K=1., n=48):
    """Distinct direct-effect candidate, same H and noise; assumed, not measured."""
    x,eta,w=quadrature(n)
    base=components(case,0,x,eta)[0]
    z=base+b*(.80+.12*eta)
    return moments(response(z,K),w)
