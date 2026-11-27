"""Candidate comparison, complete success maps, and exposure-space geometry."""
from pathlib import Path
import csv,json,sys
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.colors import ListedColormap,LinearSegmentedColormap,TwoSlopeNorm
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'code/scripts'))
from _figstyle import (apply_style,C_BLUE,C_VERM,C_GREY,C_BLACK,C_WHITE,
                       PROJECT_REFERENCE_BOLD_PROFILE,panel_label,finalize)
from analyze import OUT,BASE

COL={'A':C_BLACK,'effect':C_VERM,'regulator':C_BLUE}
NAME={'A':'A','effect':'A + effect','regulator':'A + regulator'}
LS={'A':':','effect':'-','regulator':'--'}
setting=json.loads((OUT/'settings.json').read_text());s=setting['selected_s']


def read(name):
    with (OUT/name).open() as f:return list(csv.DictReader(f))


def label(ax,letter,dx=-.15):
    panel_label(ax,letter,dx=dx,dy=1.02);ax.texts[-1].set_fontsize(12)


def finish(fig,name,caption,params,margins):
    finalize(fig,caption,params=params,height_in=.72)
    fig.texts[-1].set_fontsize(8);fig.texts[-1].set_color('0.2')
    fig.subplots_adjust(**margins)
    for ext in ['pdf','svg','png']:fig.savefig(OUT/f'{name}.{ext}',dpi=300,bbox_inches=None)
    plt.close(fig)


def curve(candidate,response='K3',seed=261029):
    rr=[r for r in read('q_curves.csv') if r['candidate']==candidate and r['response']==response and int(r['seed'])==seed]
    return sorted(rr,key=lambda r:float(r['q']))


