"""Figures display all 11 endpoints; no digitized observations."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from _figstyle import apply_style,C_BLUE,C_VERM,C_GREY,C_GREEN,panel_label,finalize
from source import DEFAULT_OUT,ORDER,SAMPLES

OFFSETS = {'PV120':{'S1':(-22,23),'S3':(-25,10),'S7':(8,27),'S8':(-20,-14),'S6':(10,10)},
           'WBV150':{'S1':(6,3),'S2':(-18,8),'S6':(8,6),'S8':(-18,-12)},
           'WBV200':{'S3':(8,0),'S8':(-23,0)},
           'PT':{'S1':(8,-8),'S2':(-21,5),'S4':(7,-7),'S6':(8,8),'S8':(-25,0)},
           'WBV50':{'S3':(7,5),'S4':(7,6)},'APTT':{'S3':(-20,9),'S5':(7,-6)},
           'MPAR':{'S2':(4,5)},'EAI':{'S2':(7,2),'S4':(-17,5)}}

def save(fig,out,name):
    for ext in ['png','pdf']:fig.savefig(out/f'{name}.{ext}',dpi=220)
    plt.close(fig)

def make(out=DEFAULT_OUT):
    apply_style();out=Path(out);(out/'figures').mkdir(exist_ok=True)
    m=pd.read_csv(out/'moments.csv');e=pd.read_csv(out/'selection_intervals.csv')
    f=pd.read_csv(out/'selection_uncertainty.csv');dest=out/'figures'
    fig,axes=plt.subplots(4,3,figsize=(10,11))
    for k,(metric,ax) in enumerate(zip(ORDER,axes.flat)):
        g=m.query('outcome==@metric').set_index('sample').loc[SAMPLES]
        en=e.query('outcome==@metric and rule=="directional"')
        best=g.benefit.idxmax();chosen=set(en['sample'])
        for i,row in g.iterrows():
            color=C_BLUE if i==best else C_VERM if i in chosen else C_GREY
            ax.scatter(row['mean'],row.variance,c=color,s=26,zorder=3)
            dx,dy=(3,4) if int(i[1:])%2 else (3,-9)
            dx,dy=OFFSETS.get(metric,{}).get(i,(dx,dy))
            ax.annotate(i,(row['mean'],row.variance),xytext=(dx,dy),textcoords='offset points',fontsize=7,
                        arrowprops=dict(arrowstyle='-',lw=.35,color=C_GREY) if abs(dx)>10 or abs(dy)>15 else None)
        ax.axvline(g.control_mean.iloc[0],color=C_GREEN,ls='--',lw=.8)
        ax.set_title(metric+(' (increase preferred)' if g.direction.iloc[0]>0 else ' (decrease preferred)'))
        unit=g.unit.iloc[0].replace('mPa*s','mPa s').replace('not stated','printed scale')
        ax.set_xlabel(f'Mean ({unit})');ax.set_ylabel(f'Variance ({unit})²')
        ax.margins(x=.22,y=.2);ax.set_ylim(bottom=0);panel_label(ax,chr(97+k),dx=-.12)
    axes.flat[-1].axis('off')
    axes.flat[-1].text(0,1,'One point = one formulation\n\nBlue: mean-only choice\nOrange: choice at positive lambda\nGrey: not selected at any lambda\nGreen dashed: control mean\n\nObserved summaries; n = 10 per group.\nCIs are reported separately.',va='top',fontsize=9)
    finalize(fig,'Figure 1. Observed mean and between-animal variance in all nine formulations.',
             'Table S1; SD squared; 11 endpoints evaluated separately.',height_in=.55)
    save(fig,dest,'figure1_mean_variance')

    # Different questions: sampling uncertainty in values, then in selection.
    fig,axes=plt.subplots(2,2,figsize=(10,7.6))
    for col,metric in enumerate(['WBV150','MPAR']):
        g=m.query('outcome==@metric').set_index('sample').loc[SAMPLES]
        ax=axes[0,col]
        for i,row in g.iterrows():
            ax.errorbar(row['mean'],row.variance,xerr=[[row['mean']-row.mean_low],[row.mean_high-row['mean']]],
                yerr=[[row.variance-row.variance_low],[row.variance_high-row.variance]],
                fmt='o',ms=4,color=C_BLUE,ecolor=C_GREY,elinewidth=.6,capsize=2)
            ax.annotate(i,(row['mean'],row.variance),xytext=OFFSETS.get(metric,{}).get(i,(4,4)),textcoords='offset points',fontsize=7)
        ax.axvline(g.control_mean.iloc[0],color=C_GREEN,ls='--',lw=.8)
        ax.set_title(metric+' | mean and variance with individual 95% CIs')
        unit=g.unit.iloc[0].replace('mPa*s','mPa s').replace('not stated','printed scale')
        ax.set_xlabel('Mean ('+unit+')');ax.set_ylabel('Variance ('+unit+')²');ax.set_ylim(bottom=0)
        panel_label(ax,chr(97+col),dx=-.1)
        sub=f.query('outcome==@metric and rule=="directional"')
        piv=sub.pivot(index='sample',columns='lambda_value',values='selection_frequency').loc[SAMPLES]
        ax=axes[1,col];im=ax.imshow(piv.to_numpy(),vmin=0,vmax=1,cmap='Blues',aspect='auto')
        ax.set_yticks(range(9),SAMPLES);ax.set_xticks(range(len(piv.columns)),['∞' if np.isinf(x) else f'{x:.3g}' for x in piv.columns],rotation=35,ha='right')
        for i in range(9):
            for j in range(len(piv.columns)):
                v=piv.iloc[i,j]
                ax.text(j,i,f'{100*v:.0f}',ha='center',va='center',fontsize=7,color='white' if v>.5 else 'black')
        ax.set_xlabel('Lambda (inverse endpoint unit); ∞ = variance only')
        ax.set_title(metric+' | selection frequency (%) in normal resampling')
        panel_label(ax,chr(99+col),dx=-.1)
    finalize(fig,'Figure 3. Value uncertainty and selection instability are separate questions.',
        'Normal independent groups; individual CIs; 50,000 plug-in resamples; seed 261025. No cross-endpoint pooling.',height_in=.65)
    save(fig,dest,'figure3_uncertainty')

    fig,axes=plt.subplots(4,3,figsize=(10,11))
    for k,(metric,ax) in enumerate(zip(ORDER,axes.flat)):
        a=e.query('outcome==@metric')
        for row_y,rule,color in [(1,'directional',C_BLUE),(0,'normal_closeness',C_VERM)]:
            rows=list(a.query('rule==@rule and not point_only').itertuples())
            for j,r in enumerate(rows):
                if r.point_only:continue
                x=j/max(1,len(rows)-1)
                ax.text(x,row_y,r.sample,color=color,ha='center',va='center',fontsize=9,fontweight='bold')
                if j:
                    left=(j-1)/max(1,len(rows)-1)
                    ax.annotate('',xy=(x-.045,row_y),xytext=(left+.045,row_y),arrowprops=dict(arrowstyle='->',color=color,lw=.7))
                    ax.text((left+x)/2,row_y-.20,f'{r.lambda_low:.3g}',ha='center',va='top',fontsize=7,rotation=30 if len(rows)>4 else 0)
        ax.set_xticks([]);ax.set_xlim(-.12,1.12);ax.set_ylim(-.5,1.4)
        ax.set_yticks([0,1],['Normal mean\ncloseness','Original\ndirection'],fontsize=7)
        ax.set_title(metric);ax.set_xlabel('Increasing lambda → (ordered choices)');panel_label(ax,chr(97+k),dx=-.13)
        ax.spines['bottom'].set_visible(False)
    axes.flat[-1].axis('off');axes.flat[-1].text(0,1,'Two definitions of preferred mean:\n\nBlue: original effect direction\nOrange: near control-group mean\n\nNumber under arrow = switch lambda.\nSpacing indicates order, not magnitude.\nLast choice continues to infinity.\nEndpoint units differ; do not pool.',va='top',fontsize=9)
    finalize(fig,'Figure 2. Choice depends on variance preference and the definition of a desirable mean.',
        'Observed summaries; exact breakpoints are provided in the report and CSV.',height_in=.55)
    save(fig,dest,'figure2_selection')

if __name__=='__main__':make()
