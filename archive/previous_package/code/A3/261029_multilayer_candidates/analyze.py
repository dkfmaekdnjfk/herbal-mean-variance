"""Full hypothetical parameter tables, transparent representative cut, utility envelope."""
from pathlib import Path
from dataclasses import asdict, replace
import csv, json
import numpy as np
from scipy.stats import qmc
from model import Config, evaluate

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'results/final/261029_multilayer_candidates'
BASE=Config(d=0,q=.05,s=.20,rho=1,K=3,target2_weight=.55,
            target_noise=.12,function_noise=.12,interaction=.5)
Q=np.linspace(0,.28,57); S=np.linspace(0,.28,29)
SEED=261029; POWER=15
TOL=1e-7


def sobol(power=POWER,seed=SEED,dimensions=8):
    return (2*qmc.Sobol(dimensions,scramble=True,seed=seed).random_base2(power).T-1)*np.sqrt(3)


def write(name,rows):
    with (OUT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def moments(z,weights=None):
    m=np.mean(z) if weights is None else weights@z
    v=np.mean((z-m)**2) if weights is None else weights@((z-m)**2)
    return float(m),float(v)


def statistics(result,baseline):
    rows=[]
    for response,k in [('input',None),('K3',3.),('K05',.5)]:
        a=baseline['signal'];b=result['signal']
        if k is not None: a=a/(k+a); b=b/(k+b)
        ma,va=moments(a); mb,vb=moments(b);delta=b-a
        cov=float(np.mean((a-ma)*(delta-delta.mean())))
        rows.append({'response':response,'mean_a':ma,'mean':mb,'var_a':va,'var':vb,
                     'delta_mean':mb-ma,'delta_var':vb-va,'ratio':vb/va,
                     'mean_maintained':int(mb-ma>=-TOL),'mean_within_1pct':int(mb>=.99*ma-TOL),
                     'variance_reduced':int(vb<va-TOL),'var_delta':float(delta.var()),
                     'cov_a_delta':cov,'identity_error':float((vb-va)-(delta.var()+2*cov))})
    return rows


def utility_intervals(stats):
    """Upper envelope over all lambda>=0, including baseline; no forced switch."""
    names=list(stats); cuts=[0.]
    for i,a in enumerate(names):
        for b in names[i+1:]:
            ma,va=stats[a];mb,vb=stats[b];dv=va-vb
            if abs(dv)>1e-14:
                cut=(ma-mb)/dv
                if cut>0:cuts.append(float(cut))
    cuts=sorted(set(cuts)); out=[]
    for i,lo in enumerate(cuts):
        hi=cuts[i+1] if i+1<len(cuts) else np.inf
        probe=(lo+hi)/2 if np.isfinite(hi) else max(1.,2*lo+1)
        winner=max(names,key=lambda n:stats[n][0]-probe*stats[n][1])
        if out and out[-1]['winner']==winner:out[-1]['lambda_hi']=hi
        else:out.append({'lambda_lo':lo,'lambda_hi':hi,'winner':winner})
    return out


def summaries(rows,curves):
    """Complete direction counts, all-seed q boundaries and utility intervals."""
    counts=[];roots=[];choices=[]
    for candidate in ['effect','regulator']:
        for response in ['input','K3','K05']:
            a=[r for r in rows if r['candidate']==candidate and r['response']==response]
            counts.append({'candidate':candidate,'response':response,'total':len(a),
                'joint_success':sum(r['mean_maintained'] and r['variance_reduced'] for r in a),
                'variance_increase':sum(r['delta_var']>TOL for r in a),
                'mean_loss':sum(not r['mean_maintained'] for r in a),
                'border':sum(abs(r['delta_var'])<=TOL for r in a)})
    for seed in [261029,261030,261031]:
        rr=[r for r in curves if r['seed']==seed and r['candidate']=='regulator' and r['response']=='K3']
        q=np.array([r['q'] for r in rr]);v=np.array([r['delta_var'] for r in rr])
        for i in np.flatnonzero(np.sign(v[:-1])!=np.sign(v[1:])):
            roots.append({'seed':seed,'q_lo':q[i],'q_hi':q[i+1],
                'interpolated_q':float(q[i]-v[i]*(q[i+1]-q[i])/(v[i+1]-v[i]))})
        for q0 in [.05,.28]:
            a=[r for r in curves if r['seed']==seed and abs(r['q']-q0)<1e-9 and r['response']=='K3']
            for interval in utility_intervals({r['candidate']:(r['mean'],r['var']) for r in a}):
                choices.append({'seed':seed,'q':q0,**interval})
    write('grid_outcomes.csv',counts);write('q_boundary.csv',roots);write('choice_seed_check.csv',choices)


def run():
    OUT.mkdir(parents=True,exist_ok=True);x=sobol()
    # Every grid condition is retained; input is evaluated once for both output K values.
    rows=[]
    for s in S:
        cfg=replace(BASE,s=float(s));a=evaluate(x,cfg,'A')
        for q in Q:
            for candidate in ['effect','regulator']:
                c=replace(cfg,q=float(q));z=evaluate(x,c,candidate)
                rows.extend({'candidate':candidate,'q':float(q),'s':float(s),**r}
                            for r in statistics(z,a))
    write('q_s_grid.csv',rows)
    # A fully declared parameter grid selects a readable success/failure slice afterward.
    def get(q,s,candidate='regulator'):
        return next(r for r in rows if r['candidate']==candidate and r['response']=='K3'
                    and abs(r['q']-q)<1e-10 and abs(r['s']-s)<1e-10)
    # After exploration, require a 1% ratio margin for the illustrative cut, so a
    # near-zero numerical difference is not promoted as the main failure example.
    possible=[float(s) for s in S if get(.05,s)['ratio']<.99
              and get(.28,s)['ratio']>1.01 and get(.05,s)['mean_maintained']
              and get(.28,s)['mean_maintained']]
    selected=min(possible,key=lambda s:abs(s-BASE.s)) if possible else BASE.s
    write('selection_audit.csv',[{'s':float(s),'ratio_q005':get(.05,s)['ratio'],
        'ratio_q028':get(.28,s)['ratio'],'selected':int(abs(s-selected)<1e-10),
        'one_percent_margin':int(float(s) in possible)} for s in S])
    # Refine all q in the displayed slice and independently repeat numerical integration.
    curves=[]; stages=[]
    layerkeys=['ca','ea','t1','t2','signal','f']
    for seed in [261029,261030,261031]:
        xx=sobol(17,seed);cfg=replace(BASE,s=selected);a=evaluate(xx,cfg,'A')
        for q in Q:
            for candidate in ['A','effect','regulator']:
                z=a if candidate=='A' else evaluate(xx,replace(cfg,q=float(q)),candidate)
                curves.extend({'seed':seed,'candidate':candidate,'q':float(q),'s':selected,**r}
                              for r in statistics(z,a))
                if seed==261029 and any(abs(q-v)<1e-9 for v in [.05,.28]):
                    for key in layerkeys:
                        m,v=moments(z[key]);ma,va=moments(a[key])
                        stages.append({'candidate':candidate,'q':float(q),'stage':key,
                                       'mean':m,'var':v,'mean_a':ma,'var_a':va,'ratio':v/va})
    write('q_curves.csv',curves);write('layer_moments.csv',stages)
    controls=[]
    for rho in [0.,.7,1.]:
        for alpha in [0.,.25,.5,.75]:
            cfg=replace(BASE,s=selected,rho=rho,uptake_max=alpha);a=evaluate(x,cfg,'A')
            for q in Q:
                for candidate in ['effect','regulator']:
                    z=evaluate(x,replace(cfg,q=float(q)),candidate)
                    controls.extend({'candidate':candidate,'q':float(q),'s':selected,
                                     'rho':rho,'uptake_max':alpha,**r} for r in statistics(z,a))
    write('controls.csv',controls)
    choices=[]
    for q in Q:
        rr=[r for r in curves if r['seed']==261029 and r['response']=='K3'
            and abs(r['q']-q)<1e-9]
        stats={r['candidate']:(r['mean'],r['var']) for r in rr}
        for interval in utility_intervals(stats):choices.append({'q':float(q),**interval})
    write('utility_intervals.csv',choices)
    summaries(rows,curves)
    # Original legacy A+B remains a documented control, not a fourth choice candidate.
    legacycfg=replace(BASE,s=.28,d=.15,q=.05,beta=.2)
    legacy=statistics(evaluate(x,legacycfg,'legacy'),evaluate(x,legacycfg,'A'))
    write('legacy_control.csv',legacy)
    settings={'base':asdict(BASE),'q':Q.tolist(),'s':S.tolist(),'grid_qmc_power':POWER,
              'grid_seed':SEED,'curve_power':17,'curve_seeds':[261029,261030,261031],
              'selected_s':selected,'possible_cuts':possible,
              'selection_rule':'Post hoc after full grid: closest s to 0.20 where regulator q=.05 ratio<.99 and q=.28 ratio>1.01, both means maintained. The 1% margin improves readability, not biological significance.',
              'selection_is_posthoc':True,'representative_q':[.05,.28],
              'strict_mean_tolerance':TOL,'grid_rows':len(rows),'curve_rows':len(curves),
              'control_rows':len(controls),'response_scale':'dimensionless; higher F is beneficial',
              'new_relation':'uptake_max>0 adds candidate exposure dependent availability increase; alpha=0 is sensitivity-only control',
              'pilot':'40,000 iid uniform seed 261029, followed by 80,000 at s=.19; exploratory checks before full grid. No empirical fitting.'}
    (OUT/'settings.json').write_text(json.dumps(settings,ensure_ascii=False,indent=2))
    print('Grid',len(rows),'curve',len(curves),'controls',len(controls),'posthoc s',selected,flush=True)
    for q in [.05,.28]:
        rr=[r for r in curves if r['seed']==261029 and r['response']=='K3' and abs(r['q']-q)<1e-9]
        for r in rr:print(q,r['candidate'],r['mean'],r['var'],r['ratio'],flush=True)


if __name__=='__main__':run()
