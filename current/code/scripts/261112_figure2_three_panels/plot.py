"""Three-panel explanation; unchanged affine comparison and project style."""
from pathlib import Path
import json
import sys
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from data import load, export, OUT
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _figstyle import (apply_style, panel_label, finalize, C_BLACK, C_BLUE, C_VERM,
                       C_REPORT_GREY, C_REPORT_TEXT, FURUTACHI_FIG2_COLORS, PROJECT_REFERENCE_BOLD_PROFILE)

WIDTH, HEIGHT = 175, 150
COLORS = {'A': C_BLACK, 'low': C_BLUE, 'high': C_VERM}
MARKERS = {'A': 'D', 'low': 'o', 'high': 's'}
LABELS = ['Original A', 'A+B: smaller added variation', 'A+B: larger added variation']


def panel_a(ax, cases):
    for y, key in zip([2, 1, 0], cases):
        c = cases[key]
        ax.errorbar(c['mean'], y, xerr=np.sqrt(c['variance']), fmt=MARKERS[key],
                    color=COLORS[key], markersize=6, elinewidth=2.4)
        ax.text(1.12, y, f"{c['variance_ratio']:.2f}×", ha='center', va='center',
                transform=ax.get_yaxis_transform(), fontsize=10)
    ax.text(1.12, 2.5, 'Variance ratio\n(vs. A)', ha='center', va='bottom',
            transform=ax.get_yaxis_transform(), fontsize=9)
    ax.set(yticks=[2, 1, 0], yticklabels=LABELS, ylim=(-.5, 2.5),
           xlim=(.25, .8), xticks=np.arange(.3, .81, .1),
           xlabel='Final response (unitless)')
    ax.tick_params(axis='y', length=0, pad=8)
    ax.spines['left'].set_visible(False)


def panel_b(ax, ranges):
    for key in ['high', 'low']:
        rows = [r for r in ranges if r['case'] == key]
        x = np.array([r['f0'] for r in rows])
        lo = np.array([r['lower'] for r in rows]); hi = np.array([r['upper'] for r in rows])
        ls = '--' if key == 'high' else '-'
        fill = FURUTACHI_FIG2_COLORS['unexpected_band' if key == 'high' else 'expected_band']
        ax.fill_between(x, lo, hi, color=fill, linewidth=0)
        ax.plot(x, lo, color=COLORS[key], ls=ls, lw=2.4)
        ax.plot(x, hi, color=COLORS[key], ls=ls, lw=2.4)
    center = np.array([r['mean_delta'] for r in rows])
    ax.plot(x, center, color=C_BLACK, ls=':', lw=2.4)
    ax.axhline(0, color=C_REPORT_GREY, lw=1.2)
    ax.set(xlim=(x.min(), x.max()), ylim=(-.075, .48),
           xticks=[.25, .4, .55], yticks=[0, .2, .4],
           xlabel=r'Original response, $f_0$', ylabel=r'Added change, $\Delta=f_1-f_0$')
    ax.text(.98, .97, 'Uniform within each range', ha='right', va='top',
            transform=ax.transAxes, fontsize=9)
    ax.legend(handles=[Line2D([], [], color=C_BLACK, ls=':', lw=2.4,
                              label='Shared conditional mean')],
              loc='lower left', bbox_to_anchor=(-.02, -.01), handlelength=2.2,
              borderaxespad=0, fontsize=9)


