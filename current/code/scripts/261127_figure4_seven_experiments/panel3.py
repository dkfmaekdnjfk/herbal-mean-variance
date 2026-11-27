"""Scatter panel for the three-column draft of Figure 4 (261127).

draw_experiment below is copied from 261126_figure56_revision/figure6.py (lines 218-316) and edited.
Unchanged: axes limits, ticks, shading, reference lines, points, marker layers, legend entries, box contents.
Changed (geometry only, all lengths now given in mm through the `g` dict):
- the title text is passed in (one or two lines), the letter sits on its first line;
- the legend row wraps at the right edge of its own column (`g['right']`), not at 0.495 / 0.995;
- the quadrant boxes are stacked vertically at the right of the axes instead of side by side;
- the three text lines above the boxes and the two below (pairs, outcomes, n, points, on axes) are not drawn here;
  the caller prints them once in a table (figure4_three_columns.info_table).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / '261126_figure56_revision'))
from figure6 import *  # noqa: F401,F403,E402  (same names as the source function)
from figure6 import rmo  # noqa: E402


def draw_experiment(fig, box, spec, rows, pair_set, colors, letter, left, bottom, title, geo):
    """geo: right = right edge of this panel's column (figure fraction), mm_x / mm_y = one mm as a figure fraction."""
    q_by_herb = {}
    cx, by, W, H = box
    ax = fig.add_axes(box)
    ax.set_facecolor(SURFACE)
    ax.set_yscale('log', base=2)
    xl, yl = rmo.panel_lims(rows)
    ax.set_xlim(xl)
    ax.set_ylim(yl)
    ax.add_patch(Rectangle((0, yl[0]), xl[1], 1 - yl[0], facecolor=SHADE, edgecolor='none', zorder=-2))
    ax.axhline(1, color=LINE_REF, lw=LW_REF, ls=DASH, zorder=0)
    ax.axvline(0, color=LINE_REF, lw=LW_REF, ls=DASH, zorder=0)
    yt = [t for t in rmo.Y_TICKS if yl[0] <= t <= yl[1]]
    ax.yaxis.set_major_locator(FixedLocator(yt))
    ax.yaxis.set_minor_locator(NullLocator())
    ax.set_yticklabels([rmo.tick_label(t) for t in yt])
    ax.set_xticks([t for t in MaxNLocator(nbins=5, steps=[1, 2, 2.5, 5, 10]).tick_values(*xl) if xl[0] <= t <= xl[1]])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:g}'.replace('-', '−')))
    style_axes(ax)
    if bottom:
        ax.set_xlabel('Mean shift toward normal\n÷ (normal − model)', fontsize=BODY, color=INK, labelpad=2)
    if left:
        ax.set_ylabel('Variance ratio, A+B / A', fontsize=BODY, color=INK, labelpad=2)
    # 제목·범례 (그림 위). 출처·비교 수는 캡션으로
    top = by + H
    mx, my = geo['mm_x'], geo['mm_y']
    tx0 = cx - 8.5 * mx
    fig.text(tx0, top + (14.5 + 4.2 * title.count('\n')) * my, letter, fontsize=LETTER, fontweight='bold', color=INK, va='bottom')
    fig.text(tx0 + 6.3 * mx, top + 14.5 * my, title, fontsize=BODY, color=INK, va='bottom', linespacing=1.2)
    q = {}
    for r in rows:
        q[quadrant(r)] = q.get(quadrant(r), 0) + 1
    entries = legend_entries(spec, colors)
    n_flag = sum(hollow(r, spec) for r in rows)
    if n_flag:
        if any(fill_state(r, spec) == 'bottom' for r in rows):
            entries += [(INK2, 'Low A dose', 'none'), (INK2, 'Mid A dose', 'bottom'), (INK2, 'High A dose', 'full')]
        else:
            entries += [(INK2, 'Low A dose', 'none'), (INK2, 'High A dose', 'full')]
    x1 = geo.get('legend_right', geo['right'])    # the legend wraps inside its own column
    _, leg_texts = draw_legend_row(fig, tx0, top + 7.4 * my, x1, entries)
    fig.canvas.draw()
    for t in leg_texts:
        assert t.get_window_extent(fig.canvas.get_renderer()).x1 / fig.bbox.width <= x1 + 0.002, t.get_text()
    # 점: 바탕색 고리, 위 → 아래로(작은 분산비가 위에 오게)
    for r in sorted(rows, key=lambda z: -z['y']):
        c = colors[r['B_added']]
        for kw in marker_layers(fill_state(r, spec), c):
            a = ax.plot([r['x']], [r['y']], marker='o', ms=MARKER_PT, color=c, ls='',
                        markeredgewidth=HOLLOW_EW, zorder=3, **kw)[0]
        assert (float(a.get_xdata()[0]), float(a.get_ydata()[0])) == (r['x'], r['y'])
        assert xl[0] < r['x'] < xl[1] and yl[0] < r['y'] < yl[1]
    # 네 칸의 비교 수: 그림 밖 오른쪽, 패널 a 열쇠와 같은 배치의 2×2 (점을 가리지 않게)
    # 네 칸 상자를 더한 본초마다 하나씩 나란히. 기존 Figure 6 의 G 짝 읽기(「황련을 더하면 이렇다」)를
    # 패널 단위로 대신한다. 11판: 상자 머리의 색 점을 빼고 상자 테두리를 그 본초 색으로, 빈 높이만큼 상자를 키움.
    BW, BH, GAP = 9.7 * mx, 8.6 * my, 0.8 * my    # stacked at the right of the axes; width 9.7 mm as in the source
    herbs = list(colors)
    gx0 = cx + W + 1.8 * mx
    assert gx0 + BW <= geo['right'] + 1e-9, (spec['id'], gx0 + BW)
    for j, h in enumerate(herbs):
        qh = {}
        for r in rows:
            if r['B_added'] == h:
                qh[quadrant(r)] = qh.get(quadrant(r), 0) + 1
        g = fig.add_axes([gx0, top - (j + 1) * BH - j * GAP, BW, BH])
        g.set_xlim(0, 2)
        g.set_ylim(0, 2)
        g.add_patch(Rectangle((1, 0), 1, 1, facecolor=SHADE, edgecolor='none', zorder=0))
        g.axhline(1, color=LINE_REF, lw=LW_REF, ls=DASH)
        g.axvline(1, color=LINE_REF, lw=LW_REF, ls=DASH)
        g.set_xticks([])
        g.set_yticks([])
        for sp in g.spines.values():
            sp.set_visible(True)
            sp.set_color(colors[h])
            sp.set_linewidth(BOX_EW)
        for key, (gx, gy) in {'up_left': (0.5, 1.5), 'up_right': (1.5, 1.5), 'down_left': (0.5, 0.5),
                              'down_right': (1.5, 0.5)}.items():
            g.text(gx, gy, str(qh.get(key, 0)), ha='center', va='center', fontsize=SMALL, color=INK)
        q_by_herb[h] = qh
    # 상자 위: 이 점들이 몇 개의 A 대 A+B 쌍과 몇 개의 지표에서 왔는가 (점은 독립이 아니다)
    ns = sorted({int(float(r[k])) for r in rows for k in ('nA', 'nAB')})
    # 15판: 그림에는 범례 관례대로 최솟값–최댓값, 어느 지표가 몇인지는 캡션(N_DETAIL)에
    n_txt = f'n = {ns[0]}' if len(ns) == 1 else f'n = {ns[0]}–{ns[-1]}'
    assert sum(sum(v.values()) for v in q_by_herb.values()) == len(rows)
    return ax, q, leg_texts, n_flag, n_txt, q_by_herb

