"""Figure 4 draft, three-column scatter grid (261127): model panels a-c + animal comparisons d-j in 3 + 3 + 1.

Copied from figure4.py of this folder (cp, then edited). Changes against that four-row draft:
- scatter panels in three columns and three rows; axes 36 x 30 mm instead of 42.09 x 35.07 mm;
- panels are drawn by panel3.draw_experiment (copy of figure6.draw_experiment with the geometry edits listed there):
  two-line titles, legend wrapped inside the column, quadrant boxes stacked at the right of the axes;
- pairs, outcomes, n per group, points and on-axes counts are printed once in a table beside panel j;
- new panel k (pooled_panel): all 303 comparisons of d-j on one pair of axes with the quadrant counts of section 3.2.2;
  it fills the two free cells beside panel j, so only the bottom row (j, k) carries the x-axis label;
- output name figure_4_three_columns (the four-row draft figure_4 is not overwritten).
Docstring of the four-row draft:
Figure 4 draft with seven animal experiments (261127): model panels a-c + animal comparisons d-j.

Copied from 261126b_merged_figures/figure4.py (cp, then edited). Changes only:
- the Shenqi pill split experiment (Li Shengzhi 2004 thesis, 40 comparisons) is added as panel j (shenqi.py);
- the scatter grid has four rows instead of three; panel i keeps its x-axis label because nothing is drawn under it;
- outputs go to obsidian/99_Assets/figures/manuscript_261127_seven_experiments/ and this folder.
The six existing sets are still checked row by row against the 261111 v15 plot table (263 rows).
Original docstring:
Merged Figure 4 (question 2): model panels a-c + six animal comparisons d-i.

a  261124 Figure 4a  mechanism.schematic(professor_notation=True), full width as in the manuscript version
b  261124 Figure 4d  alpha_continuum.plot with the saved alpha_continuum.csv, keys stacked as in inside_layout
c  261124 Figure 4e  merged_layout.merge_variance with the saved distribution_summary.csv, key by internal_e
d-i  261126 Figure 6b-g  figure6.draw_experiment, same axes size, points, colours and count boxes
Nothing is recomputed and nothing is written outside this folder and manuscript_261126b.
"""
import sys

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.text import Annotation

from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / '261126b_merged_figures'))
import common
common.OUT = common.ROOT / 'obsidian/99_Assets/figures/manuscript_261127_seven_experiments'
common.HERE = HERE          # text_bounds of this draft stay in this folder
from common import (ROOT, FIG6_DIR, WIDTH_MM, BODY, SMALL, MODEL_RC,
                    box, heading, footer, cached, record, sha)

model = common.model_modules()
model_data = model.data
sys.path.insert(0, str(FIG6_DIR))
import figure6  # noqa: E402  (imports 261111_cnki_fig6 data and run_main_overview)
from validation import compare_figure6_rows  # noqa: E402
from _figstyle import C_BLUE, C_GREY  # noqa: E402

rmo = figure6.rmo
sys.path.insert(0, str(HERE))
import shenqi  # noqa: E402
import panel3  # noqa: E402
shenqi.register(figure6, rmo)
ORDER = list(rmo.ORDER) + [shenqi.SPEC['id']]
LETTERS = 'defghij'
AX_W, AX_H = 36, 30                               # mm (four-row draft: 42.09 x 35.07)
COL_L = [15.5, 73, 132]                           # left edge of the axes in each column, mm
COL_R = [63, 122, 182]                            # right edge of each column (legend wrap, box column), mm
INFO_TABLE = False     # True prints pairs, outcomes, n and point counts beside panel j (same numbers as Table C1)
FOOT_MM = 10
ROW_PITCH = 59.5
BOTTOM_AXES = FOOT_MM + 17                        # two-line x-axis label under panel j
ROW_TOP = [BOTTOM_AXES + AX_H + ROW_PITCH * k for k in (2, 1, 0)]
TITLE2 = {'taoren_dahuang_yan2017': 'Taoren + Dahuang,\nrat blood stasis',
          'zhizibaipi_lilei2014': 'Zhizi Baipi decoction split,\nrat jaundice',
          'huangqi_gegen_liu2014_2017': 'Huangqi + Gegen,\ndiabetic rats',
          'jinquegen_shenxiao_nie2022': 'Jinquegen + Shenxiao\nTongluo, diabetic kidney',
          'danggui_honghua_jin2017_rat': 'Danggui + Honghua,\nrat blood stasis',
          'danggui_honghua_jin2017_mouse': 'Danggui + Honghua,\nmouse blood deficiency',
          shenqi.SPEC['id']: 'Shenqi pill split,\nrat osteoporosis'}
