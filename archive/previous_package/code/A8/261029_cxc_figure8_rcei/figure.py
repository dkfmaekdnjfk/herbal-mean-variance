from pathlib import Path
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'code/scripts'))
from _figstyle import apply_style, C_BLUE, C_VERM, C_GREY

apply_style()
plt.rcParams.update({'font.size': 9, 'axes.labelsize': 10, 'xtick.labelsize': 9,
                     'ytick.labelsize': 9, 'axes.linewidth': 1.2, 'savefig.bbox': None})
source = ROOT / 'results/final/261025_cxc_mean_variance'
out = ROOT / 'results/final/261029_cxc_figure8_rcei'
mom = pd.read_csv(source / 'moments.csv').query("outcome == 'WBV150'").set_index('sample')
intervals = pd.read_csv(source / 'selection_intervals.csv').query("outcome == 'WBV150' and rule == 'directional'")
unc = pd.read_csv(source / 'selection_uncertainty.csv').query("outcome == 'WBV150' and rule == 'directional'")
rcei = pd.read_csv(source / 'moments.csv').query("outcome == 'RCEI'").set_index('sample')
assert list(rcei.index) == [f'S{i}' for i in range(1, 10)]
assert list(mom.index) == [f'S{i}' for i in range(1, 10)]
assert list(intervals['sample']) == ['S2','S5','S3']
fig = plt.figure(figsize=(183/25.4, 190/25.4))
a = fig.add_axes([.11, .615, .36, .295])
d = fig.add_axes([.11, .20, .36, .275])
b = fig.add_axes([.61, .82, .28, .06])
b_limit = fig.add_axes([.91, .82, .02, .06])
c = fig.add_axes([.61, .20, .32, .45])
for name,row in mom.iterrows():
    color = C_BLUE if name=='S2' else C_VERM if name=='S3' else C_GREY
    if name in ('S2', 'S3'):
        a.errorbar(row['mean'], row['variance'], xerr=[[row['mean']-row.mean_low],[row.mean_high-row['mean']]],
                   yerr=[[row.variance-row.variance_low],[row.variance_high-row.variance]],
                   fmt='none', ecolor=color, elinewidth=1, capsize=2, zorder=1)
    a.plot(row['mean'], row['variance'], 'o' if name!='S3' else 's', color=color, markersize=6 if name in ('S2','S3') else 4)
    offset = {'S1':(-28,0), 'S4':(5,-7), 'S6':(5,8), 'S8':(-20,-13), 'S5':(-24,0), 'S3':(9,5)}.get(name,(4,4))
    a.annotate(name,(row['mean'],row['variance']),xytext=offset,textcoords='offset points',fontsize=9,
               arrowprops={'arrowstyle':'-', 'color':C_GREY, 'lw':0.8} if name in ('S1','S5','S8') else None)
a.set(xlabel='Mean blood viscosity (mPa s)\n(lower favored in this model)', ylabel='Between-rat variance (mPa s)²', xlim=(4.63,5.47), ylim=(-.01,.32))
for row in intervals.itertuples():
    lo=row.lambda_low; hi=min(row.lambda_high,2.8)
    color=C_BLUE if row.sample=='S2' else C_VERM if row.sample=='S3' else C_GREY
    b.barh(0,hi-lo,left=lo,height=.7,color=color,edgecolor='white',linewidth=.8)
    b.text((lo+hi)/2,0,row.sample,ha='center',va='center',color='black' if row.sample=='S5' else 'white',fontsize=9)
b.set(xlim=(0,2.8),ylim=(-.4,.4),xlabel=r'Variance weight $\lambda$ (mPa s)$^{-1}$')
b.set_yticks([]); b.spines['left'].set_visible(False)
b.set_xticks([0,.327332242226,1.33333333333,2.8],['0','0.33','1.33','2.8'])
b.set_title('Selected formulation',loc='left',pad=5)
b_limit.barh(0, 1, height=.7, color=C_VERM, edgecolor='white', linewidth=.8)
b_limit.set(xlim=(0, 1), ylim=(-.4, .4))
b_limit.set_yticks([])
b_limit.set_xticks([.5], [r'$\infty$'])
b_limit.tick_params(axis='x', length=0)
for spine in ('left', 'right', 'top'):
    b_limit.spines[spine].set_visible(False)