def main_figure():
    fig=plt.figure(figsize=(165/25.4,180/25.4))
    gs=fig.add_gridspec(3,2,height_ratios=[.45,1.2,1.2])
    a=fig.add_subplot(gs[0,:]);b=fig.add_subplot(gs[1,0]);c=fig.add_subplot(gs[1,1])
    d=fig.add_subplot(gs[2,0]);e=fig.add_subplot(gs[2,1])
    for ax,letter in zip([a,b,c,d,e],'abcde'):label(ax,letter,-.06 if ax is a else -.16)
    a.set(xlim=(0,1),ylim=(0,1));a.axis('off')
    for xx,text in [(.08,'Fixed A'),(.36,'Exposure'),(.64,'Targets\nT1 / T2'),(.92,'Function F')]:
        a.text(xx,.80,text,ha='center',va='center',fontsize=10)
    for x1,x2 in [(.16,.27),(.45,.54),(.73,.82)]:
        a.annotate('',(x2,.8),(x1,.8),arrowprops={'arrowstyle':'->','lw':2.4,'color':'black'})
    a.annotate('',(.36,.64),(.27,.24),arrowprops={'arrowstyle':'->','lw':2.4,'color':C_BLUE})
    a.text(.21,.10,'Regulator: changes A uptake',ha='center',fontsize=9,color=C_BLUE)
    a.annotate('',(.64,.64),(.69,.24),arrowprops={'arrowstyle':'->','lw':2.4,'color':C_VERM})
    a.text(.75,.10,'Effect: adds target input',ha='center',fontsize=9,color=C_VERM)
    for candidate in ['A','effect','regulator']:
        rr=curve(candidate);q=np.array([float(r['q']) for r in rr])
        b.plot(q,[float(r['mean']) for r in rr],color=COL[candidate],ls=LS[candidate],lw=2.4,label=NAME[candidate])
        c.plot(q,[float(r['ratio']) for r in rr],color=COL[candidate],ls=LS[candidate],lw=2.4)
    input_rows=curve('regulator','input')
    c.plot([float(r['q']) for r in input_rows],[float(r['ratio']) for r in input_rows],
           color=C_BLUE,ls='-.',lw=2.0,label='A + regulator, G')
    c.legend(loc='upper left',handlelength=1.8)
    b.set(xlabel='Manufacturing SD q',ylabel='Mean F',xlim=(0,.28),ylim=(.195,.278),xticks=[0,.05,.14,.28])
    c.set(xlabel='Manufacturing SD q',ylabel='Variance ratio to A',xlim=(0,.28),ylim=(.9,1.7),xticks=[0,.05,.14,.28])
    b.legend(loc='lower center',bbox_to_anchor=(1.12,1.08),ncol=3,handlelength=1.7,columnspacing=.8)
    for q,mark in [(.05,'o'),(.28,'s')]:
        for ax in [b,c]:ax.axvline(q,color='0.65',ls=':',lw=1.1,zorder=0)
        for candidate in ['A','effect','regulator']:
            rr=next(r for r in curve(candidate) if abs(float(r['q'])-q)<1e-9)
            if candidate=='A' and q>.1:continue
            d.scatter(float(rr['mean']),1000*float(rr['var']),s=45,marker=mark,
                      facecolors='white' if mark=='o' else COL[candidate],edgecolors=COL[candidate],linewidths=1.5,zorder=4)
    for candidate in ['effect','regulator']:
        rr=[next(r for r in curve(candidate) if abs(float(r['q'])-q)<1e-9) for q in [.05,.28]]
        d.annotate('',(float(rr[1]['mean']),1000*float(rr[1]['var'])),
                   (float(rr[0]['mean']),1000*float(rr[0]['var'])),
                   arrowprops={'arrowstyle':'->','color':COL[candidate],'lw':1.6})
    d.set(xlabel='Mean F',ylabel=r'Variance of F ($\times 10^{-3}$)',xlim=(.195,.28),ylim=(2.7,5.3))
    d.set_title('Arrows: increasing q',fontsize=9,pad=7)
    d.legend(handles=[Line2D([],[],marker='o',ls='',mfc='white',mec='black',label='q = 0.05'),
                      Line2D([],[],marker='s',ls='',color='black',label='q = 0.28')],loc='upper left',handlelength=.9)
    q=np.array([float(r['q']) for r in curve('A')]);lam=np.geomspace(1,3000,300)
    mu=np.array([[float(r['mean']) for r in curve(n)] for n in ['A','effect','regulator']])
    va=np.array([[float(r['var']) for r in curve(n)] for n in ['A','effect','regulator']])
    winner=np.argmax(mu[:,None,:]-lam[None,:,None]*va[:,None,:],axis=0)
    e.pcolormesh(q,lam,winner,cmap=ListedColormap(['#EBEBEB','#F7E3DF','#DFE4EE']),vmin=0,vmax=2,shading='nearest',rasterized=True)
    for candidate_id in [1,2]:
        for competitor in [0,candidate_id-1]:
            if competitor==candidate_id:continue
            den=va[candidate_id]-va[competitor];num=mu[candidate_id]-mu[competitor]
            cut=np.divide(num,den,out=np.full_like(num,np.nan),where=abs(den)>1e-12)
            valid=(cut>=1)&(cut<=3000)
            # Only visible if the equal utilities are on the upper envelope.
            for i in np.flatnonzero(valid):
                u=mu[:,i]-cut[i]*va[:,i]
                valid[i]=u[candidate_id]>=u.max()-1e-10
            e.plot(q,np.where(valid,cut,np.nan),color='black',lw=1.2)
    e.set(yscale='log',xlabel='Manufacturing SD q',ylabel=r'Variance weight $\lambda$',
          xlim=(0,.28),ylim=(1,3000),xticks=[0,.14,.28],yticks=[1,10,100,1000])
    e.set_title('Highest utility',fontsize=10,pad=7)
    e.text(.035,3,'A + effect',color=C_VERM,fontsize=9)
    e.text(.035,180,'A + regulator',color=C_BLUE,fontsize=9)
    e.text(.26,1900,'A',fontsize=9,ha='center')
    finish(fig,'figure7_candidates',
        'Fixed A; alternative herbal candidates, hypothetical H-C-T-F model. Higher F is beneficial.',
        f'K = 3; s = {s:g}, shared loading = 1; exposure-dependent regulation and uptake change.\n'
        'q is added-herb manufacturing SD; post hoc slice. c: dash-dot = input; other curves = F.\n'
        'Each response uses its own A variance; input variance rises in this slice.\n'
        '131,072 QMC points; utility = mean F - lambda Var(F). At lambda = 0, effect is preferred.',
        dict(left=.15,right=.98,top=.95,bottom=.20,hspace=.59,wspace=.62))