assert all(v.replace('\n', ' ') == figure6.TITLE[k] for k, v in TITLE2.items())   # same words, one line break added
MID_Y, MID_H = ROW_TOP[0] + 35.5, 38             # b and c: one row under the schematic
STRIP_Y, STRIP_H = MID_Y + MID_H + 10.5, 27    # a: the 170 mm schematic of the manuscript version
HEIGHT_MM = STRIP_Y + STRIP_H + 7.5
BOUNDS = {'a': [7, STRIP_Y, 170, STRIP_H], 'b': [20, MID_Y, 88, MID_H], 'c': [128, MID_Y, 50, MID_H]}


def schematic_panel(ax):
    """261124 Figure 4a as drawn for the manuscript, with the same four placement edits that
    typography.apply and compact_layout.apply made there."""
    model.mechanism.schematic(ax, professor_notation=True)
    for item in ax.texts:
        label = item.get_text()
        if label.startswith(r'$\beta(e_B)$:'):
            item.set_linespacing(.95)
        elif label in ('Regulating B:\nA absorption', 'or', 'Effect B:\ndirect target input'):
            item.set_y(item.get_position()[1] - .03)
            if label.startswith('Effect B'):
                item.set_x(.845)
        if isinstance(item, Annotation) and item.xy == (.75, .83):
            item.arrow_patch.set_connectionstyle('arc3,rad=0.28')


def trajectory_panel(ax, data, rows):
    """261124 Figure 4d with the curve labels and the two in-panel keys of the manuscript version."""
    model.alpha_continuum.plot(ax, data, rows=rows)
    for item in list(ax.texts):
        if item.get_text().startswith('α:'):
            item.remove()
    # Two keys stacked in the upper-left corner as in the manuscript version (inside_layout.internal_d),
    # with 9 pt rows so that both end above the curves at this 38 mm panel height.
    sigma = [Line2D([], [], marker='o', color=C_BLUE, mfc=face, ms=5, lw=2.4, ls=style,
                    label=rf'$\sigma_{{c,B}}={q:g}$') for q, face, style in ((.05, 'white', '--'), (.28, C_BLUE, '-'))]
    sigma[0].set_dashes([2, 1.7])
    frame = dict(fontsize=SMALL, labelspacing=.2, borderaxespad=0, frameon=True, facecolor='white',
                 edgecolor='none', framealpha=1)
    ax.add_artist(ax.legend(handles=sigma, loc='upper left', bbox_to_anchor=(.012, 1.0), handlelength=2.8,
                            handletextpad=.6, borderpad=.2, **frame))
    beta = [Line2D([], [], color=color, lw=2.4, label=rf'$\beta_{{max}}={value:g}$')
            for color, value in ((C_GREY, 0), (C_BLUE, .8))]
    ax.legend(handles=beta, loc='upper left', bbox_to_anchor=(.03, .775), handlelength=1.5, handletextpad=.6,
              borderpad=.15, **frame)
    for item in ax.texts:
        item.set_fontsize(SMALL)
    ax.set_ylabel(r'$\mathrm{Var}(f_{A{+}B})/\mathrm{Var}(f_A)$', fontsize=BODY)
    ax.set_xlabel('Mean model output', fontsize=BODY)


def contrast_panel(ax, summary):
    """261124 Figure 4e with the professor-notation stage labels and the in-panel key of the manuscript version."""
    drawn = model.merged_layout.merge_variance(ax, summary)
    model.inside_layout.internal_e(ax)
    ax.set_title('')
    for item in ax.texts:
        item.set_fontsize(SMALL)
    for label in ax.get_legend().get_texts():
        label.set_fontsize(SMALL)
    ax.set_yticks(ax.get_yticks(), labels=[r'$a_f+\varepsilon_f$', r'$f$'] * 2)
    ax.tick_params(axis='both', labelsize=SMALL)
    ax.set_xlabel('Variance change vs A (%)', fontsize=BODY)
    return drawn


