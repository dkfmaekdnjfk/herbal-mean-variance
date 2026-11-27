"""Draft manuscript Figures 6 and 7 from the existing hypothetical models."""
from pathlib import Path
import csv, sys
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT/'code/scripts'), str(ROOT/'code/scripts/261028_three_herbal_models')]
import _figstyle as style
from model import CASES, components, response, evaluate, competitor
OUT = ROOT/'results/final/261029_case_figures'
GRID = ROOT/'results/final/261028_three_herbal_models/compensation_noise_grid.csv'
WEAK = ROOT/'results/final/261029_extraction_case/weak_saturation_curve.csv'


def setup():
    style.apply_style()
    plt.rcParams.update({'savefig.bbox':None, 'font.size':10, 'axes.labelsize':10,
        'xtick.labelsize':9, 'ytick.labelsize':9, 'legend.fontsize':9,
        'axes.linewidth':1.2, 'xtick.major.width':1.2, 'ytick.major.width':1.2})


def finish(fig, axs, caption):
    for i, ax in enumerate(axs.flat):
        style.panel_label(ax, chr(ord('a')+i), dx=-.14,dy=1.02)
        ax.texts[-1].set_fontsize(12)
    fig.text(.02,.025,caption,fontsize=8.5,ha='left',va='bottom',color='.32')
    fig.subplots_adjust(left=.13,right=.96,top=.96,bottom=.19,hspace=.53,wspace=.43)


def save(fig, name):
    OUT.mkdir(parents=True,exist_ok=True)
    for ext in ('png','pdf','svg'):
        fig.savefig(OUT/f'{name}.{ext}')
    plt.close(fig)


def figure6():
    x=np.linspace(-1,1,301); e=np.zeros_like(x)
    fig,axs=plt.subplots(2,2,figsize=(165/25.4,165/25.4))
    h,b=components(CASES[0],1,x,e,strength=.8)
    axs[0,0].plot(x,h,color=style.C_BLACK,ls='--',lw=2.4,label='H')
    axs[0,0].plot(x,b,color=style.C_VERM,ls='-.',lw=2.4,label='Added B')
    axs[0,0].plot(x,h+b,color=style.C_BLUE,lw=2.4,label='H + B')
    axs[0,0].set(xlabel='Extraction condition X',ylabel='Input contribution',xlim=(-1,1))
    axs[0,0].set_title('H input unchanged', fontsize=10)
    axs[0,0].legend(loc='center left', bbox_to_anchor=(.01,.55), handlelength=3.5)
    h0,_=components(CASES[2],0,x,e); h1,b1=components(CASES[2],1,x,e)
    axs[0,1].plot(x,h0,color=style.C_BLACK,ls='--',lw=2.4,label='H before')
    axs[0,1].plot(x,h1,color=style.C_GREEN,ls='-.',lw=2.4,label='H after B')
    axs[0,1].set(xlabel='Physiological condition X',ylabel='H contribution',xlim=(-1,1))
    axs[0,1].set_title('H input changes with B', fontsize=10)
    axs[0,1].legend(loc='upper left', handlelength=3.5)
    for ax,case,g,q in [(axs[1,0],CASES[0],.8,.12),(axs[1,1],CASES[2],1.,.08)]:
        base=components(case,0,x,e)[0]; a,b=components(case,1,x,e,strength=g,noise_mult=q/case.noise)
        lo=components(case,1,x,-np.ones_like(x),strength=g,noise_mult=q/case.noise)
        hi=components(case,1,x,np.ones_like(x),strength=g,noise_mult=q/case.noise)
        ax.fill_between(x,response(lo[0]+lo[1]),response(hi[0]+hi[1]),color=style.C_SKY,alpha=.28,lw=0)
        ax.plot(x,response(base),color=style.C_BLACK,ls='--',lw=2.4,label='H')
        ax.plot(x,response(a+b),color=style.C_BLUE,lw=2.4,label='H + B')
        ax.set(xlabel=('Extraction condition X' if case.key == 'extraction' else 'Physiological condition X'),ylabel='Response f',xlim=(-1,1),ylim=(.30,.75))
        ax.legend(loc='lower right')
    finish(fig,axs,'Hypothetical H (existing) and B (added); fixed H amount, b=1; K=1.\n'
        'Lines: Z=0, not means; B shading: Z in [−1,1], not confidence intervals; H has no Z.\n'
        'X and Z uniform, independent. Inputs and outputs dimensionless.\n'
        r'Extraction: $\gamma=0.8,\ a_Z=0.12$ (post hoc); sensitivity: $\gamma=1,\ a_Z=0.08$.')
    save(fig,'figure6')