def success_maps():
    rows=read('q_s_grid.csv');q=np.unique([float(r['q']) for r in rows]);ss=np.unique([float(r['s']) for r in rows])
    ratios=np.array([float(r['ratio']) for r in rows]);vmin=min(.5,float(ratios.min()));vmax=max(2.4,float(ratios.max()))
    cmap=LinearSegmentedColormap.from_list('variance',[C_BLUE,C_WHITE,C_VERM]);norm=TwoSlopeNorm(1,vmin,vmax)
    fig,axs=plt.subplots(2,3,figsize=(165/25.4,143/25.4),sharex=True,sharey=True)
    for row,candidate in enumerate(['effect','regulator']):
        for col,response in enumerate(['input','K3','K05']):
            ax=axs[row,col];z=np.array([[next(float(r['ratio']) for r in rows if r['candidate']==candidate
                and r['response']==response and abs(float(r['q'])-qq)<1e-9 and abs(float(r['s'])-s0)<1e-9)
                for qq in q] for s0 in ss])
            mesh=ax.pcolormesh(q,ss,z,cmap=cmap,norm=norm,shading='nearest',rasterized=True)
            if z.min()<1<z.max():ax.contour(q,ss,z,levels=[1],colors='black',linewidths=1.3)
            interior=z[3:-3,5:-5]
            for sign,func in [('+',np.argmax),('−',np.argmin)]:
                iy,ix=np.unravel_index(func(interior),interior.shape);iy+=3;ix+=5
                if (sign=='+' and z[iy,ix]>1) or (sign=='−' and z[iy,ix]<1):
                    ax.text(q[ix],ss[iy],sign,ha='center',va='center',fontsize=12,
                            bbox={'facecolor':'white','alpha':.85,'edgecolor':'none','pad':.4})
            ax.axhline(s,color='0.25',ls=':',lw=1.1)
            ax.scatter([.05,.28],[s,s],marker='o',s=19,facecolor='white',edgecolor='black',zorder=5,clip_on=False)
            ax.set(xlim=(0,.28),ylim=(0,.28),xticks=[0,.14,.28],yticks=[0,.14,.28])
            label(ax,'abcdef'[row*3+col],-.22)
            if row==0:ax.set_title({'input':'Input G','K3':'F, K = 3','K05':'F, K = 0.5'}[response],fontsize=10,pad=13)
            if row==1:ax.set_xlabel('Manufacturing SD q')
            if col==0:ax.set_ylabel(('A + effect' if row==0 else 'A + regulator')+'\nAbsorption noise s')
    bar=fig.add_axes([.91,.25,.018,.55]);fig.colorbar(mesh,cax=bar,ticks=[.5,1,1.5,2,2.4])
    bar.set_title('Variance\nratio',fontsize=9,pad=10)
    finish(fig,'success_regions',
        'Var(A + candidate) / Var(A), corresponding response; black contour = 1.\n'
        '+ / - indicate higher / lower variance than A; same color scale in all panels.',
        f'Every q-s grid point shown; {len(q)*len(ss):,} settings per candidate/response, 32,768 QMC points.\n'
        f'Dotted s = {s:g} is the post hoc slice; circles mark q = 0.05 and 0.28. Mean also evaluated.\n'
        'Input, K = 3 and K = 0.5 use their own A denominator. No clinical success probability.',
        dict(left=.15,right=.86,top=.90,bottom=.22,hspace=.43,wspace=.35))


