"""Compound Xueshuantong panels of the former Figure 7, as a function drawing into given axes.

Copied from ../261029_cxc_figure8_rcei/figure.py (cp, then edited). Unchanged: the input tables,
row filters, assertions, coordinates, colours, markers, intervals and the selection-frequency matrix.
Changed: the three selected formulations use green, purple and orange (S5 is also drawn at the selected
marker size in the viscosity panel), the frequency map is grey, axes come from the caller, panel letters and the footer are written by figure5.py,
heat-map cell text is 9 pt (was 8 pt) to match the in-panel text role, λ in the two axis labels is upright
as in panels a-b (was mathtext italic), nothing is saved here.
"""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'code/scripts'))
from _figstyle import C_GREEN, C_PURPLE, C_ORANGE, C_GREY

# Selected formulations. The source script used C_BLUE (S2), C_GREY (S5), C_VERM (S3); in the merged figure
# those three colours already mean A + regulating, A only and A + effect in panels a-b.
SELECTED = {'S2': C_GREEN, 'S5': C_PURPLE, 'S3': C_ORANGE}

source = ROOT / 'results/final/261025_cxc_mean_variance'
INPUTS = [source / name for name in ('moments.csv', 'selection_intervals.csv', 'selection_uncertainty.csv')]


def draw(fig, a, b, b_limit, c, d, break_xy):
    """a: viscosity mean-variance; b, b_limit: selected formulation by λ; c: selection frequency; d: RCEI.
    break_xy = (x, y) figure fraction of the axis-break marks between b and b_limit."""
    mom = pd.read_csv(source / 'moments.csv').query("outcome == 'WBV150'").set_index('sample')
    intervals = pd.read_csv(source / 'selection_intervals.csv').query("outcome == 'WBV150' and rule == 'directional'")
    unc = pd.read_csv(source / 'selection_uncertainty.csv').query("outcome == 'WBV150' and rule == 'directional'")
    rcei = pd.read_csv(source / 'moments.csv').query("outcome == 'RCEI'").set_index('sample')
    assert list(rcei.index) == [f'S{i}' for i in range(1, 10)]
    assert list(mom.index) == [f'S{i}' for i in range(1, 10)]
    assert list(intervals['sample']) == ['S2','S5','S3']
    for name,row in mom.iterrows():
        color = SELECTED.get(name, C_GREY)
        if name in ('S2', 'S3'):
            a.errorbar(row['mean'], row['variance'], xerr=[[row['mean']-row.mean_low],[row.mean_high-row['mean']]],
                       yerr=[[row.variance-row.variance_low],[row.variance_high-row.variance]],
                       fmt='none', ecolor=color, elinewidth=1, capsize=2, zorder=1)
        a.plot(row['mean'], row['variance'], 'o' if name!='S3' else 's', color=color, markersize=6 if name in SELECTED else 4)
        offset = {'S1':(-28,0), 'S4':(5,-7), 'S6':(5,8), 'S8':(-20,-13), 'S5':(-24,0), 'S3':(9,5)}.get(name,(4,4))
        a.annotate(name,(row['mean'],row['variance']),xytext=offset,textcoords='offset points',fontsize=9,
                   arrowprops={'arrowstyle':'-', 'color':C_GREY, 'lw':0.8} if name in ('S1','S5','S8') else None)
    a.set(xlabel='Mean blood viscosity (mPa s)\n(lower favored in this model)', ylabel='Between-rat variance (mPa s)²', xlim=(4.63,5.47), ylim=(-.01,.32))
    for row in intervals.itertuples():
        lo=row.lambda_low; hi=min(row.lambda_high,2.8)
        color=SELECTED[row.sample]
        b.barh(0,hi-lo,left=lo,height=.7,color=color,edgecolor='white',linewidth=.8)
        b.text((lo+hi)/2,0,row.sample,ha='center',va='center',color='black' if row.sample in ('S3', 'S5') else 'white',fontsize=9)
    b.set(xlim=(0,2.8),ylim=(-.4,.4),xlabel='Variance weight λ (mPa s)$^{-1}$')
    b.set_yticks([]); b.spines['left'].set_visible(False)
    b.set_xticks([0,.327332242226,1.33333333333,2.8],['0','0.33','1.33','2.8'])
    b_limit.barh(0, 1, height=.7, color=SELECTED['S3'], edgecolor='white', linewidth=.8)
    b_limit.set(xlim=(0, 1), ylim=(-.4, .4))
    b_limit.set_yticks([])
    b_limit.set_xticks([.5], [r'$\infty$'])
    b_limit.tick_params(axis='x', length=0)
    for spine in ('left', 'right', 'top'):
        b_limit.spines[spine].set_visible(False)
    bx, by = break_xy
    for x in (bx - .003, bx + .003):
        fig.lines.append(plt.Line2D([x-.002, x+.002], [by - .003, by + .003],
                                   transform=fig.transFigure, color='black', lw=1.2))
    vals=[0,.83033278778,2.66666666667]; groups=[]
    for v in vals:
        sub=unc[np.isclose(unc.lambda_value,v)].set_index('sample').loc[mom.index]
        assert len(sub)==9 and abs(sub.selection_frequency.sum()-1)<1e-6
        groups.append(sub.selection_frequency.to_numpy()*100)
    mat=np.array(groups).T
    im=c.imshow(mat,cmap='Greys',vmin=0,vmax=100,aspect='auto',interpolation='nearest')
    c.set_xticks(range(3),['0','0.83','2.67']);c.set_yticks(range(9),mom.index)
    c.set_xlabel('Selected λ values (mPa s)$^{-1}$');c.set_ylabel('Formulation')
    for i in range(9):
        for j in range(3): c.text(j,i,'<0.1' if 0 < mat[i,j] < .05 else f'{mat[i,j]:.1f}',ha='center',va='center',fontsize=9,color='white' if mat[i,j]>60 else 'black')
    cb=fig.colorbar(im,ax=c,pad=.025,shrink=.9);cb.set_label('Selection frequency (%)');cb.ax.tick_params(labelsize=9)
    # RCEI uses the same selected groups as b, not individual-animal pairs.
    for name in ('S2', 'S5', 'S3'):
        row = rcei.loc[name]
        color = SELECTED[name]
        d.plot(row['mean'], row['variance'], 's' if name == 'S3' else 'o', color=color, markersize=6)
        d.annotate(name, (row['mean'], row['variance']), xytext=(5, 5), textcoords='offset points', fontsize=9)
    d.axvline(rcei.loc['S2','model_mean'], color='#777777', linestyle=':', linewidth=1.0, zorder=0)
    d.axvline(rcei.loc['S2','control_mean'], color='#777777', linestyle='--', linewidth=1.0, zorder=0)
    d.text(rcei.loc['S2','model_mean']+.025, .086, 'Model mean', color='#444444', fontsize=9, va='bottom')
    d.text(rcei.loc['S2','control_mean']-.025, .086, 'Normal mean', color='#444444', fontsize=9, va='bottom', ha='right')
    d.set(xlabel='Mean RCEI (higher favored in this model)', ylabel='Between-rat RCEI variance', xlim=(3.45, 5.05), ylim=(0, .105))
    return dict(viscosity=mom[['mean', 'variance']].round(12).to_dict('index'),
                rcei={k: rcei.loc[k, ['mean', 'variance']].round(12).to_dict() for k in ('S2', 'S5', 'S3')},
                intervals=[[r.sample, float(r.lambda_low), float(r.lambda_high)] for r in intervals.itertuples()],
                selection_frequency_percent=mat.round(6).tolist(), colorbar_axes=cb.ax)