def animal_panels(fig):
    """Body of figure6.main for panels b-g, relettered d-i, plus the Shenqi split experiment as panel j.
    The 263 rows of the six existing sets are checked against the saved table; the 40 new rows are written to
    this folder (tables/shenqi_rows.csv)."""
    cells, pairs = rmo.control_means()
    flags = {(f['set'], f['table'], f['endpoint'], f['group_A'], f['group_AB']): f for f in rmo.read(rmo.FLAGS)}
    flags = shenqi.Flags(flags)     # rounding/CV audit not run for the new set: flags unset, never drawn
    specs = {s['id']: s for s in figure6.SETS}
    specs[shenqi.SPEC['id']] = shenqi.SPEC
    all_rows, meta, pool = [], {}, []
    for i, sid in enumerate(ORDER):
        spec = specs[sid]
        rows, _, pair_set, _, _ = rmo.prepare(spec, cells, pairs, flags)
        used = [h for h in spec['herbs'] if any(r['B_added'] == h for r in rows)]
        colors = {h: figure6.SERIES[spec['herbs'].index(h)] for h in used}
        row, col = divmod(i, 3)
        frame = [COL_L[col] / WIDTH_MM, (ROW_TOP[row] - AX_H) / HEIGHT_MM, AX_W / WIDTH_MM, AX_H / HEIGHT_MM]
        geo = dict(right=COL_R[col] / WIDTH_MM, mm_x=1 / WIDTH_MM, mm_y=1 / HEIGHT_MM)
        shown, off = shenqi.display_rows(rows, rmo) if sid == shenqi.SPEC['id'] else (rows, [])
        ax, q, _, n_flag, n_txt, by_herb = panel3.draw_experiment(
            fig, frame, spec, shown, pair_set, colors, LETTERS[i], left=col == 0, bottom=i >= 6,
            title=TITLE2[sid], geo=geo)
        shenqi.mark_off_scale(ax, off, SMALL, offset=(7, 3), va='center')   # beside the triangles: 30 mm axes
        assert sum(q.values()) == len(rows)
        pool += rows
        meta[sid] = dict(panel=LETTERS[i], former_panel='bcdefg-'[i], points=len(rows), quadrants=q,
                         contrasts=len(pair_set), outcomes=len(spec['endpoints']), n_per_group=n_txt,
                         lower_dose_open=n_flag,
                         quadrants_by_herb={figure6.NAME[h]: v for h, v in by_herb.items()},
                         x_limits=list(ax.get_xlim()), y_limits=list(ax.get_ylim()))
        for r in rows:
            all_rows.append(dict(set=sid, panel='bcdefg-'[i], table=r['table'], endpoint=r['endpoint'],
                                 group_A=r['group_A'], group_AB=r['group_AB'], B_added=figure6.NAME[r['B_added']],
                                 x_mean_shift_over_gap=r['x'], variance_ratio=r['y'],
                                 quadrant=figure6.quadrant(r), A_dose=spec['A'][r['group_A']][0],
                                 A_dose_fill=figure6.fill_state(r, spec), nA=r['nA'], nAB=r['nAB'],
                                 colour=colors[r['B_added']]))
    assert len(all_rows) == 263 + 40
    compare_figure6_rows(all_rows[:263])      # every field of the six existing sets equals the 261111 v15 plot table
    shenqi.write_rows(all_rows[263:], HERE / 'tables')
    return meta, pool


K_BOX = 13.5                                      # mm; three-digit counts (panels d-j: 9.7 mm)
K_LEFT, K_W = COL_L[1], COL_R[2] - K_BOX - 1.8 - COL_L[1]   # panel k spans the second and third columns