def geometry_figure():
    rows=read('geometry_moments.csv');points=np.load(OUT/'geometry_exposures.npz')
    fig,axs=plt.subplots(2,3,figsize=(165/25.4,132/25.4),sharex=True,sharey=True)
    for i,q in enumerate([.05,.28]):
        for j,candidate in enumerate(['A','effect','regulator']):
            ax=axs[i,j];r=next(r for r in rows if r['candidate']==candidate and abs(float(r['q'])-q)<1e-9)
            ee=points[f'{candidate}_{q:g}'];center=ee.mean(axis=1);cov=np.cov(ee,ddof=0)
            vals,vecs=np.linalg.eigh(cov);angle=np.linspace(0,2*np.pi,200)
            ellipse=center[:,None]+vecs@(np.sqrt(np.maximum(vals,0))[:,None]*np.array([np.cos(angle),np.sin(angle)]))
            ax.scatter(ee[0],ee[1],s=.3,c=COL[candidate],alpha=.035,rasterized=True)
            ax.plot(ellipse[0],ellipse[1],lw=2.4,color='black')
            principal=vecs[:,-1]*np.sqrt(vals[-1]);ends=center[:,None]+principal[:,None]*np.array([[-1,1]])
            ax.plot(ends[0],ends[1],color='0.4',lw=1.5,ls='--')
            g=np.array([float(r['grad_x']),float(r['grad_y'])]);direction=g/np.linalg.norm(g)*.17
            ax.annotate('',center+direction,center,arrowprops={'arrowstyle':'->','color':'black','lw':2.2})
            ax.plot(center[0],center[1],marker='o',ms=4,color='black')
            ax.text(.03,.96,f'q = {q:g}\n'+r'$\theta$ = '+f"{float(r['acute_angle_degrees']):.1f}°",transform=ax.transAxes,va='top',fontsize=9)
            ax.text(.98,.96,r'$|\nabla m|$ = '+f"{float(r['gradient_norm']):.3f}",transform=ax.transAxes,ha='right',va='top',fontsize=8)
            ax.set(xlim=(.15,1.05),ylim=(-.05,.7),xticks=[.2,.6,1.],yticks=[0,.3,.6],aspect='equal')
            if i==0:ax.set_title(NAME[candidate],fontsize=10,pad=14)
            if i==1:ax.set_xlabel('A exposure (a.u.)')
            if j==0:ax.set_ylabel('Candidate exposure\n(a.u.)')
            label(ax,'abcdef'[i*3+j],-.22)
    finish(fig,'exposure_geometry',
        'Actual exposure coordinates, same axes. All 32,768 upstream QMC points are shown per panel.',
        'Contour = covariance 1 SD, not CI or coverage; dot = mean. Dashed axis = principal SD.\n'
        'Solid arrow = normalized gradient of m = E[F | exposures]; theta = acute angle to principal axis.\n'
        f'K = 3, s = {s:g}; A baseline is identical across q. Regulator has zero direct candidate gradient.',
        dict(left=.12,right=.98,top=.91,bottom=.21,hspace=.43,wspace=.27))


def variance_diagnostic():
    rows=read('geometry_moments.csv');groups=[('A',.05),('effect',.05),('regulator',.05),('effect',.28),('regulator',.28)]
    fig,ax=plt.subplots(figsize=(165/25.4,87/25.4))
    for i,(candidate,q) in enumerate(groups):
        r=next(r for r in rows if r['candidate']==candidate and abs(float(r['q'])-q)<1e-9)
        between=1000*float(r['var_between']);within=1000*float(r['var_within'])
        ax.bar(i,between,width=.60,color=COL[candidate],edgecolor=COL[candidate])
        ax.bar(i,within,bottom=between,width=.60,facecolor='white',edgecolor=COL[candidate],hatch='////',lw=1.2)
        ax.scatter(i,1000*float(r['local_projection']),marker='D',s=38,facecolor='white',edgecolor='black',zorder=4)
    ax.set(xticks=np.arange(5),xticklabels=['A','A + effect\nq = 0.05','A + regulator\nq = 0.05','A + effect\nq = 0.28','A + regulator\nq = 0.28'],
           ylabel=r'Variance of F ($\times 10^{-3}$)',ylim=(0,5.7))
    ax.legend(handles=[Patch(facecolor='0.45',label='Exposure-driven'),Patch(facecolor='white',edgecolor='black',hatch='////',label='Downstream'),
                       Line2D([],[],marker='D',ls='',mfc='white',mec='black',label='Local exposure approximation')],
              loc='lower center',bbox_to_anchor=(.5,1.01),ncol=3,columnspacing=1,handlelength=1.2)
    label(ax,'a',-.10)
    finish(fig,'geometry_variance',
        'Full nonlinear variance = Var(E[F | exposures]) + E[Var(F | exposures)].',
        f'K = 3, s = {s:g}; 32,768 upstream QMC points; 5 x 5 x 5 downstream quadrature.\n'
        'Diamonds approximate exposure-driven variance only; they exclude downstream residual variation.',
        dict(left=.13,right=.98,top=.84,bottom=.29))


if __name__=='__main__':
    apply_style()
    plt.rcParams.update({'font.size':9,'axes.labelsize':10,'axes.titlesize':10,'xtick.labelsize':9,
        'ytick.labelsize':9,'legend.fontsize':9,'axes.linewidth':1.2,'xtick.major.width':1.2,
        'ytick.major.width':1.2,'savefig.bbox':None})
    main_figure();success_maps();geometry_figure();variance_diagnostic()
