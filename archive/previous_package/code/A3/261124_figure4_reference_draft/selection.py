"""Scores and exact winning intervals from the original saved moment tables."""
import csv
import numpy as np
from matplotlib.patches import Rectangle, Patch
from data import OUT, curve, numeric, intervals
from _figstyle import C_BLUE, C_VERM, C_GREY, FURUTACHI_FIG2_COLORS

COLORS = {'A': C_GREY, 'effect': C_VERM, 'regulator': C_BLUE}
NAMES = {'A': 'A only', 'effect': 'A + effect', 'regulator': 'A + regulating'}


def score_curves(ax, data):
    lam = np.linspace(0, 120, 601)
    rows, source = [], {}
    baseline = next(r for r in curve(data,.25,candidate='A') if numeric(r,'q') == .05)
    ma, va = numeric(baseline,'mean'), numeric(baseline,'var')
    for candidate in COLORS:
        r = next(r for r in curve(data, .25, candidate=candidate) if numeric(r, 'q') == .05)
        source[candidate] = r
        score = (numeric(r, 'mean')-ma) - lam * (numeric(r, 'var')-va)
        ax.plot(lam, score, color=COLORS[candidate], lw=1.6, zorder=2,
                gid=f'score-{candidate}')
        rows.extend(dict(candidate=candidate, source_row=r['source_row'],
                         lambda_value=float(x), score=float(y)) for x, y in zip(lam, score))
    for interval in intervals(data, .25, .05, .8):
        lo, hi = numeric(interval, 'lambda_lo'), min(120., numeric(interval, 'lambda_hi'))
        r = source[interval['winner']]
        ax.plot([lo, hi], [(numeric(r,'mean')-ma)-x*(numeric(r,'var')-va) for x in (lo,hi)],
                lw=3.6, color=COLORS[interval['winner']], solid_capstyle='butt', zorder=4)
    switch = numeric(intervals(data, .25, .05, .8)[0], 'lambda_hi')
    y = numeric(source['effect'],'mean')-ma-switch*(numeric(source['effect'],'var')-va)
    ax.plot(switch, y, 'o', ms=5, color='black', zorder=5)
    ax.axvline(switch, lw=1.1, ls=':', color='.4')
    ax.text(65, .091, 'Effect → regulating', ha='center', va='top', fontsize=9)
    ax.annotate('', (switch, y + .004), (62, .080),
                arrowprops=dict(arrowstyle='->', lw=1.2, color='black'))
    ax.text(switch + 3, -.013, f'λ = {switch:.1f}', fontsize=9)
    ax.text(.03,.025,'Bold:\npreferred',transform=ax.transAxes,fontsize=8)
    ax.set(xlim=(0, 120), ylim=(-.025, .10), xticks=[0, 40, 80, 120],
           yticks=[0,.05,.1], xlabel='Variance weight λ', ylabel='Score gain over A')
    ax.set_title('Selection switches', pad=18)
    ax.text(.5, 1.04, r'$\alpha=0.25,\ \sigma_{c,B}=0.05,\ \beta_{max}=0.8$',
            transform=ax.transAxes, ha='center', fontsize=8)
    with (OUT / 'score_curves.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    return switch


def choices(ax, data):
    ax.set(xscale='log', xlim=(1, 3000), ylim=(7.7, -.7),
           yticks=[], xticks=[1, 10, 100, 1000], xlabel='Variance weight λ → (log scale)')
    ax.set_xticklabels(['1', '10', '100', '1,000'])
    ax.spines['left'].set_visible(False)
    rows, row_index = [], 0
    # Fixed columns replace pipe-delimited strings; every original row is retained.
    for x, label in [(-.47, 'α'), (-.29, r'$\sigma_{c,B}$'), (-.10, r'$\beta_{max}$')]:
        ax.text(x, 1.09, label, transform=ax.transAxes, ha='center', fontsize=9)
    for alpha in (.25, .5):
        for q in (.05, .28):
            for beta in (0., .8):
                for x, val in [(-.47, alpha), (-.29, q), (-.10, beta)]:
                    ax.text(x, row_index, f'{val:g}', transform=ax.get_yaxis_transform(),
                            ha='center', va='center', fontsize=9, clip_on=False,
                            fontweight='bold' if row_index==1 else 'normal')
                for r in intervals(data, alpha, q, beta):
                    lo, hi = max(1., numeric(r, 'lambda_lo')), min(3000., numeric(r, 'lambda_hi'))
                    name = r['winner']
                    color = FURUTACHI_FIG2_COLORS['unexpected_band'] if name == 'effect' else COLORS[name]
                    ax.add_patch(Rectangle((lo, row_index - .34), hi - lo, .68,
                                          facecolor=color, edgecolor=C_VERM if name == 'effect' else 'none',
                                          hatch='///' if name == 'effect' else None, lw=0,
                                          gid=f'choice-{row_index}-{r["source_row"]}'))
                    if lo > 1:
                        ax.plot([lo, lo], [row_index - .34, row_index + .34], color='black', lw=1.1)
                    rows.append(dict(row=row_index, alpha=alpha, q=q, beta_max=beta,
                                     winner=name, source_row=r['source_row'], lo=lo, hi=hi))
                row_index += 1
    ax.text(-.64,1,'g →',transform=ax.get_yaxis_transform(),ha='right',va='center',fontsize=9)
    switch=numeric(intervals(data,.25,.05,.8)[0],'lambda_hi')
    ax.plot([switch],[1],marker='o',ms=4.5,color='black',ls='',zorder=6)
    for y in (1.5, 3.5, 5.5):
        ax.axhline(y, color='.8', lw=1.1)
    ax.set_title('Preferred prescription', pad=24)
    ax.annotate('At each λ, select the highest score', (.5,1), xycoords='axes fraction',
                xytext=(0,10), textcoords='offset points', ha='center', fontsize=8)
    with (OUT / 'choice_display.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


def legend(fig, y, horizontal=False):
    handles = [Patch(facecolor=COLORS[k], label=NAMES[k]) for k in COLORS]
    if horizontal:
        return fig.legend(handles=handles,loc='center',bbox_to_anchor=(.51,y),ncol=3,
                          handlelength=1.,columnspacing=1.,handletextpad=.4,fontsize=9)
    fig.legend(handles=handles, loc='upper left', bbox_to_anchor=(.075, y), ncol=1,
               handlelength=1.0, handletextpad=.4, labelspacing=.4,
               borderaxespad=0, fontsize=9)


def render_detail(data):
    """Clean selection reading view at the same physical text sizes, using the same data."""
    import matplotlib.pyplot as plt
    from matplotlib.text import Text
    from _figstyle import panel_label
    fig=plt.figure(figsize=(183/25.4,95/25.4))
    left=fig.add_axes([15/183,24/95,55/183,45/95])
    right=fig.add_axes([115/183,24/95,63/183,45/95])
    score_curves(left,data);choices(right,data)
    panel_label(left,'g',dx=-11/55,dy=1.18)
    panel_label(right,'h',dx=-39/63,dy=1.18)
    legend(fig,89/95,horizontal=True)
    fig.text(.025,.035,'Same fixed A dose and B dose; g: bold = preferred; h: colours identify the highest-score prescription.',fontsize=8)
    fig.canvas.draw();renderer=fig.canvas.get_renderer();w,h=fig.canvas.get_width_height()
    outside=[]
    for t in fig.findobj(Text):
        if t.get_visible() and t.get_text().strip():
            b=t.get_window_extent(renderer)
            if b.x0<0 or b.y0<0 or b.x1>w or b.y1>h:outside.append(t.get_text())
    assert not outside,outside
    fig.savefig(OUT/'figure4_selection.png',dpi=200,bbox_inches=None)
    plt.close(fig)
