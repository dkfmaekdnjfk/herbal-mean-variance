"""Map assumed compensation vs independent added input noise at fixed H, B=1."""
from pathlib import Path
import csv, json
import numpy as np
from model import CASES, quadrature, response, evaluate, competitor
from boundary_plots import plot_boundaries

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'results/final/261028_three_herbal_models'
STRENGTH=np.linspace(0,2,101)
NOISE=np.linspace(0,.6,121)
LAMBDA=100.

def model_grid(case,n=48):
    x,e,w=quadrature(n); x=x[:,:,None]; e=e[:,:,None]; w=w[:,:,None]
    q=NOISE[None,None,:]; base=evaluate(case,0,n=n); cm,cv=competitor(case,n=n)
    rows=[]; arrays=[]
    for g in STRENGTH:
        if case.key=='extraction': a=1+.45*x; added=.60-.30*g*x+q*e
        elif case.key=='ph':
            a=1+.50*np.tanh(1.2*x)/np.tanh(1.2)
            added=.60-.40*g*np.tanh(.8*x)/np.tanh(.8)+q*e
        else: a=1+.50*x/(1+1.40*g); added=.12+q*e
        z=a+added
        if z.min()<=0: raise ValueError('Nonpositive input in grid')
        f=response(z); mu=np.sum(w*f,axis=(0,1));var=np.sum(w*(f-mu)**2,axis=(0,1))
        lin=response(z,linear=True);lv=np.sum(w*(lin-np.sum(w*lin,axis=(0,1)))**2,axis=(0,1))
        linear_base=evaluate(case,0,linear=True,n=n)['variance']
        u0=base['mean']-LAMBDA*base['variance']; uc=cm-LAMBDA*cv
        ub=mu-LAMBDA*var
        winners=np.argmax(np.stack([np.full(len(q.ravel()),u0),ub,np.full(len(q.ravel()),uc)]),axis=0)
        for i,qv in enumerate(NOISE):
            m=float(mu[i]);v=float(var[i]);vlin=float(lv[i]); min_added=float(np.min(added[:,:,i]))
            rows.append(dict(case=case.key,strength=float(g),q=float(qv),added_input_sd=float(qv/np.sqrt(3)),mean=m,variance=v,baseline_mean=base['mean'],baseline_variance=base['variance'],variance_ratio=v/base['variance'],linear_variance_ratio=vlin/linear_base,mean_ok=m>=base['mean'],variance_ok=v<base['variance'],winner=('H','H+B','H+C')[int(winners[i])],B_increment_min=min_added))
        arrays.append(np.array([mu,var,lv,winners]).T)
    return rows,np.stack(arrays)

def continuous_boundary(case,g):
    base=evaluate(case,0)
    def diff(q): return evaluate(case,1,strength=g,noise_mult=q/case.noise)['variance']-base['variance']
    vals=[diff(float(q)) for q in NOISE]
    if all(v<0 for v in vals): return {'status':'beyond-grid','q':None}
    if vals[0]>=0: return {'status':'none-at-zero','q':None}
    hits=[i for i in range(1,len(vals)) if vals[i]>=0 and vals[i-1]<0]
    if len(hits)!=1 or any(vals[i]<0 for i in range(hits[0],len(vals))): return {'status':'multiple','q':None}
    left=float(NOISE[hits[0]-1]);right=float(NOISE[hits[0]])
    for _ in range(36):
        mid=(left+right)/2
        if diff(mid)<0:left=mid
        else:right=mid
    return {'status':'crossing','q':(left+right)/2}

def main():
    allrows=[];maps={}; info={}
    for case in CASES:
        rows,arr=model_grid(case);allrows.extend(rows);maps[case.key]=arr
        info[case.key]={str(g):continuous_boundary(case,g) for g in [0.,.5,1.,1.5,2.]}
    with (OUT/'compensation_noise_grid.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=allrows[0].keys());writer.writeheader();writer.writerows(allrows)
    (OUT/'compensation_noise_boundaries.json').write_text(json.dumps(info,indent=2))
    checks=[]
    for case,g,q in [(CASES[0],.2,.4),(CASES[1],.2,.48),(CASES[2],0.,.12)]:
        base=evaluate(case,0,K=10); val=evaluate(case,1,strength=g,noise_mult=q/case.noise,K=10)
        checks.append(dict(case=case.key,K=10,strength=g,q=q,mean_before=base['mean'],mean_after=val['mean'],variance_before=base['variance'],variance_after=val['variance'],variance_ratio=val['variance']/base['variance']))
    with (OUT/'weak_saturation_checks.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=checks[0]);writer.writeheader();writer.writerows(checks)
    plot_boundaries(STRENGTH,NOISE,allrows,OUT)
    print(json.dumps(info,indent=2))
    for case in CASES:
        rows=[r for r in allrows if r['case']==case.key and r['strength']==1.]
        for q in [0.,.12,.3,.6]:
            r=min(rows,key=lambda r:abs(r['q']-q))
            print(case.key,'g=1 q',r['q'],'mean',round(r['mean'],5),'ratio',round(r['variance_ratio'],5),'linear',round(r['linear_variance_ratio'],5),'winner',r['winner'])
if __name__=='__main__':main()