def pooled_panel(fig, rows):
    """Panel k, new (no source panel): every comparison of d-j on one pair of axes in one colour, with the four
    quadrant counts that section 3.2.2 reports. Limits, ticks, shading, reference lines, marker and box styling
    are those of panel3.draw_experiment; the two serum-calcium comparisons are marked off scale as in panel j."""
    P = panel3
    mx, my = 1 / WIDTH_MM, 1 / HEIGHT_MM
    cx, by, W, H = K_LEFT * mx, BOTTOM_AXES * my, K_W * mx, AX_H * my
    shown, off = shenqi.display_rows(rows, rmo)
    ax = fig.add_axes([cx, by, W, H])
    ax.set_facecolor(P.SURFACE)
    ax.set_yscale('log', base=2)
    xl, yl = rmo.panel_lims(shown)
    ax.set_xlim(xl)
    ax.set_ylim(yl)
    ax.add_patch(P.Rectangle((0, yl[0]), xl[1], 1 - yl[0], facecolor=P.SHADE, edgecolor='none', zorder=-2))
    ax.axhline(1, color=P.LINE_REF, lw=P.LW_REF, ls=P.DASH, zorder=0)
    ax.axvline(0, color=P.LINE_REF, lw=P.LW_REF, ls=P.DASH, zorder=0)
    yt = [t for t in rmo.Y_TICKS if yl[0] <= t <= yl[1]]
    ax.yaxis.set_major_locator(P.FixedLocator(yt))
    ax.yaxis.set_minor_locator(P.NullLocator())
    ax.set_yticklabels([rmo.tick_label(t) for t in yt])
    ax.xaxis.set_major_formatter(P.FuncFormatter(lambda v, _: f'{v:g}'.replace('-', '−')))
    P.style_axes(ax)
    ax.set_xlabel('Mean shift toward normal\n÷ (normal − model)', fontsize=BODY, color=P.INK, labelpad=2)
    top, tx0 = by + H, cx - 8.5 * mx
    fig.text(tx0, top + 18.7 * my, 'k', fontsize=P.LETTER, fontweight='bold', color=P.INK, va='bottom')
    fig.text(tx0 + 6.3 * mx, top + 14.5 * my, f'All seven experiments,\n{len(rows)} points', fontsize=BODY,
             color=P.INK, va='bottom', linespacing=1.2)
    for r in sorted(shown, key=lambda z: -z['y']):
        for kw in P.marker_layers('full', P.INK2):
            ax.plot([r['x']], [r['y']], marker='o', ms=P.MARKER_PT, color=P.INK2, ls='',
                    markeredgewidth=P.HOLLOW_EW, zorder=3, **kw)
        assert xl[0] < r['x'] < xl[1] and yl[0] < r['y'] < yl[1]
    shenqi.mark_off_scale(ax, off, SMALL, offset=(7, 3), va='center')
    q = {}
    for r in rows:
        q[P.quadrant(r)] = q.get(P.quadrant(r), 0) + 1
    # Numbers of counts.py (seven experiments): 222 toward normal = 108 lower + 114 higher, 60 away (32 lower), 21 on axes.
    assert (q['up_right'], q['down_right'], q['up_left'] + q['down_left'], q['down_left'], q['line']) == (114, 108, 60, 32, 21), q
    g = fig.add_axes([cx + W + 1.8 * mx, top - 8.6 * my, K_BOX * mx, 8.6 * my])
    g.set_xlim(0, 2)
    g.set_ylim(0, 2)
    g.add_patch(P.Rectangle((1, 0), 1, 1, facecolor=P.SHADE, edgecolor='none', zorder=0))
    g.axhline(1, color=P.LINE_REF, lw=P.LW_REF, ls=P.DASH)
    g.axvline(1, color=P.LINE_REF, lw=P.LW_REF, ls=P.DASH)
    g.set_xticks([])
    g.set_yticks([])
    for sp in g.spines.values():
        sp.set_visible(True)
        sp.set_color(P.INK2)
        sp.set_linewidth(P.BOX_EW)
    for key, (gx, gy) in {'up_left': (.5, 1.5), 'up_right': (1.5, 1.5), 'down_left': (.5, .5), 'down_right': (1.5, .5)}.items():
        g.text(gx, gy, str(q[key]), ha='center', va='center', fontsize=SMALL, color=P.INK)
    return dict(panel='k', points=len(rows), quadrants=q, x_limits=list(xl), y_limits=list(yl))


