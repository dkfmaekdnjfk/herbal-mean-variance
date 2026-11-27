"""New fixed-assumption comparisons; reuse old baseline tables and model helpers."""
from dataclasses import asdict, replace
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
import hashlib
import importlib.util
import json
import sys

import numpy as np
import pandas as pd
from scipy.stats import qmc

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
OUT = ROOT / 'results/final/261112_model_assumptions'
OLD = ROOT / 'code/scripts/261029_multilayer_candidates'
sys.path.insert(0, str(OLD))
import analyze as original
import model as old_model

spec = importlib.util.spec_from_file_location('assumption_model', HERE / 'model.py')
model = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = model
spec.loader.exec_module(model)
BASE = model.Config(**asdict(replace(original.BASE, s=.19, rho=1)))
Q = original.Q
ALPHAS = (.25, .5)
BETAS = (0., .8)
VARIANTS = {
    'half_constant_0125': {'reg_half': .125},
    'half_constant_05': {'reg_half': .5},
    'hill_exponent_2': {'reg_exponent': 2.},
    'parallel_weight_0': {'target2_weight': 0.},
    'parallel_weight_1': {'target2_weight': 1.},
    'interaction_0': {'interaction': 0.},
    'interaction_1': {'interaction': 1.},
    'target_noise_0': {'target_noise': 0.},
    'target_noise_024': {'target_noise': .24},
    'function_noise_0': {'function_noise': 0.},
    'function_noise_024': {'function_noise': .24},
    'two_point': {}, 'three_point': {},
    'manufacture_absorption_positive': {},
    'manufacture_absorption_negative': {},
    'beta_02': {'beta_max': .2},
    'beta_04': {'beta_max': .4},
    'beta_06': {'beta_max': .6},
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def points(variant, power=15, seed=261029):
    dependent = variant.startswith('manufacture_absorption')
    u = qmc.Sobol(9 if dependent else 8, scramble=True, seed=seed).random_base2(power).T
    x = (2*u[:8]-1)*np.sqrt(3)
    if variant == 'two_point':
        x = np.where(u[:8] < .5, -1., 1.)
    elif variant == 'three_point':
        x = np.where(u[:8] < 1/6, -np.sqrt(3),
                     np.where(u[:8] > 5/6, np.sqrt(3), 0.))
    elif dependent:
        sign = 1 if variant.endswith('positive') else -1
        x[2] = np.where(u[8] < .5, sign*x[0], x[2])
    return x


def settings(variant, alpha, q, beta):
    cfg = replace(BASE, uptake_max=alpha, q=q, beta_max=beta)
    return replace(cfg, **VARIANTS[variant])


def calculate(x, cfg, baseline):
    ab = model.evaluate(x, cfg, 'regulator')
    result = original.statistics(ab, baseline)
    for r in result:
        assert abs(r['identity_error']) < 1e-10
        assert np.isfinite(list(r.values())[1:]).all()
    return result


def main():
    if OUT.exists():
        raise FileExistsError(f'Preserve existing result: {OUT}')
    saved_path = ROOT / 'results/final/261031_beta_ablation/moments.csv'
    sources = [saved_path, OLD/'model.py', OLD/'analyze.py', HERE/'model.py',
               HERE/'DESIGN.md', HERE/'run_analysis.py',
               ROOT/'code/scripts/261029_multilayer_minimal/model.py']
    hashes = {str(p.relative_to(ROOT)): sha(p) for p in sources}
    saved = pd.read_csv(saved_path)
    baseline_rows = saved[(saved.rho == 1) & saved.alpha.isin(ALPHAS) &
                          (saved.candidate == 'regulator')].copy()
    assert len(baseline_rows) == 2*2*57*3
    # This is a representative implementation check, not a rerun of the old grid.
    x = original.sobol()
    checks = []
    for a in ALPHAS:
        for q in (.05, .28):
            for b in BETAS:
                cfg = replace(BASE, uptake_max=a, q=q, beta_max=b)
                oldcfg = old_model.Config(**{k:v for k,v in asdict(cfg).items() if k!='reg_exponent'})
                for candidate in ('A', 'effect', 'regulator'):
                    before = old_model.evaluate(x, oldcfg, candidate)
                    after = model.evaluate(x, cfg, candidate)
                    for k in before:
                        np.testing.assert_allclose(after[k], before[k], rtol=1e-13, atol=1e-14)
                stats = calculate(x, cfg, model.evaluate(x, cfg, 'A'))
                for r in stats:
                    old = baseline_rows[(baseline_rows.alpha==a) & (baseline_rows.beta_max==b) &
                                        np.isclose(baseline_rows.q,q) & (baseline_rows.response==r['response'])]
                    assert len(old)==1
                    np.testing.assert_allclose([r['mean'],r['var']], old[['mean','var']].iloc[0],
                                               atol=1e-12, rtol=1e-10)
                checks.append({'alpha':a,'q':q,'beta_max':b,'passed':True})
    OUT.mkdir(parents=True)
    (OUT/'settings.json').write_text(json.dumps({
        'created_at':datetime.now(ZoneInfo('Asia/Seoul')).isoformat(),
        'base':asdict(BASE),'variants':VARIANTS,'alphas':ALPHAS,'betas':BETAS,'q':Q.tolist(),
        'power':15,'seed':261029,'verification_power':17,'verification_seed':261112,
        'source_hashes':hashes},ensure_ascii=False,indent=2))
    rows = []
    for name in VARIANTS:
        x = points(name)
        base = model.evaluate(x, settings(name,.25,.05,0), 'A')
        betas = (VARIANTS[name]['beta_max'],) if name.startswith('beta_') else BETAS
        for alpha in ALPHAS:
            for beta in betas:
                for q in Q:
                    cfg = settings(name,alpha,float(q),beta)
                    for r in calculate(x,cfg,base):
                        rows.append({'variant':name,'alpha':alpha,'q':q,'beta_max':cfg.beta_max,**r})
        print(f'{name}: saved {len(rows)} moments',flush=True)
    frame = pd.DataFrame(rows)
    frame.to_csv(OUT/'moments.csv',index=False)
    baseline_rows['variant']='existing_baseline'
    baseline_rows.to_csv(OUT/'existing_baseline.csv',index=False)
    # Check all endpoint and nearest-boundary conditions with more points and a new scramble.
    verification=[]
    for name, group in frame.groupby('variant',sort=False):
        x = points(name,17,261112)
        base = model.evaluate(x,settings(name,.25,.05,0),'A')
        for (alpha,beta), g in group.groupby(['alpha','beta_max']):
            selected={0.,.28}
            for response,z in g.groupby('response'):
                selected.add(float(z.loc[z.delta_var.abs().idxmin(),'q']))
            for q in sorted(selected):
                cfg=settings(name,alpha,q,beta)
                for r in calculate(x,cfg,base):
                    previous=g[np.isclose(g.q,q)&(g.response==r['response'])].iloc[0]
                    verification.append({'variant':name,'alpha':alpha,'q':q,'beta_max':beta,
                        'response':r['response'],'ratio_primary':previous.ratio,'ratio_check':r['ratio'],
                        'delta_var_primary':previous.delta_var,'delta_var_check':r['delta_var'],
                        'delta_mean_primary':previous.delta_mean,'delta_mean_check':r['delta_mean'],
                        'mean_flag_changed':int(previous.mean_maintained!=r['mean_maintained']),
                        'variance_flag_changed':int(previous.variance_reduced!=r['variance_reduced'])})
    vf=pd.DataFrame(verification)
    vf.to_csv(OUT/'quadrature_checks.csv',index=False)
    assert hashes=={str(p.relative_to(ROOT)):sha(p) for p in sources}
    (OUT/'verification.json').write_text(json.dumps({
        'implementation_checks':checks,'moment_rows':len(frame),'identity_max_error':float(frame.identity_error.abs().max()),
        'quadrature_check_rows':len(vf),'variance_flag_changes':int(vf.variance_flag_changed.sum()),
        'mean_flag_changes':int(vf.mean_flag_changed.sum()),
        'max_ratio_difference':float((vf.ratio_primary-vf.ratio_check).abs().max()),
        'source_files_unchanged':True,'old_grid_rerun':False,
        'completed_at':datetime.now(ZoneInfo('Asia/Seoul')).isoformat()},indent=2))
    print((OUT/'verification.json').read_text(),flush=True)


if __name__=='__main__':
    main()
