"""원고 Figure 6 규격(261031_cui_target_regions/run_figure.py)으로 CNKI 새 후보의 A 대 A+B 비교를 그린다(261111b).

261031_cui_target_regions/run_figure.py 를 cp 한 뒤 바꾼 것만:
- 자료: data.SETS(논문·실험별). 기호는 A군마다(본초 = 색·모양, 용량 낮음 = 빈, 높음 = 채움; 셋째 용량은 아래 반 채움).
- 쪽: 한 쪽 = Cui 와 같은 183×230 mm, 지표 패널 7개(a–g) + h 패널 자리. 지표가 7개를 넘으면 같은 쪽을 더 만든다(261111b 사용자 결정).
- 세로축: 기본 RATIO_LIMS(.045, 22). 이 밖의 점이 있는 논문만 그 논문 전체 패널의 범위를 넓힌다. 눈금(1/16…16)은 같다(261111b 사용자 결정).
- 가로축: 지표마다 0 과 모든 점을 포함하는 범위(Cui 와 같은 「Endpoint-specific x scales」, Cui 는 손으로 정했다).
- 회색 영역 방향: 같은 표의 정상군−모델군 방향(data.py). 문구도 그에 맞춘다.
- h 패널: 두 번 이상 비교된 A+B 군(Cui 는 모두 두 번이라 「twice」).
그대로: 크기·글씨·기호 크기·선 굵기·색 토큰·회색 영역 색·점선·place_labels(점 이름표 자리 찾기, 자료 위치 불변).
실행: /tmp/cui_figure_overview_env/bin/python code/scripts/261111_cnki_fig6/run_figure.py
"""
import hashlib
import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.ticker import FixedLocator, NullLocator, MaxNLocator

from data import ROOT, SOURCE, OUT, SETS, NO_UNIT, load_set, mixture_key, baseline_key, write_csv
sys.path.insert(0, str(ROOT / 'code/scripts'))
from _figstyle import (apply_style, panel_label, finalize, C_BLUE, C_VERM, C_GREEN, C_ORANGE, C_PURPLE, C_SKY,
                       C_BLACK, C_WHITE, C_REPORT_IDENTITY, C_REPORT_TEXT,
                       FURUTACHI_FIG2_COLORS)

HERB_SLOTS = [(C_BLUE, 'o'), (C_VERM, '^'), (C_GREEN, 's'), (C_ORANGE, 'D'), (C_PURPLE, 'p'), (C_SKY, 'h')]
BASE_STYLES = {}   # 쪽을 그리기 전에 set_styles 가 A군 이름 → (색, 모양, 채움색, fillstyle, 범례 이름) 으로 채운다
SIZE_MM = (183, 230)
RATIO_LIMS = (.045, 22)
PANELS_PER_PAGE = 7
MARKER_PT, MARKER_EDGE_PT = 4.3, 1.0
FONT_PT = dict(axis=10, title=10, tick=9, legend=9, tag=12,
               point_id=8, table=8.5, footer=8)
TARGET_FACE = FURUTACHI_FIG2_COLORS['selectivity_region']
TARGET_ALPHA = .8


def place_labels(fig, ax, texts, artists, targets):
    """Place annotation text in the nearest free rendered slot; never move data."""
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    marker_boxes = [artist.get_window_extent(renderer).expanded(1.3, 1.3) for artist in artists]
    anchors = ax.transData.transform(targets)
    directions = [(0, 1), (1, 1), (-1, 1), (1, 0), (-1, 0), (0, -1), (1, -1), (-1, -1)]
    occupied, checked = [], 0
    density = [sum(np.linalg.norm(anchor - box.get_points().mean(axis=0)) < 30
                   for box in marker_boxes) for anchor in anchors]
    for idx in sorted(range(len(texts)), key=lambda i: (-density[i], i)):
        text, anchor = texts[idx], anchors[idx]
        text.set_horizontalalignment('center')
        text.set_verticalalignment('center')
        placed = False
        for radius in (8, 10, 12, 14, 18, 22):
            for dx, dy in directions:
                checked += 1
                offset = np.array([dx, dy]) / np.hypot(dx, dy) * radius * fig.dpi / 72
                text.set_position(ax.transData.inverted().transform(anchor + offset))
                box = text.get_window_extent(renderer).expanded(1.12, 1.12)
                if not ax.bbox.contains(box.x0, box.y0) or not ax.bbox.contains(box.x1, box.y1):
                    continue
                if any(box.overlaps(obstacle) for obstacle in marker_boxes + occupied):
                    continue
                occupied.append(box)
                ax.annotate('', xy=targets[idx], xytext=text.get_position(),
                    arrowprops=dict(arrowstyle='-', color=C_REPORT_IDENTITY,
                                   lw=.8, shrinkA=2, shrinkB=0), zorder=2)
                placed = True
                break
            if placed:
                break
        if not placed:
            raise ValueError(f'No collision-free label position for {text.get_text()}')
    fig.canvas.draw()
    boxes = [text.get_window_extent(fig.canvas.get_renderer()) for text in texts]
    assert not any(box.overlaps(marker) for box in boxes for marker in marker_boxes)
    assert not any(box.overlaps(other) for i, box in enumerate(boxes) for other in boxes[i + 1:])
    return checked