def info_table(fig, meta):
    """Counts that the four-row draft printed beside each panel, once, in the two free cells beside panel j."""
    xs, y, step = [73, 88, 126, 152], ROW_TOP[2] + 3, 4.7
    for x, text in zip(xs, ['Panel', 'Pairs × outcomes', 'n per group', 'Points (on axes)']):
        fig.text(x / WIDTH_MM, y / HEIGHT_MM, text, fontsize=SMALL, va='center')
    for k, m in enumerate(meta.values(), 1):
        cells = [m['panel'], f"{m['contrasts']} × {m['outcomes']}", m['n_per_group'].replace('n = ', ''),
                 f"{m['points']} ({m['quadrants'].get('line', 0)})"]
        for j, (x, text) in enumerate(zip(xs, cells)):
            fig.text(x / WIDTH_MM, (y - k * step) / HEIGHT_MM, text, fontsize=SMALL, va='center',
                     fontweight='bold' if j == 0 else 'normal')


def main():
    kept = common.model_sources()
    data = model_data.load()
    fig = common.start(HEIGHT_MM)
    with plt.rc_context(MODEL_RC):
        axes = {k: box(fig, *v) for k, v in BOUNDS.items()}
        schematic_panel(axes['a'])
        paths = cached('alpha_continuum.csv', text_keys=('original_source_row',))
        trajectory_panel(axes['b'], data, paths)
        summary = cached('distribution_summary.csv', text_keys=('response', 'candidate'),
                         int_keys=('index', 'source_row', 'n_points', 'values_outside_whiskers'))
        bars = contrast_panel(axes['c'], summary)
    heading(fig, 4.6, STRIP_Y + STRIP_H + 2.5, 'a', 'Hypothetical multistage model')
    heading(fig, 4.6, MID_Y + MID_H + 3.5, 'b', 'Mean and variance as α varies')
    heading(fig, 112.5, MID_Y + MID_H + 3.5, 'c', 'Saturation contrast')
    meta, pool = animal_panels(fig)
    pooled = pooled_panel(fig, pool)
    if INFO_TABLE:
        info_table(fig, meta)
    # Two lines only: under the 150 mm height cap of the thesis page every footer line shrinks all nine panels.
    # Absorption mean and SD, the meaning of β_max and the on-axes rule are defined in the caption.
    footer(fig, [
        'a–c: hypothetical model; A dose = B dose = 1; higher $f$ is beneficial; 32,768 QMC points. '
        'c: change vs stage-matched A.',
        'd–j: point = one outcome of one A vs A+B pair; shaded = toward normal and ratio < 1; '
        'boxes = points per quadrant by herb. k: d–j combined.'])
    assert kept == common.model_sources()
    bounds = dict(BOUNDS)
    for sid, m in meta.items():
        i = LETTERS.index(m['panel'])
        bounds[m['panel']] = [COL_L[i % 3], ROW_TOP[i // 3] - AX_H, AX_W, AX_H]
    bounds['k'] = [K_LEFT, BOTTOM_AXES, K_W, AX_H]
    lines = {g: [float(v) for v in line.get_ydata()] for line in axes['b'].lines if (g := line.get_gid())}
    size = record(fig, 'figure_4_three_columns', dict(
        axes_mm=bounds, sets=meta, pooled=pooled, points=303, alpha_path_rows=len(paths),
        trajectory_gids=sorted(lines), bar_percent={b['response'] + f"-{b['alpha']:g}-{b['beta_max']:g}":
                                                    100 * (b['ratio'] - 1) for b in bars},
        scatter_axes_mm=[AX_W, AX_H], former_scatter_axes_mm=[round(.23 * 183, 3), round(.142 * 247, 3)],
        inputs={str(p.relative_to(ROOT)): sha(p) for p in (
            common.FIG4_OUT / 'alpha_continuum.csv', common.FIG4_OUT / 'distribution_summary.csv',
            ROOT / 'results/runs/2611/261111_cnki_fig6/main_v15/fig6_main_v15_plot_data.csv',
            ROOT / 'results/runs/2611/261111_cnki_cui_like/cnki_run/effects.csv')},
        preserved_model_sources=kept))
    plt.close(fig)
    print('figure_4_three_columns', size)


if __name__ == '__main__':
    main()
