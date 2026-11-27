"""Exposure-space covariance, conditional-mean sensitivity, exact total-variance law."""
from dataclasses import replace
import json
import numpy as np
from numpy.polynomial.legendre import leggauss
from model import evaluate, downstream
from analyze import OUT, BASE, sobol, write, moments


def inner_rule(order):
    z,w=leggauss(order);z*=np.sqrt(3);w/=2
    a=np.meshgrid(z,z,z,indexing='ij');b=np.meshgrid(w,w,w,indexing='ij')
    return np.array([v.ravel() for v in a]),np.prod(b,axis=0).ravel()


def conditional(ea,added,candidate,cfg,order=5):
    """Integrate independent downstream W1,W2,WF at fixed actual exposures."""
    ww,weights=inner_rule(order)
    eb=added if candidate=='effect' else np.zeros_like(added)
    mean=np.zeros_like(np.asarray(ea,dtype=float));second=np.zeros_like(mean)
    for (w1,w2,wf),weight in zip(ww.T,weights):
        f=downstream(ea,eb,w1,w2,wf,cfg)['f']
        mean+=weight*f;second+=weight*f*f
    return mean,second


def gradient(center,candidate,cfg):
    g=[]
    for axis in range(2):
        if axis==1 and candidate!='effect':g.append(0.);continue
        h=1e-5;lo=np.array(center);hi=np.array(center)
        lo[axis]-=h;hi[axis]+=h
        g.append(float((conditional(hi[0],hi[1],candidate,cfg)[0]
                        -conditional(lo[0],lo[1],candidate,cfg)[0])/(2*h)))
    return np.array(g)


def diagnose(x,cfg,candidate,q,order=5):
    z=evaluate(x,cfg,candidate);ee=np.array([z['ea'],z['eadded']])
    center=ee.mean(axis=1);cov=np.cov(ee,ddof=0);g=gradient(center,candidate,cfg)
    m,m2=conditional(ee[0],ee[1],candidate,cfg,order)
    mu,v_between=moments(m);v_within=float(np.mean(m2-m*m))
    local=float(g@cov@g);vals,vecs=np.linalg.eigh(cov)
    dominant=vecs[:,-1];angle=np.degrees(np.arccos(np.clip(abs(g@dominant)/np.linalg.norm(g),0,1)))
    row={'candidate':candidate,'q':q,'order':order,'mean':mu,'var_between':v_between,
         'var_within':v_within,'var_total':v_between+v_within,'local_projection':local,
         'local_error_vs_between':local-v_between,'ea_mean':center[0],'added_mean':center[1],
         'cov_xx':cov[0,0],'cov_xy':cov[0,1],'cov_yy':cov[1,1],
         'grad_x':g[0],'grad_y':g[1],'gradient_norm':float(np.linalg.norm(g)),
         'term_x':g[0]**2*cov[0,0],'term_y':g[1]**2*cov[1,1],
         'term_covariance':2*g[0]*g[1]*cov[0,1],
         'dominant_eigenvalue':vals[-1],'dominant_x':dominant[0],'dominant_y':dominant[1],
         'acute_angle_degrees':float(angle)}
    return row,ee


def run():
    settings=json.loads((OUT/'settings.json').read_text());s=settings['selected_s']
    # Only 5 upstream variables vary here; the downstream distribution is integrated exactly
    # up to Gauss-Legendre numerical accuracy, rather than being mistaken for an error bar.
    x=np.zeros((8,2**15));x[:5]=sobol(15,261032,5)
    rows=[];checks=[];saved={}
    for q in settings['representative_q']:
        cfg=replace(BASE,q=q,s=s)
        for candidate in ['A','effect','regulator']:
            row,ee=diagnose(x,cfg,candidate,q,5);ref,_=diagnose(x,cfg,candidate,q,7)
            checks.append({'candidate':candidate,'q':q,
                           'mean_difference':abs(row['mean']-ref['mean']),
                           'variance_difference':abs(row['var_total']-ref['var_total'])})
            rows.append(row);saved[f'{candidate}_{q:g}']=ee
    write('geometry_moments.csv',rows)
    np.savez_compressed(OUT/'geometry_exposures.npz',**saved)
    (OUT/'geometry_verification.json').write_text(json.dumps({
        'upstream_draws':2**15,'seed':261032,'inner_orders':[5,7],
        'checks':checks,'coordinates':'post-regulation A exposure and actual added-candidate exposure',
        'ellipse':'covariance 1 SD contour, not a coverage probability or confidence interval',
        'variance_law':'Var(F)=Var(E[F|exposures])+E[Var(F|exposures)]'},indent=2))
    for r in rows:print(r['q'],r['candidate'],'total',r['var_total'],'between',r['var_between'],
                        'local',r['local_projection'],'angle',r['acute_angle_degrees'])


if __name__=='__main__':run()