for x in (.896, .902):
    fig.lines.append(plt.Line2D([x-.002, x+.002], [.817, .823],
                               transform=fig.transFigure, color='black', lw=1.2))
vals=[0,.83033278778,2.66666666667]; groups=[]
for v in vals:
    sub=unc[np.isclose(unc.lambda_value,v)].set_index('sample').loc[mom.index]
    assert len(sub)==9 and abs(sub.selection_frequency.sum()-1)<1e-6
    groups.append(sub.selection_frequency.to_numpy()*100)
mat=np.array(groups).T
im=c.imshow(mat,cmap='Blues',vmin=0,vmax=100,aspect='auto',interpolation='nearest')
c.set_xticks(range(3),['0','0.83','2.67']);c.set_yticks(range(9),mom.index)
c.set_xlabel(r'Selected $\lambda$ values (mPa s)$^{-1}$');c.set_ylabel('Formulation')
for i in range(9):
    for j in range(3): c.text(j,i,'<0.1' if 0 < mat[i,j] < .05 else f'{mat[i,j]:.1f}',ha='center',va='center',fontsize=8,color='white' if mat[i,j]>50 else 'black')
cb=fig.colorbar(im,ax=c,pad=.025,shrink=.9);cb.set_label('Selection frequency (%)');cb.ax.tick_params(labelsize=9)
# RCEI uses the same selected groups as b, not individual-animal pairs.
for name in ('S2', 'S5', 'S3'):
    row = rcei.loc[name]
    color = C_BLUE if name == 'S2' else C_VERM if name == 'S3' else C_GREY
    d.plot(row['mean'], row['variance'], 's' if name == 'S3' else 'o', color=color, markersize=6)
    d.annotate(name, (row['mean'], row['variance']), xytext=(5, 5), textcoords='offset points', fontsize=9)
d.axvline(rcei.loc['S2','model_mean'], color='#777777', linestyle=':', linewidth=1.0, zorder=0)
d.axvline(rcei.loc['S2','control_mean'], color='#777777', linestyle='--', linewidth=1.0, zorder=0)
d.text(rcei.loc['S2','model_mean']+.025, .086, 'Model mean', color='#444444', fontsize=9, va='bottom')
d.text(rcei.loc['S2','control_mean']-.025, .086, 'Normal mean', color='#444444', fontsize=9, va='bottom', ha='right')
d.set(xlabel='Mean RCEI (higher favored in this model)', ylabel='Between-rat RCEI variance', xlim=(3.45, 5.05), ylim=(0, .105))
for ax,letter in zip([a,b,c,d],'abcd'):
    ax.text(-.19 if letter in ('a','d') else -.16,1.04,letter,transform=ax.transAxes,fontsize=12,fontweight='bold',va='bottom')
fig.text(.11,.101,'Liu 2014: 10 rats/group; viscosity at 150 per second; RCEI: red corpuscle electrophoresis index.',fontsize=8)
fig.text(.11,.079,'a: S2 and S3 show separate 95% confidence intervals; d: points are summaries without intervals.',fontsize=8)
fig.text(.11,.057,r'b: $-\mathrm{mean}-\lambda\times\mathrm{variance}$, viscosity only; ties at boundaries; break skips $\lambda>2.8$; $\infty$: variance only.',fontsize=8)
fig.text(.11,.035,'c: three selected weights; frequency in 50,000 normal-model samples; values rounded to 0.1%.',fontsize=8)
fig.text(.11,.013,'d: S2, S5 and S3 selected from b; model and normal lines show group means.',fontsize=8)
fig.savefig(out/'figure8.pdf');fig.savefig(out/'figure8.svg');fig.savefig(out/'figure8.png',dpi=300)