def set_styles(spec):
    BASE_STYLES.clear()
    for group, (label, slot, fill) in spec['A'].items():
        color, marker = HERB_SLOTS[slot]
        face = C_WHITE if fill == 'none' else color
        BASE_STYLES[group] = (color, marker, face, 'full' if fill in ('none', 'full') else fill, label)


def x_scale(rows):
    xs = [r['mean_difference'] for r in rows] + [0.0]
    lo, hi = min(xs), max(xs)
    pad = .08 * (hi - lo)
    lims = (lo - pad, hi + pad)
    ticks = [t for t in MaxNLocator(nbins=4, steps=[1, 2, 2.5, 5, 10]).tick_values(*lims) if lims[0] <= t <= lims[1]]
    return lims, ticks


def ratio_lims(rows):
    vr = [r['variance_ratio'] for r in rows]
    # Cui 의 여백 비율(.045 = 1/16 ÷ 1.39, 22 = 16 × 1.375)을 넘는 점이 있을 때만 그 비율로 넓힌다.
    return (min(RATIO_LIMS[0], min(vr) / 1.39), max(RATIO_LIMS[1], max(vr) * 1.375))


def draw_endpoint(fig, position, spec, rows, ylims, letter, index, mark_up=False):
    (table, endpoint), title, unit = spec
    selected = [r for r in rows if (r['table'], r['endpoint']) == (table, endpoint)]
    xlims, ticks = x_scale(selected)
    sign = selected[0]['favorable_sign']
    assert all(r['favorable_sign'] == sign for r in selected)
    ax = fig.add_axes(position)
    ax.set_yscale('log', base=2)
    ax.set_ylim(ylims)
    ax.set_xlim(xlims)
    ax.set_xticks(ticks)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f'{v:g}'.replace('-', '−')))
    ax.yaxis.set_major_locator(FixedLocator([.0625, .25, 1, 4, 16]))
    ax.set_yticklabels(['1/16', '1/4', '1', '4', '16'])
    ax.yaxis.set_minor_locator(NullLocator())
    # Normal-vs-model direction from the same table, not a confidence region or a
    # clinical optimum. Keep the complete data, axes and shared-group marks.
    left, right = (0, xlims[1]) if sign > 0 else (xlims[0], 0)
    ax.add_patch(Rectangle((left, ylims[0]), right - left,
                          1 - ylims[0], facecolor=TARGET_FACE,
                          alpha=TARGET_ALPHA, edgecolor='none', zorder=-2))
    ax.axhline(1, color=C_REPORT_IDENTITY, lw=1.1, ls=(0, (3, 2)), zorder=0)
    ax.axvline(0, color=C_REPORT_IDENTITY, lw=1.1, ls=(0, (3, 2)), zorder=0)
    ax.set_xlabel(f'Mean(A+B) − mean(A)\n({unit})', labelpad=3)
    if index % 3 == 0:
        ax.set_ylabel('s²(A+B) / s²(A)\n(log scale)', labelpad=3)
    ax.set_title(title + (' ↑' if sign > 0 and mark_up else ''), fontsize=FONT_PT['title'], pad=8)
    panel_label(ax, letter, dx=-.20, dy=1.13)
    ax.texts[-1].set_fontsize(FONT_PT['tag'])
    texts, artists, targets, audit = [], [], [], []
    for row in selected:
        x, y = float(row['mean_difference']), float(row['variance_ratio'])
        color, marker, face, fillstyle, _ = BASE_STYLES[baseline_key(row)]
        artist, = ax.plot(x, y, marker=marker, color=color, markerfacecolor=face, fillstyle=fillstyle,
                          markerfacecoloralt=C_WHITE,
                          markeredgewidth=MARKER_EDGE_PT, markersize=MARKER_PT, ls='', zorder=3)
        if row['shared_id'] != '':
            text = ax.text(x, y, f"G{row['shared_id']}", fontsize=FONT_PT['point_id'],
                           color=C_BLACK, zorder=4)
            texts.append(text)
            targets.append((x, y))
        artists.append(artist)
        audit.append(dict(table=table, endpoint=endpoint, shared_id=row['shared_id'],
                          group_before=row['group_A'], group_after=row['group_AB'],
                          baseline=baseline_key(row), x=x, y=y))
    candidate_checks = place_labels(fig, ax, texts, artists, targets)
    labels = iter(texts)
    for row, artist, saved in zip(selected, artists, audit):
        actual = [float(artist.get_xdata()[0]), float(artist.get_ydata()[0])]
        assert actual == [float(row['mean_difference']), float(row['variance_ratio'])]
        if row['shared_id'] != '':
            text = next(labels)
            saved['label_x'], saved['label_y'] = map(float, text.get_position())
            saved['label_candidate_checks'] = candidate_checks
    return ax, audit