def panel_c(ax, components):
    for offset, row in zip([-.19, .19], components):
        key = row['case']
        values = [row[n] for n in ['added_change_variance', 'covariance_term', 'variance_change']]
        x = np.arange(3)+offset
        ax.bar(x, values, width=.32, color=COLORS[key], edgecolor=C_BLACK if key == 'high' else COLORS[key],
               linewidth=1.2, hatch='///' if key == 'high' else None, alpha=.88)
        for i, (xx, v) in enumerate(zip(x, values)):
            if i == 1:
                continue
            ax.text(xx, v+(.07 if v>=0 else -.07), f'{v:+.2f}'.replace('-', '−'),
                    ha='center', va='bottom' if v>=0 else 'top', fontsize=9)
    ax.text(1, -1.07, '−1.00 each', ha='center', va='top', fontsize=9)
    ax.axhline(0, color=C_BLACK, lw=1.2)
    ax.set(xticks=[0,1,2], xticklabels=['Var(Δ)', r'$2\mathrm{Cov}(f_0,\Delta)$', 'Total\nchange'],
           ylim=(-1.33, 1.65), yticks=[-1,0,1], xlim=(-.6,2.6),
           ylabel=r'Variance change / $\mathrm{Var}(f_0)$')
    ax.text(.98, .98, 'Final ratio = 1 + total change', transform=ax.transAxes,
            ha='right', va='top', fontsize=9)


def draw():
    cases, ranges, components = load()
    hashes = export(cases, ranges, components)
    with mpl.rc_context():
        apply_style()
        p = PROJECT_REFERENCE_BOLD_PROFILE
        mpl.rcParams.update({'font.size':9, 'axes.labelsize':10, 'axes.titlesize':10,
            'xtick.labelsize':9, 'ytick.labelsize':9, 'legend.fontsize':9,
            'axes.linewidth':1.2, 'xtick.major.width':1.2, 'ytick.major.width':1.2,
            'svg.fonttype':'none', 'savefig.bbox':None})
        fig = plt.figure(figsize=(WIDTH/25.4, HEIGHT/25.4))
        axa = fig.add_axes([.36,.75,.48,.15])
        axb = fig.add_axes([.105,.22,.36,.35])
        axc = fig.add_axes([.62,.22,.35,.35])
        panel_a(axa,cases); panel_b(axb,ranges); panel_c(axc,components)
        for ax,letter,title in [(axa,'a','Mean ±1 SD'),
                               (axb,'b','Added change across conditions'),
                               (axc,'c','Components of variance change')]:
            panel_label(ax,letter,dx=-.13,dy=1.06)
            ax.texts[-1].set_fontsize(12)
            ax.set_title(title,loc='left',pad=15)
        # Left-align the first panel label with the lower row, independent of long row labels.
        for t in axa.texts:
            if t.get_text() == 'a':t.set_position((-.629, 1.06))
        fig.legend(handles=[Patch(facecolor=C_BLUE, label='Smaller added variation'),
                            Patch(facecolor=C_VERM, hatch='///', label='Larger added variation')],
                   loc='center', bbox_to_anchor=(.54,.655), ncol=2, handlelength=1.7,
                   columnspacing=2.2, fontsize=9)
        positions=[ax.get_position().bounds for ax in [axa,axb,axc]]
        finalize(fig,r'$f_0$: original A; $f_1$: A+B. Original A dose fixed; same added B dose.',
            r'Hypothetical, unitless outputs. b: $f_0$ uniform; full conditional ranges, not confidence intervals.',height_in=.4)
        for ax,pos in zip([axa,axb,axc],positions):ax.set_position(pos)
        fig.texts[-1].set_fontsize(9);fig.texts[-1].set_color(C_REPORT_TEXT)
        fig.texts[-1].set_position((.02,.025))
        fig.canvas.draw()
        for ext in ['png','pdf','svg']:
            fig.savefig(OUT/f'figure2.{ext}',bbox_inches=None)
        fig.savefig(OUT/'verification/figure2_150dpi.png',dpi=150,bbox_inches=None)
        settings=dict(size_mm=[WIDTH,HEIGHT],fonts_pt=dict(axis=10,tick=9,panel=12),
                      strokes_pt=dict(axis=1.2,data=2.4), colors=COLORS,
                      inputs=hashes,model='original affine model; all three cases',
                      conditional_range_rows=len(ranges), biological_sample_size=None)
        (OUT/'settings.json').write_text(json.dumps(settings,indent=2)+'\n')
        plt.close(fig)

if __name__=='__main__':draw()
