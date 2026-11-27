"""Evaluate the unchanged forward model along continuous-alpha moment trajectories."""
import csv
import importlib.util
import numpy as np
from data import ROOT, OUT, ALPHAS, MARKERS, curve, numeric
from _figstyle import C_BLUE, C_GREY


def prepare(data):
    spec=importlib.util.spec_from_file_location('alpha_forward',ROOT/'code/scripts/261031_beta_ablation/shared.py')
    shared=importlib.util.module_from_spec(spec);spec.loader.exec_module(shared)
    points=shared.original.sobol(shared.POWER,shared.SEED)
    baseline=shared.model.evaluate(points,shared.config(.25,1.,.05,.8),'A')['f']
    ma,va=float(baseline.mean()),float(baseline.var())
    rows=[]
    for q in (.05,.28):
        for beta in (0.,.8):
            for alpha in np.unique(np.r_[np.linspace(0,.75,151),ALPHAS]):
                f=shared.model.evaluate(points,shared.config(float(alpha),1.,q,beta),'regulator')['f']
                m,v=float(f.mean()),float(f.var())
                r=dict(alpha=float(alpha),q=q,beta_max=beta,mean=m,var=v,mean_a=ma,var_a=va,ratio=v/va,
                       points=len(f),seed=shared.SEED)
                if alpha in ALPHAS:
                    old=next(x for x in curve(data,float(alpha),beta) if numeric(x,'q')==q)
                    for key in ('mean','var','ratio'):assert abs(r[key]-numeric(old,key))<1e-13
                    r['original_source_row']=old['source_row']
                else:r['original_source_row']=''
                rows.append(r)
    with (OUT/'alpha_continuum.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    return rows


def plot(ax,data,rows=None):
    rows=prepare(data) if rows is None else rows
    ma=rows[0]['mean_a']
    xmin,xmax=.199,.271;ymax=max(r['ratio'] for r in rows)+.025
    ax.axhspan(.72,1,xmin=(ma-xmin)/(xmax-xmin),xmax=1,color='.94',zorder=0)
    ax.axvline(ma,color='.45',ls=':',lw=1.1)
    ax.axhline(1,color='.35',ls=':',lw=1.1)
    labels={0:(.207,.74),.25:(.223,.79),.5:(.247,.92),.75:(.238,1.24)}
    for q in (.05,.28):
        for beta,color in [(0.,C_GREY),(.8,C_BLUE)]:
            rr=[r for r in rows if r['q']==q and r['beta_max']==beta]
            ax.plot([r['mean'] for r in rr],[r['ratio'] for r in rr],
                    color=color,lw=2.4,ls='--' if q==.05 else '-',
                    gid=f'alpha-path-{q}-{beta}')
            for alpha in ALPHAS:
                r=next(r for r in rr if r['alpha']==alpha)
                ax.plot(r['mean'],r['ratio'],marker=MARKERS[alpha],ms=5.3,
                        mec=color,mfc='white' if q==.05 else color,ls='',zorder=5,
                        gid=f'alpha-mark-{q}-{beta}-{alpha}')
                if beta==.8 and alpha in (.25,.5):
                    off=next(z for z in rows if z['q']==q and z['beta_max']==0 and z['alpha']==alpha)
                    ax.annotate('',(r['mean'],r['ratio']),(off['mean'],off['ratio']),
                                arrowprops=dict(arrowstyle='->',color='.4',lw=1.1),zorder=4)
    for alpha,pos in labels.items():ax.text(*pos,f'α = {alpha:g}',fontsize=9)
    ax.plot(ma,1,'o',ms=5.3,color='black',zorder=7,gid='alpha-A')
    ax.text(ma+.002,.975,'A',fontsize=9,va='top')
    ax.text(.258,.74,'Mean ≥ A\nVariance < A',ha='center',fontsize=8,color='.3')
    ax.set(xlim=(xmin,xmax),ylim=(.72,ymax),xticks=[.20,.22,.24,.26],
           yticks=[.8,1,1.2],xlabel='Mean model output',
           ylabel=r'$\mathrm{Var}(F_{A+B})/\mathrm{Var}(F_A)$')
    ax.text(.5,1.04,'α: 0 → 0.75; grey → blue: '+r'$\beta_{max}=0\ \to\ 0.8$',
            transform=ax.transAxes,ha='center',fontsize=8)
    return rows