def draw_group_key(fig, position, spec, rows, shared_ids, n_pairs):
    """Cui 의 h 패널: 두 번 이상 비교된 A+B 군의 조성과 비교한 A군. 글자 위치·크기·선은 Cui 와 같다."""
    ax = fig.add_axes(position)
    ax.axis('off')
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    panel_label(ax, 'h', dx=-.08, dy=1.13)
    ax.texts[-1].set_fontsize(FONT_PT['tag'])
    herbs = spec['herbs']
    max_uses = max([sum(1 for b in {baseline_key(r) for r in rows if mixture_key(r, spec) == m}) for m in shared_ids] or [0])
    ax.text(0, 1.07, 'Mixture groups compared twice' if max_uses <= 2 else 'Mixture groups compared more than once',
            fontsize=FONT_PT['title'])
    hx = [0.01] + [.14 + .15 * i for i in range(len(herbs))]
    cmp_x = hx[-1] + .16
    headers = [(hx[0], 'Group')] + [(hx[i + 1], h) for i, h in enumerate(herbs)] + [(cmp_x, 'Compare this mixture with:')]
    for x, text in headers:
        ax.text(x, .88, text, fontsize=FONT_PT['table'], va='top')
    ax.plot([0, 1], [.775, .775], color=C_BLACK, lw=.8)
    records = []
    for mixture, shared_id in sorted(shared_ids.items(), key=lambda z: z[1]):
        selected = [r for r in rows if mixture_key(r, spec) == mixture]
        baselines = sorted({baseline_key(r) for r in selected}, key=lambda b: list(spec['A']).index(b))
        y = .72 - (shared_id - 1) * .13
        for x, text in [(hx[0], f'G{shared_id}')] + [(hx[i + 1], f'{d:g}' if d else '–') for i, d in enumerate(mixture)]:
            ax.text(x, y, text, fontsize=FONT_PT['table'], va='center')
        step = (1 - cmp_x) / 2   # Cui 처럼 한 줄에 둘. 셋째부터는 아랫줄(.065 아래)로 넘긴다.
        for j, base in enumerate(baselines):
            color, marker, face, fillstyle, label = BASE_STYLES[base]
            x = cmp_x + .02 + (j % 2) * step
            y = .72 - (shared_id - 1) * .13 - (j // 2) * .065
            ax.plot(x, y, marker=marker, color=color, markerfacecolor=face, fillstyle=fillstyle, markerfacecoloralt=C_WHITE,
                    markeredgewidth=MARKER_EDGE_PT, markersize=MARKER_PT, ls='')
            ax.text(x + .035, y, label, fontsize=FONT_PT['table'], va='center')
        records.append(dict(shared_id=shared_id, **dict(zip(herbs, mixture)), source_group=selected[0]['group_AB'],
                            baselines='; '.join(BASE_STYLES[b][4] for b in baselines)))
    if not shared_ids:
        ax.text(0, .66, 'No A+B group is compared more than once.', fontsize=FONT_PT['table'], va='top')
    n_a = len({baseline_key(r) for r in rows})
    n_ab = len({mixture_key(r, spec) for r in rows})
    ax.text(0, .15, f'{n_pairs} comparisons use {n_a} baseline and {n_ab} mixture groups.\n'
            + ('Group labels identify mixtures reused in more than one comparison.\n' if shared_ids else '')
            + spec.get('same_groups', 'All outcomes are measured in these same groups.'),
            fontsize=FONT_PT['table'], linespacing=1.35, va='top')
    return records


def footer_text(spec, rows, pairs, ylims, page, pages):
    ups = [spec['endpoints'][k][0] for k in spec['endpoints']
           if next(r for r in rows if (r['table'], r['endpoint']) == k)['favorable_sign'] > 0]
    n_out = len(spec['endpoints'])
    shared = sorted({r['shared_id'] for r in rows if r['shared_id'] != ''})
    lines = [f'Each point: one A+B vs A comparison; {len(pairs)} contrasts, {len(rows)} contrast × outcome points; {spec["n"]}.',
             'Same symbol/colour = shared A group' + ((f'; G1–G{shared[-1]} mark A+B groups used more than once (h).' if len(shared) > 1
                                                       else '; G1 marks the A+B group used more than once (h).') if shared else '.'),
             'x: mean(A+B) − mean(A); y: s²(A+B)/s²(A), log scale. Reported s treated as SD.',
             'Shading: mean change toward the normal group + lower variance.',
             'Direction from normal vs model group in the same table, not confidence regions. Endpoint-specific x scales.'
             + ('' if ylims == RATIO_LIMS else ' y range widened to show all points.')]
    params = f'{spec["abbr"]} Doses: {spec["unit_dose"]}. {spec["source"]} Page {page}/{pages}.'
    if not ups:
        head = 'Grey: mean decrease + lower variance.'
    elif len(ups) == n_out:
        head = 'Grey: mean increase + lower variance.'
    elif len(ups) <= 2:
        head = 'Grey: mean decrease + lower variance; ' + ', '.join(ups) + ': mean increase + lower variance.'
    else:   # 이름을 다 적으면 한 줄을 넘는다 → 패널 제목에 ↑ (draw_endpoint)
        head = 'Grey: mean decrease + lower variance; panels marked ↑: mean increase + lower variance.'
    return '\n'.join(lines), params, head


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    apply_style()
    plt.rcParams.update({'font.size': FONT_PT['axis'], 'axes.labelsize': FONT_PT['axis'],
        'axes.titlesize': FONT_PT['title'], 'xtick.labelsize': FONT_PT['tick'],
        'ytick.labelsize': FONT_PT['tick'], 'legend.fontsize': FONT_PT['legend'],
        'axes.linewidth': 1.2, 'xtick.major.width': 1.2, 'ytick.major.width': 1.2,
        'savefig.bbox': None, 'svg.fonttype': 'none'})
    meta_all = {}
    for spec in SETS:
        rows, order, pairs, shared_ids, input_hash = load_set(spec)
        set_styles(spec)
        ylims = ratio_lims(rows)
        pages = math.ceil(len(order) / PANELS_PER_PAGE)
        points, outputs = [], {}
        for page in range(1, pages + 1):
            chunk = order[(page - 1) * PANELS_PER_PAGE: page * PANELS_PER_PAGE]
            fig = plt.figure(figsize=(SIZE_MM[0] / 25.4, SIZE_MM[1] / 25.4))
            caption, params, head = footer_text(spec, rows, pairs, ylims, page, pages)
            finalize(fig, caption, params=params, height_in=.72)
            fig.texts[0].set_fontsize(FONT_PT['footer'])
            fig.texts[0].set_color(C_REPORT_TEXT)
            fig.texts[0].set_position((.02, .012))
            handles = []
            for group, (color, marker, face, fillstyle, label) in BASE_STYLES.items():
                handles.append(Line2D([], [], color=color, marker=marker, markerfacecolor=face, fillstyle=fillstyle,
                                      markerfacecoloralt=C_WHITE, markeredgewidth=MARKER_EDGE_PT, markersize=MARKER_PT,
                                      ls='', label=label))
            fig.text(.02, .994, head, fontsize=FONT_PT['legend'], va='top')
            fig.legend(handles=handles, loc='upper center', ncol=min(len(handles), 6), bbox_to_anchor=(.57, .975),
                       handletextpad=.35, columnspacing=1.4)
            fig.text(.025, .955, 'Compared with A:', fontsize=FONT_PT['legend'], va='center')
            x_positions, y_positions = [.105, .435, .765], [.735, .455, .175]
            for index, key in enumerate(chunk):
                pos = [x_positions[index % 3], y_positions[index // 3], .225, .17]
                title, unit = spec['endpoints'][key]
                _, audit = draw_endpoint(fig, pos, (key, title, unit), rows, ylims, 'abcdefg'[index], index,
                                         mark_up='↑' in head)
                points.extend(audit)
            groups = draw_group_key(fig, [.435, .175, .545, .17], spec, rows, shared_ids, len(pairs))
            fig.canvas.draw()
            r = fig.canvas.get_renderer()
            fw = fig.bbox.width
            for ax in fig.axes:
                tb = ax.title.get_window_extent(r)
                assert tb.x0 >= 0 and tb.x1 <= fw, f'title overflow {ax.get_title()}'
            for ax in fig.axes:
                for t in ax.texts:
                    if t.get_text():
                        assert t.get_window_extent(r).x1 <= fw, f'text overflow {t.get_text()[:40]}'
            heads = [t for t in fig.texts if t.get_text() == head]
            assert heads and heads[0].get_window_extent(r).x1 <= fw, 'header overflow'
            titles = sorted((ax.title.get_window_extent(r) for ax in fig.axes if ax.get_title()), key=lambda b: (round(b.y0), b.x0))
            for a, b in zip(titles, titles[1:]):
                assert not a.overlaps(b), 'titles overlap'
            stem = f'fig6_{spec["id"]}_p{page}'
            for extension in ('pdf', 'svg', 'png'):
                fig.savefig(OUT / f'{stem}.{extension}', dpi=300, bbox_inches=None)
            outputs.update({f'{stem}.{e}': hashlib.sha256((OUT / f'{stem}.{e}').read_bytes()).hexdigest() for e in ('pdf', 'svg', 'png')})
            plt.close(fig)
        assert len(points) == len(rows)
        write_csv(OUT / f'fig6_{spec["id"]}_plot_data.csv', rows)
        if groups:
            write_csv(OUT / f'fig6_{spec["id"]}_shared_groups.csv', groups)
        (OUT / f'fig6_{spec["id"]}_plotted_points.json').write_text(json.dumps(points, indent=2, ensure_ascii=False) + '\n')
        assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == input_hash
        meta_all[spec['id']] = dict(key=spec['key'], displayed_rows=len(points), pairs=len(pairs), pages=pages,
                                    ratio_limits=ylims, widened=ylims != RATIO_LIMS,
                                    baselines={g: dict(color=c, marker=m, face=f, fillstyle=fs, label=l)
                                               for g, (c, m, f, fs, l) in BASE_STYLES.items()},
                                    outputs=outputs)
    metadata = dict(input=str(SOURCE.relative_to(ROOT)), sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                    size_mm=SIZE_MM, default_ratio_limits=RATIO_LIMS, fonts_pt=FONT_PT,
                    marker_diameter_pt=MARKER_PT, marker_edge_pt=MARKER_EDGE_PT,
                    target_face=TARGET_FACE, target_alpha=TARGET_ALPHA, sets=meta_all)
    (OUT / 'metadata.json').write_text(json.dumps(metadata, indent=2, ensure_ascii=False) + '\n')
    for k, v in meta_all.items():
        print(k, v['displayed_rows'], 'points', v['pages'], 'pages', 'ylims', [round(x, 3) for x in v['ratio_limits']])


if __name__ == '__main__':
    main()
