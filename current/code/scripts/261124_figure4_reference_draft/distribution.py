"""Re-evaluate the existing QMC points; verify moments before plotting boxes."""
import csv
import importlib.util
import sys
import numpy as np
from data import ROOT, OUT, curve, numeric


def prepare(data):
    path = ROOT / 'code/scripts/261031_beta_ablation/shared.py'
    spec = importlib.util.spec_from_file_location('figure4_saved_analysis', path)
    shared = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(shared)
    points = shared.original.sobol(shared.POWER, shared.SEED)
    output, summary, boxes = {}, [], []
    settings = [('A', .25, .8), ('regulator', .25, 0.),
                ('regulator', .25, .8), ('regulator', .5, 0.), ('regulator', .5, .8)]
    evaluated = {}
    for i, (candidate, alpha, beta) in enumerate(settings):
        evaluated[i] = shared.model.evaluate(points, shared.config(alpha, 1., .28, beta), candidate)
    for response, field in [('K3', 'f'), ('input', 'signal')]:
      for i, (candidate, alpha, beta) in enumerate(settings):
        values = evaluated[i][field]
        source = next(r for r in curve(data, alpha, beta, response, candidate)
                      if numeric(r, 'q') == .28)
        mean, var = float(values.mean()), float(values.var())
        assert abs(mean - numeric(source, 'mean')) < 1e-13
        assert abs(var - numeric(source, 'var')) < 1e-13
        q1, median, q3 = np.quantile(values, [.25, .5, .75], method='linear')
        width = q3 - q1
        low = values[values >= q1 - 1.5 * width].min()
        high = values[values <= q3 + 1.5 * width].max()
        boxes.append(dict(label=f'{response}-{i}', q1=q1, med=median, q3=q3,
                          whislo=low, whishi=high, mean=mean,
                          fliers=values[(values < low) | (values > high)]))
        summary.append(dict(response=response, index=i, candidate=candidate, alpha=alpha,
                            beta_max=beta, q=.28, mean=mean, var=var,
                            ratio=numeric(source, 'ratio'), q1=q1, median=median,
                            q3=q3, whisker_low=low, whisker_high=high,
                            source_row=source['source_row'], n_points=len(values),
                            values_outside_whiskers=int(np.sum((values < low) | (values > high)))))
        output[f'{response}-{i}'] = values
    np.savez_compressed(OUT / 'model_outputs.npz', **output)
    with (OUT / 'distribution_summary.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0])); w.writeheader(); w.writerows(summary)
    return boxes, summary


def plot(ax, boxes, summary, response):
    from _figstyle import C_BLUE, C_GREY
    selected = [b for b in boxes if b['label'].startswith(response)]
    stats = [r for r in summary if r['response'] == response]
    colors = [C_GREY, C_GREY, C_BLUE, C_GREY, C_BLUE]
    positions = [0, 1.35, 2.35, 3.85, 4.85]
    bp = ax.bxp(selected, positions=positions, widths=.65, showfliers=True,
                showmeans=True, patch_artist=True,
                boxprops=dict(linewidth=1.6), whiskerprops=dict(linewidth=1.4),
                capprops=dict(linewidth=1.4), medianprops=dict(color='white', linewidth=1.4),
                meanprops=dict(marker='D', markersize=3.8, markerfacecolor='white', markeredgecolor='black'),
                flierprops=dict(marker='.',markersize=1.2,markerfacecolor='.4',markeredgecolor='none'))
    for p, color in zip(bp['boxes'], colors):
        p.set_facecolor(color); p.set_edgecolor(color); p.set_alpha(.85)
    for x, row in zip(positions, stats):
        ax.text(x, .99, f"{row['ratio']:.2f}", transform=ax.get_xaxis_transform(),
                ha='center', va='top', fontsize=9)
    ax.set(xlim=(-.55, 5.4), xticks=positions,
           xticklabels=['A', '0', '0.8', '0', '0.8'])
    for x, alpha in [(1.85,.25),(4.35,.5)]:
        ax.text(x,-.28,rf'$\alpha={alpha:g}$',transform=ax.get_xaxis_transform(),
                ha='center',fontsize=8)
    if response == 'K3':
        ax.set(ylim=(.035,.47),yticks=[.1,.3],ylabel='Output F')
        ax.set_title('After saturation',pad=15)
    else:
        ax.set(ylim=(.1,2.8),yticks=[.5,1.5,2.5],ylabel='Input G')
        ax.set_title('Before saturation',pad=15)
    ax.text(1.01,-.09,r'$\beta_{max}$',transform=ax.transAxes,fontsize=8,ha='left')


def variance_change(ax, summary, response):
    """Signed distance from A directly encodes the variance change."""
    from matplotlib.patches import Patch
    from _figstyle import C_BLUE, C_GREY
    rows=[r for r in summary if r['response']==response and r['candidate']=='regulator']
    for y,row in zip([1.85,1.4,.65,.2],rows):
        value=100*(row['ratio']-1)
        color=C_GREY if row['beta_max']==0 else C_BLUE
        ax.barh(y,value,height=.32,color=color,zorder=3,
                gid=f"variance-change-{response}-{row['index']}")
    ax.plot([0,0],[-.12,2.12],color='black',lw=1.2,zorder=2)
    ax.spines['left'].set_visible(False)
    ax.tick_params(axis='y',length=0)
    ax.set(xlim=(-20,45),ylim=(-.12,2.9),xticks=[-20,0,20,40],
           yticks=[1.625,.425],yticklabels=['α = 0.25','α = 0.5'],
           xlabel='Variance change vs A (%)')
    ax.set_title(('After saturation: F' if response=='K3' else 'Before saturation: G'),pad=18)
    ax.text(.5,1.04,'B component SD = 0.28',transform=ax.transAxes,ha='center',fontsize=8)
    handles=[Patch(facecolor=c,label=rf'$\beta_{{max}}={v:g}$') for c,v in [(C_GREY,0),(C_BLUE,.8)]]
    ax.legend(handles=handles,loc='upper center',bbox_to_anchor=(.5,1.02),
              ncol=2,fontsize=9,handlelength=.8,columnspacing=.7,handletextpad=.3,borderpad=.1)
