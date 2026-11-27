"""Figure 6 본문 시안: 실험 하나당 패널 하나, 한 쪽 (261111b 23:10경, 검토용 시안).

새로 썼다(본체가 새 설계: 지표를 한 패널에 모으고 가로축을 바꿈). 가져온 것:
- data.py 의 SETS·load_set (자료 행, 같은 A량 단언, 공유 A+B 군), mixture_key
- run_figure.py 의 place_labels(이름표 자리 찾기, 자료 위치 불변)·글씨 크기 체계·저장 패턴
- compare_xaxis.py 의 정상군·모델군 평균 찾기(표 단위)
- audit_points.py 출력 point_flags.csv (점검 표식)

설계 근거: obsidian/08_Reviews/Review 261111 Figure 6 본문 배치와 가로축.md §3–4 (사용자 「검토 권고대로 넣어서」).
- x = (mean(A+B) − mean(A)) / (mean(정상군) − mean(모델군)), 같은 표. 정상 쪽으로 움직인 크기이지 회복률이 아니다.
- y = s²(A+B)/s²(A), log 눈금. 범위는 패널마다: 기본 .045–22(원래 Figure 6, 눈금 1/16–16), 밖의 점이 있는 패널만 넓힌다
  (14쪽 판의 사용자 결정과 같은 규칙, run_figure.ratio_lims). 검토 §4.2 의 「모든 패널 1/256–128」은 23:30경 사용자 「세로 범위가 너무 짧은데… 비좁아 보여」로 바꿨다.
- x 범위도 패널마다: 0 과 모든 점을 넣고 폭의 8% 여백(14쪽 판 x_scale 과 같은 규칙).
- 회색: x > 0 이고 y < 1.
- 색: 데이터 시각화 스킬(dataviz) references/palette.md 의 categorical 앞 세 칸(산점도는 모든 쌍 검사로 세 칸이 상한,
  validate_palette.js --pairs all 통과). 색 = 더한 본초 B. 두 본초 실험에서는 B 가 A 를 정하므로 검토의 「색 = A 조성」과 같고,
  A 조성이 여섯인 치자백피탕은 B 가 셋이라 세 칸 안에 든다.
- 채움 = A 용량(빈 = 낮음, 아래 반 = 중간, 채움 = 높음 또는 한 용량뿐). 모양 = A+B 군(패널 안에서만).
- 점검 표식: SD 반올림 범위 넓음 = 검은 원 테, 한 군만 튀는 CV = 검은 사각 테, n 단위 미기재(금작근 表7·表11) = 오른쪽 위 작은 점.
- 이름표: 회색 영역에서 점검에 걸린 점만(본문 해설 점은 §3.4.1 문장이 정해진 뒤 더한다).
실행: /tmp/cui_figure_overview_env/bin/python code/scripts/261111_cnki_fig6/run_main_overview.py
출력: results/runs/2611/261111_cnki_fig6/main_overview/
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.patches import Rectangle
from matplotlib.ticker import FixedLocator, NullLocator, FuncFormatter, MaxNLocator
from matplotlib.transforms import offset_copy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from data import ROOT, SOURCE, SETS, load_set, mixture_key, write_csv  # noqa: E402
import run_figure  # noqa: E402  place_labels 를 쓰려고(이 모듈의 선 색 토큰은 아래에서 바꾼다)
sys.path.insert(0, str(ROOT / 'code/scripts'))
from _figstyle import apply_style  # noqa: E402

OUT = ROOT / 'results/runs/2611/261111_cnki_fig6/main_overview'
TR = ROOT / 'results/runs/2611/261111_cnki_cui_like/transcribe'
FLAGS = ROOT / 'results/runs/2611/261111_cnki_fig6/point_audit/point_flags.csv'

# dataviz references/palette.md (light)
SERIES = ['#2a78d6', '#eb6834', '#1baf7a']          # categorical slot 1–3 (blue, orange, aqua)
SURFACE, INK, INK2, MUTED, GRID = '#fcfcfb', '#0b0b0b', '#52514e', '#898781', '#e1e0d9'
SHADE = GRID                                          # 회색 영역: 중립 회색(색상 없음)
run_figure.C_REPORT_IDENTITY = MUTED                  # place_labels 의 이름표 선

SIZE_MM = (183, 247)
Y_TICKS = [4.0 ** k for k in range(-5, 5)]   # 1/1024 … 256, 패널 범위 안의 것만 쓴다
SHAPES = ['o', '^', 'D', 'v']
MARKER_PT, EDGE_PT = 5.0, 0.9
FONT = dict(title=9, sub=7.5, axis=8, tick=7.5, legend=7, label=6.5, footer=7)

ORDER = ['taoren_dahuang_yan2017', 'zhizibaipi_lilei2014', 'huangqi_gegen_liu2014_2017',
         'jinquegen_shenxiao_nie2022', 'danggui_honghua_jin2017_rat', 'danggui_honghua_jin2017_mouse']
TITLE = {'taoren_dahuang_yan2017': 'Taoren–Dahuang, rat blood stasis (Yan 2017)',
         'zhizibaipi_lilei2014': 'Zhizi Baipi split formulas, rat jaundice (Li L 2014)',
         'huangqi_gegen_liu2014_2017': 'Huangqi–Gegen, diabetic rats (Liu 2014, 2017)',
         'jinquegen_shenxiao_nie2022': 'Jinquegen + Shenxiao Tongluo, DKD rats (Nie 2022)',
         'danggui_honghua_jin2017_rat': 'Danggui–Honghua, rat blood stasis (Jin 2017)',
         'danggui_honghua_jin2017_mouse': 'Danggui–Honghua, mouse blood deficiency (Jin 2017)'}
NO_UNIT_N = {('jinquegen_shenxiao_nie2022', '表7'), ('jinquegen_shenxiao_nie2022', '表11')}   # notes.md:30-31
SHORT = {'PV (200 s-1)': 'PV 200/s', 'GLUT-4': 'GLUT-4 mRNA', 'ESR': 'ESR', 'C3': 'C3'}
FILL_WORD = {'none': 'open', 'bottom': 'half', 'full': 'filled'}


def read(path):
    with open(path, encoding='utf-8') as f:
        return list(csv.DictReader(f))


def control_means():
    cells = {}
    for path in TR.glob('cells_tr_cnki_*.csv'):
        for c in read(path):
            try:
                cells[(c['key'], c['table'], c['group'], c['endpoint'])] = float(c['mean'])
            except ValueError:
                pass
    pairs = {r['pair_id']: r for r in read(TR / 'pairs_tr_cnki.csv')}
    return cells, pairs


def herbs_of(label):
    return label.split()[0].split('+')


def dose_text(spec, mix):
    unit = '×' if 'multiples' in spec['unit_dose'] else ''
    return '+'.join(f'{h} {d:g}{unit}' for h, d in zip(spec['herbs'], mix) if d)


def prepare(spec, cells, pairs, flags):
    rows, order, pair_set, shared_ids, _ = load_set(spec)
    mixtures = []
    for r in rows:
        m = mixture_key(r, spec)
        if m not in mixtures:
            mixtures.append(m)
    assert len(mixtures) <= len(SHAPES), spec['id']
    b_order = []
    for r in rows:
        p = pairs[r['pair_id']]
        k = (r['key'], r['table'])
        N = cells[k + (p['group_normal'], r['endpoint'])]
        M = cells[k + (p['group_model'], r['endpoint'])]
        assert N != M
        mA, mAB = float(r['mA']), float(r['mAB'])
        r['x'] = (mAB - mA) / (N - M)
        r['y'] = r['variance_ratio']
        assert (r['x'] > 0) == (r['mean_difference'] * r['favorable_sign'] > 0)
        r['normal_mean'], r['model_mean'] = N, M
        mix = dict(zip(spec['herbs'], mixture_key(r, spec)))
        a_label, _, fill = spec['A'][r['group_A']]
        added = [h for h, d in mix.items() if d and h not in herbs_of(a_label)]
        assert len(added) == 1, (spec['id'], r['group_A'], r['group_AB'])
        r['B_added'] = added[0]
        if added[0] not in b_order:
            b_order.append(added[0])
        r['A_fill'] = fill
        r['AB_shape'] = SHAPES[mixtures.index(mixture_key(r, spec))]
        r['AB_label'] = dose_text(spec, mixture_key(r, spec))
        f = flags[(spec['id'], r['table'], r['endpoint'], r['group_A'], r['group_AB'])]
        r['flag_round'], r['flag_cv'] = int(f['round_flag']), int(f['extreme_flag'])
        r['flag_boundary'] = int(f['gray_touch_boundary'])
        r['flag_n_unit'] = int((spec['id'], r['table']) in NO_UNIT_N)
        r['grey'] = int(r['x'] > 0 and r['y'] < 1)
    b_order = [h for h in spec['herbs'] if h in b_order]   # 색 = 본초, 패널의 본초 순서로 고정
    assert len(b_order) <= len(SERIES)
    colors = {h: SERIES[i] for i, h in enumerate(b_order)}
    for r in rows:
        r['B_color'] = colors[r['B_added']]
    return rows, order, pair_set, mixtures, colors


def draw_marker(ax, x, y, color, fill, shape, size=MARKER_PT, transform=None, z=3):
    kw = dict(marker=shape, color=color, markeredgecolor=color, markeredgewidth=EDGE_PT, markersize=size, ls='',
              zorder=z, fillstyle='full' if fill in ('none', 'full') else fill,
              markerfacecolor=SURFACE if fill == 'none' else color, markerfacecoloralt=SURFACE,
              path_effects=[pe.withStroke(linewidth=EDGE_PT + 1.6, foreground=SURFACE)])
    if transform is not None:
        kw['transform'] = transform
    return ax.plot([x], [y], **kw)[0]


def legend_lines(spec, rows, mixtures, colors):
    """세 줄: 더한 본초(색), A 용량(채움), A+B 군(모양). 각 항목 = (색, 채움, 모양, 글)."""
    herb_names = {h: h for h in spec['herbs']}
    line1 = [(colors[h], 'full', 's', f'{herb_names[h]} added') for h in colors]
    fills = {}
    for g, (label, _, fill) in spec['A'].items():
        fills.setdefault(fill, []).append(label)
    if len(fills) == 1:
        line2 = [(INK2, 'full', 's', 'one dose per A group')]
    else:
        line2 = [(INK2, f, 's', ', '.join(v)) for f, v in sorted(fills.items(), key=lambda z: ['none', 'bottom', 'full'].index(z[0]))]
    if len(mixtures) == 1:
        line3 = [(INK2, 'none', SHAPES[0], f'all contrasts share A+B = {dose_text(spec, mixtures[0])}')]
    else:
        line3 = [(INK2, 'none', SHAPES[i], dose_text(spec, m)) for i, m in enumerate(mixtures)]
    return [('Colour = herb added (B):', line1), ('Fill = A dose:', line2), ('Shape = A+B group:', line3)]


def draw_legend(fig, box, lines):
    """줄 간격은 포인트 단위(글씨 크기 × 1.45). 한 줄에 안 들어가면 머리말 너비만큼 들여 다음 줄로."""
    ax = fig.add_axes(box)
    ax.axis('off')
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    wpx, hpx = ax.bbox.width, ax.bbox.height
    step = FONT['legend'] * 1.45 * fig.dpi / 72 / hpx
    gap = 4 * fig.dpi / 72 / wpx
    y = 1 - step / 2
    head_w = 0
    for head, _ in lines:
        t = ax.text(0, 0, head, fontsize=FONT['legend'])
        head_w = max(head_w, t.get_window_extent(rend).width / wpx)
        t.remove()
    indent = head_w + gap
    for head, items in lines:
        ax.text(0, y, head, fontsize=FONT['legend'], color=INK2, va='center')
        x = indent
        for color, fill, shape, text in items:
            tt = ax.text(0, y, text, fontsize=FONT['legend'], color=INK, va='center')
            tw = tt.get_window_extent(rend).width / wpx
            mk = 9 * fig.dpi / 72 / wpx
            if x > indent and x + mk + tw > 1.0:
                y -= step
                x = indent
            draw_marker(ax, x + mk * 0.4, y, color, fill, shape, size=4.6, transform=ax.transAxes)
            tt.set_position((x + mk, y))
            x += mk + tw + 2.5 * gap
        y -= step
    assert y > -step / 2, f'legend overflow {y:.2f}'
    return ax


def panel_lims(rows):
    xs = [r['x'] for r in rows] + [0.0]
    pad = .08 * (max(xs) - min(xs))
    xl = (min(xs) - pad, max(xs) + pad)
    yl = run_figure.ratio_lims([dict(variance_ratio=r['y']) for r in rows])
    return xl, yl


def tick_label(v):
    return f'{v:g}' if v >= 1 else f'1/{round(1 / v)}'


def draw_panel(fig, box, spec, rows, pair_set, letter, left, bottom):
    ax = fig.add_axes(box)
    ax.set_facecolor(SURFACE)
    ax.set_yscale('log', base=2)
    X_LIMS, Y_LIMS = panel_lims(rows)
    ax.set_xlim(X_LIMS)
    ax.set_ylim(Y_LIMS)
    ax.add_patch(Rectangle((0, Y_LIMS[0]), X_LIMS[1], 1 - Y_LIMS[0], facecolor=SHADE, edgecolor='none', zorder=-2))
    ax.axhline(1, color=MUTED, lw=0.8, ls=(0, (3, 2)), zorder=0)
    ax.axvline(0, color=MUTED, lw=0.8, ls=(0, (3, 2)), zorder=0)
    yt = [t for t in Y_TICKS if Y_LIMS[0] <= t <= Y_LIMS[1]]
    ax.yaxis.set_major_locator(FixedLocator(yt))
    ax.yaxis.set_minor_locator(NullLocator())
    ax.set_yticklabels([tick_label(t) for t in yt])
    ax.set_xticks([t for t in MaxNLocator(nbins=5, steps=[1, 2, 2.5, 5, 10]).tick_values(*X_LIMS) if X_LIMS[0] <= t <= X_LIMS[1]])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:g}'.replace('-', '−')))
    for s in ax.spines.values():
        s.set_color(MUTED)
        s.set_linewidth(0.8)
    ax.tick_params(colors=MUTED, labelcolor=INK2, labelsize=FONT['tick'], width=0.8, length=3)
    if bottom:
        ax.set_xlabel('Mean change toward normal / (normal − model)', fontsize=FONT['axis'], color=INK2, labelpad=2)
    if left:
        ax.set_ylabel('Variance ratio, A+B / A', fontsize=FONT['axis'], color=INK2, labelpad=2)
    n_out = len(spec['endpoints'])
    n_pair = len(pair_set)
    grey = sum(r['grey'] for r in rows)
    half = sum(r['grey'] and r['y'] <= 0.5 for r in rows)
    ax.text(-0.13, 1.215, letter, transform=ax.transAxes, fontsize=FONT['title'] + 1, fontweight='bold', color=INK,
            ha='right', va='bottom')
    ax.text(-0.02, 1.215, TITLE[spec['id']], transform=ax.transAxes, fontsize=FONT['title'], color=INK, va='bottom')
    ax.text(-0.02, 1.045, f'{n_pair} contrasts × {n_out} outcomes = {len(rows)} points; shaded {grey} '
            f'(ratio ≤ 1/2: {half})', transform=ax.transAxes, fontsize=FONT['sub'], color=INK2, va='bottom')
    # 겹치는 좌표: 같은 (x, y) 가 둘 이상이면 개수를 적는다(흔들어 옮기지 않는다).
    seen = {}
    for r in rows:
        seen.setdefault((round(r['x'], 9), round(r['y'], 9)), []).append(r)
    artists, label_texts, label_targets, points = [], [], [], []
    for r in sorted(rows, key=lambda z: -z['y']):
        a = draw_marker(ax, r['x'], r['y'], r['B_color'], r['A_fill'], r['AB_shape'])
        artists.append(a)
        if r['flag_round']:
            ax.plot([r['x']], [r['y']], marker='o', ms=MARKER_PT + 4, mfc='none', mec=INK, mew=0.6, ls='', zorder=4)
        if r['flag_cv']:
            ax.plot([r['x']], [r['y']], marker='s', ms=MARKER_PT + 4, mfc='none', mec=INK, mew=0.6, ls='', zorder=4)
        if r['flag_n_unit']:
            ax.plot([r['x']], [r['y']], marker='o', ms=1.8, color=INK, ls='', zorder=5,
                    transform=offset_copy(ax.transData, fig=fig, x=3.4, y=3.4, units='points'))
        if r['grey'] and (r['flag_round'] or r['flag_cv']):
            label_texts.append(ax.text(r['x'], r['y'], SHORT.get(r['endpoint'], r['endpoint']),
                                       fontsize=FONT['label'], color=INK2, zorder=6))
            label_targets.append((r['x'], r['y']))
        actual = (float(a.get_xdata()[0]), float(a.get_ydata()[0]))
        assert actual == (r['x'], r['y'])
        assert X_LIMS[0] < r['x'] < X_LIMS[1] and Y_LIMS[0] < r['y'] < Y_LIMS[1], (spec['id'], r['endpoint'], r['x'], r['y'])
        points.append(dict(set=spec['id'], table=r['table'], endpoint=r['endpoint'], group_A=r['group_A'],
                           group_AB=r['group_AB'], x=r['x'], y=r['y']))
    for (x, y), same in seen.items():
        if len(same) > 1:   # 같은 좌표의 점 개수: 이름표와 같은 자리 찾기로 놓는다
            label_texts.append(ax.text(x, y, f'×{len(same)}', fontsize=FONT['label'], color=INK2, zorder=6))
            label_targets.append((x, y))
    if label_texts:
        run_figure.place_labels(fig, ax, label_texts, artists, label_targets)
    return ax, points, sum(len(s) > 1 for s in seen.values()), (X_LIMS, Y_LIMS)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    apply_style()
    plt.rcParams.update({'savefig.bbox': None, 'svg.fonttype': 'none', 'figure.facecolor': SURFACE,
                         'savefig.facecolor': SURFACE})
    cells, pairs = control_means()
    flags = {(f['set'], f['table'], f['endpoint'], f['group_A'], f['group_AB']): f for f in read(FLAGS)}
    specs = {s['id']: s for s in SETS}
    fig = plt.figure(figsize=(SIZE_MM[0] / 25.4, SIZE_MM[1] / 25.4))
    col_x = [0.095, 0.585]
    row_top = [0.947, 0.638, 0.329]   # 각 행 그림 상자 위끝(행 간격 .309 = 제목 .045 + 그림 + 눈금 .036 + 범례 .064)
    W, H = 0.385, 0.16
    all_rows, all_points, meta = [], [], {}
    for i, sid in enumerate(ORDER):
        spec = specs[sid]
        rows, order, pair_set, mixtures, colors = prepare(spec, cells, pairs, flags)
        cx, top = col_x[i % 2], row_top[i // 2]
        bottom = i >= 4
        _, points, overlaps, lims = draw_panel(fig, [cx, top - H, W, H], spec, rows, pair_set, 'abcdef'[i],
                                               left=i % 2 == 0, bottom=bottom)
        draw_legend(fig, [cx - 0.075, top - H - (0.122 if bottom else 0.100), W + 0.085, 0.064],
                    legend_lines(spec, rows, mixtures, colors))
        assert len(points) == len(rows)
        all_points += points
        for r in rows:
            all_rows.append(dict(set=sid, panel='abcdef'[i], table=r['table'], endpoint=r['endpoint'],
                                 group_A=r['group_A'], group_AB=r['group_AB'], B_added=r['B_added'],
                                 mA=r['mA'], mAB=r['mAB'], sdA=r['sdA'], sdAB=r['sdAB'],
                                 normal_mean=r['normal_mean'], model_mean=r['model_mean'],
                                 x_scaled_mean_change=r['x'], variance_ratio=r['y'], grey=r['grey'],
                                 flag_sd_rounding=r['flag_round'], flag_single_group_cv=r['flag_cv'],
                                 flag_ratio_bound_touches_1=r['flag_boundary'], flag_n_unit_not_printed=r['flag_n_unit'],
                                 colour=r['B_color'], fill=FILL_WORD[r['A_fill']], shape=r['AB_shape'], AB=r['AB_label']))
        meta[sid] = dict(x_limits=lims[0], y_limits=lims[1], points=len(rows), contrasts=len(pair_set), outcomes=len(spec['endpoints']),
                         grey=sum(r['grey'] for r in rows), overlapping_coordinates=overlaps,
                         colours=colors, shapes={dose_text(spec, m): SHAPES[j] for j, m in enumerate(mixtures)})
    fig.text(0.02, 0.012,
             'Draft for review. x: (mean A+B − mean A)/(mean normal − mean model), same table; positive = shift in the normal-minus-model direction, '
             'not distance to normal. y: printed s read as SD.\n'
             'Axis ranges differ by panel (y default 1/16–16, widened only where points fall outside). ○ SD rounding range > 4-fold; '
             '□ one group CV > 3× or < 1/3 of column median; • n unit not printed.',
             fontsize=FONT['footer'] - 1.2, color=INK2, va='bottom', linespacing=1.3)
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    fw = fig.bbox.width
    for t in fig.texts + [t for ax in fig.axes for t in ax.texts]:
        if t.get_text():
            bb = t.get_window_extent(rend)
            assert bb.x1 <= fw + 1 and bb.x0 >= -1, f'text overflow: {t.get_text()[:50]}'
    assert len(all_points) == 263, len(all_points)
    stem = 'fig6_main_overview_draft'
    outputs = {}
    for ext in ('pdf', 'svg', 'png'):
        fig.savefig(OUT / f'{stem}.{ext}', dpi=300)
        outputs[f'{stem}.{ext}'] = hashlib.sha256((OUT / f'{stem}.{ext}').read_bytes()).hexdigest()
    plt.close(fig)
    write_csv(OUT / f'{stem}_plot_data.csv', all_rows)
    (OUT / f'{stem}_plotted_points.json').write_text(json.dumps(all_points, indent=1, ensure_ascii=False) + '\n')
    (OUT / 'metadata.json').write_text(json.dumps(dict(
        input=str(SOURCE.relative_to(ROOT)), sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        palette='dataviz references/palette.md categorical slots 1-3 (light)', series=SERIES,
        size_mm=SIZE_MM, sets=meta, outputs=outputs), indent=2, ensure_ascii=False) + '\n')
    for k, v in meta.items():
        print(k, v)


if __name__ == '__main__':
    main()
