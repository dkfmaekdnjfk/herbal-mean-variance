"""Copied legacy cascade; fixed A with direct-effect or PK-regulating candidates."""
from dataclasses import dataclass
from pathlib import Path
import sys
import importlib.util
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
spec=importlib.util.spec_from_file_location('minimal_model', ROOT/'code/scripts/261029_multilayer_minimal/model.py')
minimal=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=minimal
spec.loader.exec_module(minimal)

@dataclass(frozen=True)
class Config:
    d: float = .15
    q: float = .05
    s: float = .20
    rho: float = 1.0
    beta: float = 0.0
    target2_weight: float = 0.0
    target_noise: float = 0.0
    function_noise: float = 0.0
    interaction: float = 0.0
    K: float = .5
    a_dose: float = 1.0
    candidate_dose: float = 1.0
    beta_max: float = .8
    reg_half: float = .25
    uptake_max: float = .5
    reg_exponent: float = 1.0


def draws(n,seed):
    rng=np.random.default_rng(seed)
    return rng.uniform(-np.sqrt(3),np.sqrt(3),size=(8,n))


def downstream(ea, eb, w1, w2, wf, cfg):
    """The original two parallel target pathways and functional transfer, unchanged."""
    t1=(ea+eb)*(1+cfg.target_noise*w1)
    t2=(.7*ea+.25*eb)*(1+cfg.target_noise*w2)
    combined=t1+cfg.target2_weight*t2+cfg.interaction*t1*t2
    signal=combined*(1+cfg.function_noise*wf)
    f=signal/(cfg.K+signal)
    return {'t1':t1,'t2':t2,'signal':signal,'f':f}


def evaluate(x,cfg,candidate='A'):
    """Return all layers; regulator has no direct target input of its own."""
    X,Z,Y,UA,UB,W1,W2,WF=x
    if candidate not in ('A','effect','regulator','legacy'):
        raise ValueError(candidate)
    p=minimal.P; b=0.0 if candidate=='A' else cfg.candidate_dose
    assert 0 <= cfg.rho <= 1 and 0 <= cfg.beta <= 1 and cfg.s <= .28
    assert 0 <= cfg.beta_max < 1 and 0 <= cfg.uptake_max < 1 and cfg.reg_half>0
    assert cfg.q>=0 and b>=0 and cfg.a_dose>=0
    assert 0 <= cfg.target_noise < 1/np.sqrt(3) and 0 <= cfg.function_noise < 1/np.sqrt(3)
    ca=cfg.a_dose*(p.mu_a+p.a*X)
    cb=b*(p.mu_b-(cfg.d if candidate=='legacy' else 0)*X+cfg.q*Z)
    independent=np.sqrt(1-cfg.rho**2)
    rb=p.r0*(1+cfg.s*(cfg.rho*Y+independent*UB))
    eadded=cb*rb
    assert cfg.reg_exponent > 0
    pd=eadded**cfg.reg_exponent/(cfg.reg_half**cfg.reg_exponent+eadded**cfg.reg_exponent)
    beta_d=cfg.beta_max*pd if candidate=='regulator' else 0.0
    beta_d=b*cfg.beta if candidate=='legacy' else beta_d
    ra=p.r0*(1+cfg.s*((1-beta_d)*cfg.rho*Y+independent*UA))
    if candidate=='regulator':
        # Variable candidate exposure may also affect mean availability, not direct efficacy.
        ra=ra+cfg.uptake_max*pd*(1-ra)
    if min(ra.min(),rb.min(),ca.min(),cb.min()) < -1e-12 or max(ra.max(),rb.max())>1+1e-12:
        raise ValueError('Inputs outside physically specified domain')
    ea=ca*ra;eb=np.zeros_like(eadded) if candidate=='regulator' else eadded
    return {'ca':ca,'cb':cb,'ra':ra,'rb':rb,'ea':ea,'eb':eb,'eadded':eadded,
            **downstream(ea,eb,W1,W2,WF,cfg)}


def compare(x,cfg,candidate='effect'):
    a=evaluate(x,cfg,'A');ab=evaluate(x,cfg,candidate)
    fa,fb=a['f'],ab['f'];ma,mb=float(np.mean(fa)),float(np.mean(fb));va,vb=float(np.var(fa)),float(np.var(fb))
    dm=mb-ma;dv=vb-va
    return {'mean_a':ma,'mean_ab':mb,'var_a':va,'var_ab':vb,'delta_mean':dm,'delta_var':dv,
            'ratio':vb/va,'lambda_star':dm/dv if dm>0 and dv>0 else None,
            'cov_ab':float(np.mean((ab['ea']-np.mean(ab['ea']))*(ab['eb']-np.mean(ab['eb'])))),
            'r_a_mean':float(a['ra'].mean()),'r_a_ab_mean':float(ab['ra'].mean()),
            'r_a_var':float(a['ra'].var()),'r_a_ab_var':float(ab['ra'].var())}
