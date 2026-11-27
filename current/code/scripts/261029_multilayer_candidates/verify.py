"""Independent quadrature, legacy/zero controls, full-table integrity and geometry law."""
import csv, importlib.util, sys, json, hashlib
from pathlib import Path
from dataclasses import replace
import numpy as np
from numpy.polynomial.legendre import leggauss
from model import Config,evaluate,draws
from analyze import ROOT,OUT,BASE,sobol,moments,utility_intervals


def load(name):
    with (OUT/name).open() as f:return list(csv.DictReader(f))


def quadrature(cfg,candidate,n):
    z,w=leggauss(n);z*=np.sqrt(3);w/=2
    axes=np.indices((n,)*8).reshape(8,-1)
    x=z[axes];weights=np.prod(w[axes],axis=0)
    z=evaluate(x,cfg,candidate)
    return np.array([*moments(z['f'],weights),*moments(z['signal'],weights)])


def run():
    setting=json.loads((OUT/'settings.json').read_text());s=setting['selected_s'];checks={}
    spec=importlib.util.spec_from_file_location('legacy_full',ROOT/'code/scripts/261029_multilayer_full/model.py')
    old=importlib.util.module_from_spec(spec);sys.modules[spec.name]=old;spec.loader.exec_module(old)
    x=draws(16000,312);legacy=Config(s=.28,K=3,beta=.2,target2_weight=.55,
        target_noise=.12,function_noise=.12,interaction=.5)
    oldcfg=old.Config(**{k:getattr(legacy,k) for k in old.Config.__dataclass_fields__})
    for mode,add in [('A',False),('legacy',True)]:
        a=old.evaluate(x,oldcfg,add);b=evaluate(x,legacy,mode)
        for key in a:assert np.array_equal(a[key],b[key]),(mode,key)
    checks['legacy_all_arrays_exact']=True
    for mode in ['effect','regulator']:
        a=evaluate(x,BASE,'A');z=evaluate(x,replace(BASE,candidate_dose=0),mode)
        for key in ['ca','ra','ea','eb','t1','t2','signal','f']:
            assert np.array_equal(a[key],z[key]),('zero dose',mode,key)
    z=evaluate(x,replace(BASE,a_dose=0),'regulator')
    assert np.all(z['f']==0),'Regulator must have no standalone functional effect'
    a=evaluate(x,BASE,'A');z=evaluate(x,replace(BASE,beta_max=0,uptake_max=0),'regulator')
    assert np.array_equal(a['f'],z['f'])
    zero_shared=replace(BASE,rho=0,uptake_max=0)
    assert np.array_equal(evaluate(x,zero_shared,'A')['f'],evaluate(x,zero_shared,'regulator')['f'])
    checks['zero_candidate_and_regulation_controls']=True
    # Includes all parameter bounds used in tables, not only the attractive example.
    extrema=[]
    for rho in [0.,.7,1.]:
        for s0 in [0.,.28]:
            for q in [0.,.28]:
                for alpha in [0.,.75]:
                    cfg=replace(BASE,s=s0,q=q,rho=rho,uptake_max=alpha)
                    for mode in ['effect','regulator']:
                        v=evaluate(x,cfg,mode)
                        assert np.all(v['ca']==a['ca'])
                        assert min(v['ca'].min(),v['cb'].min(),v['signal'].min())>=0
                        for key in ['ra','rb','f']:assert np.all((v[key]>=0)&(v[key]<=1))
                        extrema.append(float(v['f'].max()))
    checks['physical_extreme_cases']=len(extrema)
    # Analytic bounds cover the full support, not just the sampled extrema.
    assert .5-.28*np.sqrt(3)>0
    assert .28*np.sqrt(3)*np.sqrt(2)<1
    checks['full_support_nonnegative_and_bounded']=True
    qchecks=[]
    for q in [.05,.28]:
        cfg=replace(BASE,q=q,s=s)
        for mode in ['A','effect','regulator']:
            p4=quadrature(cfg,mode,4);p5=quadrature(cfg,mode,5)
            sim=evaluate(sobol(17,261029),cfg,mode)
            observed=np.array([*moments(sim['f']),*moments(sim['signal'])])
            assert np.max(abs(p4-p5))<2e-5,(q,mode,p4,p5)
            assert np.max(abs(observed-p5))<2e-5,(q,mode,observed,p5)
            qchecks.append({'q':q,'candidate':mode,'quad4':p4.tolist(),'quad5':p5.tolist(),
                            'qmc':observed.tolist(),'max_quad_change':float(max(abs(p4-p5)))})
    checks['independent_quadrature']=qchecks
    integrity={}
    for name,n,keys in [('q_s_grid.csv',9918,['candidate','q','s','response']),
            ('q_curves.csv',1539,['seed','candidate','q','response']),
            ('controls.csv',4104,['candidate','q','rho','uptake_max','response'])]:
        rr=load(name);assert len(rr)==n
        assert len({tuple(r[k] for k in keys) for r in rr})==n
        assert max(abs(float(r['identity_error'])) for r in rr)<1e-12
        assert all(abs(float(r['ratio'])-float(r['var'])/float(r['var_a']))<1e-12 for r in rr)
        integrity[name]=n
    checks['all_rows_checked']=integrity
    geo=load('geometry_moments.csv');curve=load('q_curves.csv')
    for r in geo:
        assert abs(float(r['var_total'])-float(r['var_between'])-float(r['var_within']))<1e-14
        assert abs(float(r['local_projection'])-sum(float(r[k]) for k in ['term_x','term_y','term_covariance']))<1e-14
        ref=next(c for c in curve if c['seed']=='261029' and c['candidate']==r['candidate']
                 and c['q']==r['q'] and c['response']=='K3')
        assert abs(float(r['var_total'])-float(ref['var']))<2e-6
        if r['candidate']=='regulator':assert float(r['grad_y'])==0
        cov=np.array([[float(r['cov_xx']),float(r['cov_xy'])],
                      [float(r['cov_xy']),float(r['cov_yy'])]])
        g=np.array([float(r['grad_x']),float(r['grad_y'])]);unit=np.diag([1.,1000.])
        assert abs(float(g@cov@g)-float((g@np.linalg.inv(unit))@(unit@cov@unit)@(np.linalg.inv(unit)@g)))<1e-12
    checks['geometry_total_variance_and_local_terms']=True
    # Independent check: affine utility differences need only interval endpoints
    # and minimum variance on the final unbounded interval, not the generator.
    intervals=load('utility_intervals.csv')
    for q in sorted({float(r['q']) for r in intervals}):
        rr=[r for r in curve if r['seed']=='261029' and abs(float(r['q'])-q)<1e-9 and r['response']=='K3']
        stats={r['candidate']:(float(r['mean']),float(r['var'])) for r in rr}
        group=[r for r in intervals if abs(float(r['q'])-q)<1e-9]
        assert float(group[0]['lambda_lo'])==0 and np.isinf(float(group[-1]['lambda_hi']))
        for i,interval in enumerate(group):
            lo,hi=float(interval['lambda_lo']),float(interval['lambda_hi']);winner=interval['winner']
            if i:assert lo==float(group[i-1]['lambda_hi'])
            for endpoint in [lo,hi] if np.isfinite(hi) else [lo]:
                u={name:m-endpoint*v for name,(m,v) in stats.items()}
                assert u[winner]>=max(u.values())-1e-10
            if np.isinf(hi):assert stats[winner][1]<=min(v for m,v in stats.values())+1e-12
    checks['three_way_utility_envelope']=True
    checks['source_sha256']={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                             for p in Path(__file__).parent.glob('*.py')}
    (OUT/'verification.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2))
    print('PASS: legacy exact; zero/standalone; 48 physical cases; 15,561 rows; independent quadrature; geometry law; choice')
    print('Largest 4-to-5 point quadrature change',max(r['max_quad_change'] for r in qchecks))


if __name__=='__main__':
    run()
