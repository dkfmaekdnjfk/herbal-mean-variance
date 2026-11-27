"""Merged Figure 5 (question 3): selection by λ in the model (a-b) and in Compound Xueshuantong (c-f).

a  261124 Figure 4f  selection.score_curves
b  261124 Figure 4g  selection.choices (solid fills of the manuscript version)
c-f  former Figure 7a-d  cxc_panels.draw
Saved moment and interval tables are read as they are; nothing is recomputed.
"""
import math

import matplotlib.pyplot as plt

import common
from common import HERE, ROOT, WIDTH_MM, SMALL, BODY, MODEL_RC, box, heading, footer, record, sha

model = common.model_modules()
model_data, selection = model.data, model.selection
import cxc_panels  # noqa: E402
from _figstyle import C_VERM  # noqa: E402

selection.OUT = HERE / 'tables'      # score_curves.csv and choice_display.csv are written here, not to 261124
FOOT_MM = 23.5
BOUNDS = {'f': [20, FOOT_MM + 11.5, 66, 44]}
BOUNDS['c'] = [20, BOUNDS['f'][1] + 44 + 18.5, 66, 44]
C_TOP = BOUNDS['c'][1] + 44
BOUNDS['d'] = [106, C_TOP - 14, 57.2, 11]
BOUNDS['d_limit'] = [166.5, C_TOP - 14, 3.7, 11]
BOUNDS['e'] = [106, BOUNDS['f'][1], 68, 70]
TOP_Y = C_TOP + 19.5
BOUNDS['a'] = [20, TOP_Y, 73, 28]
BOUNDS['b'] = [124, TOP_Y, 54, 28]
HEAD_Y = TOP_Y + 28 + 7.5
HEIGHT_MM = HEAD_Y + 11.4


def score_panel(ax, data):
    switch = selection.score_curves(ax, data)
    ax.set_title('')
    for item in ax.texts:
        if item.get_text() == 'Bold:\npreferred':
            item.set(text='Bold: preferred', position=(.02, .03))
        item.set_fontsize(SMALL)
    return switch


def choice_panel(ax, data):
    selection.choices(ax, data)
    ax.set_title('')
    ax.set(ylim=(7.5, -.5))
    for item in list(ax.texts):
        if item.get_text() in ('g →', 'At each λ, select the highest score'):
            item.remove()
        else:
            item.set_fontsize(SMALL)
    for patch in ax.patches:          # same change as merged_layout.apply: hatch to solid vermilion
        if patch.get_hatch():
            patch.set(hatch=None, facecolor=C_VERM, edgecolor='none')
    return [dict(gid=p.get_gid(), lo=float(p.get_x()), hi=float(p.get_x() + p.get_width())) for p in ax.patches]


def relabel(viscosity, rcei):
    """Label offsets set for 56 mm-tall axes collide at 44 mm; move the labels only, not the points."""
    moved = {'S1': (-28, -5), 'S4': (5, 2), 'S3': (17, -4)}
    for item in viscosity.texts:
        if item.get_text() in moved:
            item.set_position(moved[item.get_text()])
    for item in rcei.texts:
        if item.get_text() in ('Model mean', 'Normal mean'):
            item.set_y(.095)


def main():
    kept = common.model_sources()
    data = model_data.load()
    selection.OUT.mkdir(exist_ok=True)
    fig = common.start(HEIGHT_MM)
    with plt.rc_context(MODEL_RC):
        axes = {k: box(fig, *v) for k, v in BOUNDS.items()}
        switch = score_panel(axes['a'], data)
        bands = choice_panel(axes['b'], data)
        key = selection.legend(fig, (HEAD_Y + 8.3) / HEIGHT_MM, horizontal=True)
        key.set_bbox_to_anchor((.53, (HEAD_Y + 8.3) / HEIGHT_MM))
        fig.text(60 / WIDTH_MM, (HEAD_Y + 8.3) / HEIGHT_MM, 'a–b:', fontsize=SMALL, ha='right', va='center')
        d = BOUNDS['d']
        cxc = cxc_panels.draw(fig, axes['c'], axes['d'], axes['d_limit'], axes['e'], axes['f'],
                              break_xy=((d[0] + d[2] + 1.65) / WIDTH_MM, d[1] / HEIGHT_MM))
    relabel(axes['c'], axes['f'])
    for ax in (axes['a'], axes['b'], axes['c'], axes['e'], axes['f']):
        ax.xaxis.label.set_fontsize(BODY)
        ax.yaxis.label.set_fontsize(BODY)
    heading(fig, 5, HEAD_Y, 'a', 'Selection switches')
    heading(fig, 91, HEAD_Y, 'b', 'Preferred prescription')
    heading(fig, 5, C_TOP + 3, 'c')
    heading(fig, 91, C_TOP + 3, 'd', 'Selected formulation')
    heading(fig, 91, BOUNDS['e'][1] + 70 + 3, 'e')
    heading(fig, 5, BOUNDS['f'][1] + 44 + 3, 'f')
    footer(fig, [
        'a–b: hypothetical model; A dose = B dose = 1; higher $f$ is beneficial; 32,768 QMC points. '
        'a: Δmean − λΔvariance over A.',
        'b: highest-score prescription at each λ; dot = switch in a; black ticks = equal-score λ. '
        'c–f: Liu 2014; 10 rats/group.',
        'Viscosity at 150 per second; RCEI: red corpuscle electrophoresis index. '
        'c: S2 and S3 with separate 95% confidence intervals.',
        'd: −mean − λ × variance, viscosity only; ties at boundaries; break skips λ > 2.8; '
        r'$\infty$: variance only.',
        'e: selection frequency in 50,000 normal-model samples at three λ values; values rounded to 0.1%.',
        'f: S2, S5 and S3 selected from d; points are summaries without intervals; lines show model and normal '
        'group means.'])
    assert kept == common.model_sources()
    colorbar = cxc.pop('colorbar_axes')
    bounds = {k: v for k, v in BOUNDS.items()}
    height = HEIGHT_MM
    for name, ax in (('e', axes['e']), ('e_colorbar', colorbar)):
        p = ax.get_position()
        bounds[name] = [p.x0 * WIDTH_MM, p.y0 * height, p.width * WIDTH_MM, p.height * height]
    cxc['intervals'] = [[s, lo, 'inf' if math.isinf(hi) else hi] for s, lo, hi in cxc['intervals']]
    size = record(fig, 'figure_5', dict(
        axes_mm=bounds, switch_lambda=switch, choice_bands=bands, compound_xueshuantong=cxc,
        inputs={str(p.relative_to(ROOT)): sha(p) for p in cxc_panels.INPUTS},
        preserved_model_sources=kept))
    plt.close(fig)
    print('figure_5', size)


if __name__ == '__main__':
    main()