def figure7():
    with GRID.open(newline='') as f: allrows=list(csv.DictReader(f))
    assert len(allrows)==36663
    rows=[r for r in allrows if r['case']=='extraction']
    assert len(rows)==12221
    def seg(g):
        a=sorted((r for r in rows if abs(float(r['strength'])-g)<1e-9 and float(r['q'])<=.360001),key=lambda r:float(r['q']))
        assert len(a)==73
        return a
    strong,weak,neutral=seg(.8),seg(.2),seg(0)
    q=np.array([float(r['q']) for r in strong]); w=list(csv.DictReader(WEAK.open()))
    assert len(w)==len(q) and np.allclose(q,[float(r['q']) for r in w])
    h=evaluate(CASES[0],0); cm,cv=competitor(CASES[0]); cu=cm-100*cv
    fig,axs=plt.subplots(2,2,figsize=(165/25.4,165/25.4))
    ax=axs[0,0]
    for data,c,ls,lab in [(strong,style.C_BLUE,'-','g = 0.8'),(weak,style.C_VERM,'--','g = 0.2')]:
        ax.plot(q,[float(r['mean']) for r in data],c=c,ls=ls,lw=2.4,label=lab)
    ax.axhline(h['mean'],color=style.C_BLACK,ls=':',lw=1.2,label='H')
    ax.axhline(cm,color=style.C_GREY,ls='-.',lw=1.2,label='H + C')
    ax.set(xlabel='B variation q',ylabel='Mean response',xlim=(0,.36),ylim=(.46,.66))
    ax.set_title('K = 1', fontsize=10)
    ax.legend(loc='center right')
    ax=axs[0,1]
    for data,c,ls,lab in [(strong,style.C_BLUE,'-','g = 0.8, K = 1'),(weak,style.C_VERM,'--','g = 0.2, K = 1'),(neutral,style.C_GREY,'-.','g = 0, K = 1')]:
        ax.plot(q,[float(r['variance_ratio']) for r in data],c=c,ls=ls,lw=2.4,label=lab)
    ax.plot(q,[float(r['variance_ratio']) for r in w],c=style.C_VERM,ls=':',lw=2.4,label='g = 0.2, K = 10')
    ax.axhline(1,color=style.C_BLACK,ls='--',lw=1.2)
    ax.set(xlabel='B variation q',ylabel='Var(H+B) / Var(H)',xlim=(0,.36),ylim=(0,1.30))
    ax.legend(loc='upper left', frameon=True, facecolor='white', edgecolor='none', framealpha=1)
    ax=axs[1,0]
    gs=sorted({float(r['strength']) for r in rows}); qs=sorted({float(r['q']) for r in rows})
    assert len(gs)==101 and len(qs)==121
    values=np.array([float(r['variance_ratio']) for r in rows]).reshape(len(gs),len(qs))
    means=np.array([r['mean_ok']=='True' for r in rows]).reshape(len(gs),len(qs))
    assert means.all()
    gmesh,qmesh=np.meshgrid(gs,qs,indexing='ij')
    linear=((.45-.30*gmesh)**2+qmesh**2)/(.45**2)
    # Categories compare two different models, not causal portions of one variance.
    category=np.where(values>=1,0,np.where(linear<1,2,1))
    ax.contourf(gmesh,qmesh,category,levels=[-.5,.5,1.5,2.5],
        colors=['#f5f5f5','#f7e4d6','#d8e8f3'])
    ax.contourf(gmesh,qmesh,category,levels=[.5,1.5],colors='none',hatches=['.'])
    ax.contour(gmesh,qmesh,values,levels=[1],colors=[style.C_BLACK],linewidths=1.6)
    analytic=np.sqrt(np.maximum(0,.27*np.array(gs)-.09*np.array(gs)**2))
    ax.plot(gs,analytic,color=style.C_BLUE,ls='--',lw=2.2,label='Linear ratio = 1')
    boundary=.6-.3*np.array(gs)
    ax.fill_between(gs,boundary,.6,facecolor='none',edgecolor=style.C_GREY,
                    hatch='///',linewidth=0,zorder=3)
    ax.plot(gs,boundary,color=style.C_BLACK,ls=':',lw=1.6,label='Minimum B = 0')
    ax.plot([.8],[.12],marker='o',ms=6,c=style.C_BLUE,markeredgecolor='white',ls='None')
    ax.plot([.2],[.32],marker='s',ms=6,c=style.C_VERM,markeredgecolor='white',ls='None')
    ax.set(xlabel='Compensation strength g',ylabel='B variation q',xlim=(0,2),ylim=(0,.6))
    ax.legend(handles=[Line2D([0],[0],color=style.C_BLUE,ls='--',lw=2,label='Input ratio = 1'),
         Line2D([0],[0],color=style.C_BLACK,ls='-',lw=1.6,label='Output ratio = 1'),
         Line2D([0],[0],color=style.C_BLACK,ls=':',lw=1.6,label='Min B = 0')],
         loc='upper right',frameon=True,facecolor='white',edgecolor='none',framealpha=.9)
    ax=axs[1,1]
    lam=np.linspace(0,180,361)
    mu=np.array([float(r['mean']) for r in strong]); var=np.array([float(r['variance']) for r in strong])
    diff=mu[None,:]-cm-lam[:,None]*(var[None,:]-cv)
    ax.contourf(q,lam,diff,levels=[-10,0,10],colors=['#f7e4d6','#d8e8f3'])
    ax.contourf(q,lam,diff,levels=[-10,0],colors='none',hatches=['.'])
    ax.contour(q,lam,diff,levels=[0],colors=[style.C_BLUE],linewidths=2.4)
    ax.axhline(100,color=style.C_BLACK,ls='--',lw=1.2)
    crossing=np.interp(0, diff[200,::-1],q[::-1])
    ax.plot(crossing,100,'o',color=style.C_BLUE,markeredgecolor='white',markersize=5)
    ax.text(.02,.87,'H + B preferred',transform=ax.transAxes,fontsize=9)
    ax.text(.46,.10,'H + C preferred',transform=ax.transAxes,fontsize=9,
            bbox={'facecolor':'white','edgecolor':'none','alpha':.9,'pad':1})
    ax.text(.03,104,'λ = 100',fontsize=9,va='bottom')
    ax.set(xlabel='B variation q',ylabel='Variance weight λ',xlim=(0,.36),ylim=(0,180))
    finish(fig,axs,'Hypothetical extraction model; fixed H, b=1; X and Z uniform, independent.\n'
        'a,b: g values chosen after exploration; q is B noise amplitude.\n'
        'c: blue = both ratios below 1; dotted orange = output only; diagonal hatch: B can be negative.\n'
        'c: circles/squares mark g,q = 0.8,0.12 / 0.2,0.32; K=1.\n'
        'd: g=0.8, K=1; U=mean−λ×variance; C is fixed, q=0.12.')
    save(fig,'figure7')

if __name__=='__main__':
    setup(); figure6(); figure7()
