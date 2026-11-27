"""Four-panel figures from stored grids; 165 × 145 mm, project bold style."""
from pathlib import Path
import sys
import numpy as np
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'code/scripts'))
import _figstyle as st
from model import linear, threshold, quadrature
OUT=ROOT/'results/final/261029_multilayer_minimal'
st.apply_style();plt.rcParams.update({'savefig.bbox':None,'font.size':10,'axes.labelsize':10,
 'xtick.labelsize':9,'ytick.labelsize':9,'legend.fontsize':9,'axes.titlesize':10,
 'axes.linewidth':1.2,'xtick.major.width':1.2,'ytick.major.width':1.2})
blue,red=st.C_BLUE,st.C_VERM

def finish(fig,axs,caption):
 for i,ax in enumerate(axs.flat):
  st.panel_label(ax,chr(97+i),dx=-.14,dy=1.015);ax.texts[-1].set_fontsize(12)
 fig.text(.02,.018,caption,fontsize=8.5,va='bottom',color='.25')
 fig.subplots_adjust(left=.13,right=.96,top=.96,bottom=.25,wspace=.47,hspace=.62)

def save(fig,name):
 for fmt in ['png','pdf','svg']:fig.savefig(OUT/f'{name}.{fmt}',dpi=300)
 plt.close(fig)

def figure1():
 ds=np.linspace(0,.2,401);ss=np.linspace(0,.28,281);q=.05
 fig,axs=plt.subplots(2,2,figsize=(165/25.4,145/25.4))
 ax=axs[0,0];base=np.full_like(ds,.04);v=(.2-ds)**2+q*q
 ax.plot(ds,base,color=st.C_BLACK,lw=2.4,ls='--',label='A')
 ax.plot(ds,v,color=blue,lw=2.4,label='A + B')
 ax.set(xlabel='Compensation strength d',ylabel='Manufacturing variance',xlim=(0,.2),ylim=(0,.045));ax.legend(loc='center right')
 ax=axs[0,1]
 for qv,ls in [(0,':'),(.025,'--'),(.05,'-')]:
  ax.plot(ds,[threshold(d,qv) for d in ds],color=blue,ls=ls,lw=2.4,label=f'q = {qv:g}')
 ax.set(xlabel='Compensation strength d',ylabel='Absorption variation s',xlim=(0,.2),ylim=(0,.28))
 ax.text(.105,.025,'A + B lower',fontsize=9,color=blue);ax.text(.135,.25,'A + B higher',fontsize=9,color=red)
 ax.legend(loc='upper left',handlelength=2.4)
 ax=axs[1,0];a=np.array([linear(.15,q,s)['var_a'] for s in ss]);b=np.array([linear(.15,q,s)['var_b'] for s in ss])
 ax.plot(ss,a,color=st.C_BLACK,ls='--',lw=2.4,label='A');ax.plot(ss,b,color=blue,lw=2.4,label='A + B')
 ax.axvline(threshold(.15,q),color=st.C_GREY,ls=':',lw=1.2)
 ax.text(.172,.037,'equal',fontsize=9,color=st.C_GREY)
 ax.set(xlabel='Absorption variation s',ylabel='Final response variance',xlim=(0,.28),ylim=(0,.048));ax.legend(loc='upper left')
 ax=axs[1,1];dv=np.array([linear(.15,q,s)['var_b']-linear(.15,q,s)['var_a'] for s in ss]);co=np.array([linear(.15,q,s)['covariance'] for s in ss])
 ax.plot(ss,dv,color=red,lw=2.4,label='Var(A + B) − Var(A)');ax.plot(ss,co,color=blue,lw=2.4,ls='--',label='Exposure covariance')
 ax.axhline(0,c=st.C_BLACK,ls=':',lw=1.2);ax.set(xlabel='Absorption variation s',ylabel='Variance / covariance',xlim=(0,.28),ylim=(-.012,.017));ax.legend(loc='upper left')
 finish(fig,axs,'Hypothetical A versus A + B; all values dimensionless.\n'
  'A fixed; μA=1, μB=0.5, a=0.2, r0=0.5; a,c,d: q=0.05; c,d: d=0.15.\n'
  'd: compensation; q: B variation; s: shared absorption variation; b: equal variance lines.');save(fig,'figure1')

def figure2():
 ss=np.linspace(0,.28,81);q=.05;d=.15
 lin=[linear(d,q,s) for s in ss]; sat=[quadrature(d,q,s,20) for s in ss]
 fig,axs=plt.subplots(2,2,figsize=(165/25.4,145/25.4))
 ax=axs[0,0]
 ax.plot(ss,[z['var_b']/z['var_a'] for z in lin],color=blue,lw=2.4,label='Linear')
 ax.plot(ss,[z['var_b']/z['var_a'] for z in sat],color=red,ls='--',lw=2.4,label='Saturated')
 ax.axhline(1,c=st.C_BLACK,ls=':',lw=1.2);ax.set(xlabel='Absorption variation s',ylabel='Var(A + B) / Var(A)',xlim=(0,.28),ylim=(0,1.8));ax.legend(loc='upper left')
 ax=axs[0,1];delta=np.array([z['var_b']-z['var_a'] for z in lin]);
 ax.plot(ss,delta,color=blue,lw=2.4,label='No added noise')
 ax.plot(ss,[(z['var_b']+.01)-(z['var_a']+.01) for z in lin],color=red,lw=2.4,ls='--',label='Noise variance = 0.01')
 ax.axhline(0,c=st.C_BLACK,ls=':',lw=1.2);ax.set(xlabel='Absorption variation s',ylabel='Variance difference (A + B − A)',xlim=(0,.28));ax.legend(loc='upper left')
 ax=axs[1,0];
 ax.plot(ss,[z['var_b']/z['var_a'] for z in lin],color=blue,lw=2.4,label='No added noise')
 ax.plot(ss,[(z['var_b']+.01)/(z['var_a']+.01) for z in lin],color=red,lw=2.4,ls='--',label='Noise variance = 0.01')
 ax.axhline(1,c=st.C_BLACK,ls=':',lw=1.2);ax.set(xlabel='Absorption variation s',ylabel='Var(A + B) / Var(A)',xlim=(0,.28),ylim=(0,1.8));ax.legend(loc='upper left')
 ax=axs[1,1];lams=np.linspace(0,100,201); delta_mu=.25
 U=delta_mu-lams[:,None]*delta[None,:]
 ax.contourf(ss,lams,U,levels=[-10,0,10],colors=['#f8e2db','#dce8f4'])
 ax.contourf(ss,lams,U,levels=[-10,0],colors='none',hatches=['...'])
 ax.contour(ss,lams,U,levels=[0],colors=[st.C_BLACK],linewidths=2.0)
 ax.text(.014,72,'A + B',color=blue,fontsize=10,fontweight='bold');ax.text(.218,75,'A',color=red,fontsize=10,fontweight='bold')
 ax.set(xlabel='Absorption variation s',ylabel='Variance weight λ',xlim=(0,.28),ylim=(0,100))
 finish(fig,axs,'Hypothetical, dimensionless; d=0.15, q=0.05, K=0.5.\n'
  'Ratios use each model’s A baseline; noise is independent; d: candidate with larger U.');save(fig,'figure2')

if __name__=='__main__':figure1();figure2()
