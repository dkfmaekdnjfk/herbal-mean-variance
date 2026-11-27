"""Figure 6 본문 시안 3판: 질문 패널 + 실험 패널 여섯 (261112, dataviz 절차를 처음부터).

새로 썼다(본체가 새 설계). 가져온 것: run_main_overview.py 의 prepare·control_means(자료 행, x·y 계산과 단언),
panel_lims·tick_label·Y_TICKS(패널마다 축 범위, 사용자 261111b 결정), 색 토큰. 그림 코드는 가져오지 않았다.

dataviz 절차 순서대로 정한 것 (사용자 261112 「질문을 던지는 부분이 전혀 잡혀 있지 않다」, 「스킬을 써서 그려보자」):
1. 그림의 일(질문): 「기존 처방 A 에 본초 B 를 더하면(A 용량 그대로) 동물 사이 흔들림은 어떻게 되나?
   평균이 좋아진 비교에서도 흔들림은 줄기도 하고 늘기도 하나?」 근거: CLAUDE.md 연구질문, 검토문 §1 두 메시지
   (Review 261111 …:22-25), 원고 §3.4.1 첫 문장.
   → 패널 a 가 질문을 그림으로 세운다(무엇을 비교하는지 모식 + 네 칸의 뜻). 범례·각주가 글로 하던 일.
   → 패널 b–g 는 실험마다 답: 네 칸에 든 비교 수를 칸 모서리에 적는다(존재와 「늘 그렇지는 않다」를 같이 읽게).
2. 형태: 산점도(점 = 비교 × 지표). 두 축 정의는 검토문 §3 그대로.
3. 색: 더한 본초 B. 실험 안 본초 순서로 칸을 매겨(data.py herbs 순서) 당귀·홍화가 e·f 에서 같은 색이다
   (2판의 「홍화가 e 주황, f 파랑」을 고침). 세 칸 이하, validate_palette.js --pairs all 통과,
   초록 대비 2.74 경고 → 글자 범례를 항상 붙인다.
4. 마크: 원 하나, 채움·모양·점검 테두리 없음(보충그림·보충표로). 기준선은 실선 가는 선(점선 금지),
   점은 바탕색 고리.
실행: /tmp/cui_figure_overview_env/bin/python code/scripts/261111_cnki_fig6/run_main_v3.py
출력: results/runs/2611/261111_cnki_fig6/main_v3/
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.patches import Rectangle, FancyArrowPatch
from matplotlib.ticker import FixedLocator, NullLocator, FuncFormatter, MaxNLocator

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_main_overview as rmo  # noqa: E402
from data import ROOT, SETS, write_csv  # noqa: E402

OUT = ROOT / 'results/runs/2611/261111_cnki_fig6/main_v3'
SERIES = rmo.SERIES
SURFACE, INK, INK2, MUTED, GRID = rmo.SURFACE, rmo.INK, rmo.INK2, rmo.MUTED, rmo.GRID
SHADE = GRID
SIZE_MM = (183, 247)
FONT = dict(title=8.6, sub=7, axis=7.5, tick=7, legend=7, count=7, key=6.6, note=6.6)
MARKER_PT = 4.6
NAME = {'PS': 'Taoren', 'RRR': 'Dahuang', 'ZZ': 'Zhizi', 'HB': 'Huangbai', 'GC': 'Gancao',
        'AR': 'Huangqi', 'PLR': 'Gegen', 'JQG': 'Jinquegen', 'SXJ': 'other herbs',
        'DG': 'Danggui', 'HH': 'Honghua'}
TITLE = {'taoren_dahuang_yan2017': 'Taoren + Dahuang, rat blood stasis (Yan 2017)',
         'zhizibaipi_lilei2014': 'Zhizi Baipi split formulas, rat jaundice (Li L 2014)',
         'huangqi_gegen_liu2014_2017': 'Huangqi + Gegen, diabetic rats (Liu 2014, 2017)',
         'jinquegen_shenxiao_nie2022': 'Jinquegen + Shenxiao Tongluo, diabetic kidney (Nie 2022)',
         'danggui_honghua_jin2017_rat': 'Danggui + Honghua, rat blood stasis (Jin 2017)',
         'danggui_honghua_jin2017_mouse': 'Danggui + Honghua, mouse blood deficiency (Jin 2017)'}


def cap(s):
    return s[0].upper() + s[1:]


def legend_entries(spec, colors):
    """색 하나 = 더한 본초 하나. 두 본초 실험은 「B added to A」로 비교 자체를 적는다."""
    herbs = spec['herbs']
    out = []
    for h, c in colors.items():
        if len(herbs) == 2:
            other = [g for g in herbs if g != h][0]
            out.append((c, f'{cap(NAME[h])} added to {NAME[other]}'))
        else:
            out.append((c, f'{cap(NAME[h])} added'))
    return out


def quadrant(r):
    if abs(r['y'] - 1) < 1e-9 or abs(r['x']) < 1e-9:
        return 'line'
    return ('up' if r['y'] > 1 else 'down') + ('_right' if r['x'] > 0 else '_left')


def ring():
    return [pe.withStroke(linewidth=1.6, foreground=SURFACE)]


# ---------------------------------------------------------------- panel a: 질문
def gauss(x, mu, sd):
    return np.exp(-0.5 * ((x - mu) / sd) ** 2) / sd


def draw_question(fig, top):
    fig.text(0.02, top, 'a', fontsize=FONT['title'] + 1, fontweight='bold', color=INK, va='top')
    fig.text(0.05, top, 'Adding herb B to A at an unchanged A dose: where does the mean go, and does the spread '
             'between animals shrink?', fontsize=FONT['title'], color=INK, va='top')
    # 모식: 정상·모델 평균과 A, A+B 분포
    ax = fig.add_axes([0.05, top - 0.205, 0.50, 0.165])
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.42, 1.55)
    ax.axis('off')
    N, M = 1.6, 8.6
    muA, sdA, muB, sdB = 6.9, 1.15, 4.6, 0.62
    xs = np.linspace(0.2, 9.8, 400)
    hA = gauss(xs, muA, sdA) * sdB * 1.0
    hB = gauss(xs, muB, sdB) * sdB * 1.0
    ax.plot([0.2, 9.8], [0, 0], color=MUTED, lw=0.8)
    for xv, lab in ((N, 'Normal control\nmean'), (M, 'Disease model\nmean')):
        ax.plot([xv, xv], [0, 1.18], color=MUTED, lw=0.8)
        ax.text(xv, 1.22, lab, ha='center', va='bottom', fontsize=FONT['key'], color=INK2, linespacing=1.1)
    ax.fill_between(xs, 0, hA, color=GRID, lw=0, zorder=1)
    ax.plot(xs, hA, color=INK2, lw=1.0, zorder=2)
    ax.plot(xs, hB, color=INK, lw=1.4, zorder=3)
    ax.text(muA + sdA * 1.05, gauss(muA + sdA, muA, sdA) * sdB + 0.03, 'A', fontsize=FONT['legend'] + 0.5,
            color=INK2, ha='left', va='bottom')
    ax.text(muB - sdB * 1.1, gauss(muB - sdB, muB, sdB) * sdB + 0.06, 'A + B', fontsize=FONT['legend'] + 0.5,
            color=INK, ha='right', va='bottom')
    # SD 표시: 각 분포 1 SD 높이에서 ±SD
    for mu, sd, col in ((muA, sdA, INK2), (muB, sdB, INK)):
        yv = gauss(mu + sd, mu, sd) * sdB
        ax.annotate('', xy=(mu - sd, yv), xytext=(mu + sd, yv),
                    arrowprops=dict(arrowstyle='<->', color=col, lw=0.8, shrinkA=0, shrinkB=0))
    ax.text(muA, gauss(muA + sdA, muA, sdA) * sdB - 0.04, 'spread', fontsize=FONT['key'], color=INK2,
            ha='center', va='top')
    ax.text(muB, gauss(muB + sdB, muB, sdB) * sdB - 0.04, 'spread', fontsize=FONT['key'], color=INK,
            ha='center', va='top')
    # 평균 이동
    yv = 1.07
    ax.add_patch(FancyArrowPatch((muA, yv), (muB, yv), arrowstyle='-|>', mutation_scale=7, color=INK, lw=1.0))
    for mu in (muA, muB):
        ax.plot([mu, mu], [yv - 0.05, yv + 0.05], color=INK, lw=0.8)
    ax.text((muA + muB) / 2, yv + 0.05, 'mean shift', fontsize=FONT['key'], color=INK, ha='center', va='bottom')
    # 정상–모델 차이
    yg = -0.2
    ax.annotate('', xy=(N, yg), xytext=(M, yg), arrowprops=dict(arrowstyle='|-|', color=MUTED, lw=0.8,
                                                                    mutation_scale=2.5, shrinkA=0, shrinkB=0))
    ax.text((N + M) / 2, yg - 0.05, 'normal − model gap (same table)', fontsize=FONT['key'], color=INK2,
            ha='center', va='top')
    ax.text(9.8, -0.42, 'Schematic, not data', fontsize=FONT['key'], color=MUTED, style='italic', ha='right', va='bottom')

    # 네 칸 열쇠
    k = fig.add_axes([0.68, top - 0.185, 0.27, 0.125])
    k.set_xlim(-1, 1)
    k.set_ylim(-1, 1)
    k.add_patch(Rectangle((0, -1), 1, 1, facecolor=SHADE, edgecolor='none', zorder=0))
    k.axhline(0, color=MUTED, lw=0.8)
    k.axvline(0, color=MUTED, lw=0.8)
    for s in k.spines.values():
        s.set_color(MUTED)
        s.set_linewidth(0.8)
    k.set_xticks([0])
    k.set_yticks([0])
    k.set_xticklabels(['0'])
    k.set_yticklabels(['1'])
    k.tick_params(colors=MUTED, labelcolor=INK2, labelsize=FONT['key'], length=2.5, width=0.8)
    cells = {(0.5, 0.5): 'toward normal,\nmore spread', (0.5, -0.5): 'toward normal,\nless spread',
             (-0.5, 0.5): 'toward model,\nmore spread', (-0.5, -0.5): 'toward model,\nless spread'}
    for (cx, cy), t in cells.items():
        k.text(cx, cy, t, ha='center', va='center', fontsize=FONT['key'], linespacing=1.15,
               color=INK if (cx, cy) == (0.5, -0.5) else INK2,
               fontweight='bold' if (cx, cy) == (0.5, -0.5) else 'normal')
    k.set_xlabel('Mean shift ÷ (normal − model gap)', fontsize=FONT['key'], color=INK2, labelpad=1.5)
    k.set_ylabel('Variance ratio, A+B / A', fontsize=FONT['key'], color=INK2, labelpad=1.5)
    # 모식에서 열쇠로: 두 값이 무엇인지 한 줄씩
    fig.text(0.64, top - 0.03, 'Each point below places one comparison in this key:',
             fontsize=FONT['key'], color=INK2, va='top')
    fig.text(0.64, top - 0.043, 'x = mean shift ÷ gap;  y = (SD of A+B ÷ SD of A)²',
             fontsize=FONT['key'], color=INK, va='top')
    return ax, k


# ---------------------------------------------------------------- panels b–g: 실험마다 답
def draw_legend_row(fig, x0, y, x1, entries):
    rend = fig.canvas.get_renderer()
    fw = fig.bbox.width
    x = x0
    sw = 9 / 72 * fig.dpi / fw     # 견본 칸 너비(그림 비율)
    gap = 10 / 72 * fig.dpi / fw
    line_h = FONT['legend'] * 1.45 / 72 * fig.dpi / fig.bbox.height
    texts, place = [], []
    line = 0
    for color, label in entries:
        t = fig.text(0, y, label, fontsize=FONT['legend'], color=INK, va='center')
        w = t.get_window_extent(rend).width / fw
        if x > x0 and x + sw + w > x1:
            line += 1
            x = x0
        place.append((color, t, x, line))
        texts.append(t)
        x += sw + w + gap
    y += line * line_h / 2          # 두 줄이 되면 위로 반 줄 올려 그림 위끝과 띄운다
    for color, t, xx, ln in place:
        yy = y - ln * line_h
        fig.lines.append(plt.Line2D([xx + sw * 0.35], [yy], marker='o', ms=MARKER_PT, color=color, ls='',
                                    transform=fig.transFigure, figure=fig, path_effects=ring()))
        t.set_position((xx + sw, yy))
    y -= line * line_h
    return y, texts


def draw_experiment(fig, box, spec, rows, pair_set, colors, letter, left, bottom):
    cx, by, W, H = box
    ax = fig.add_axes(box)
    ax.set_facecolor(SURFACE)
    ax.set_yscale('log', base=2)
    xl, yl = rmo.panel_lims(rows)
    ax.set_xlim(xl)
    ax.set_ylim(yl)
    ax.add_patch(Rectangle((0, yl[0]), xl[1], 1 - yl[0], facecolor=SHADE, edgecolor='none', zorder=-2))
    ax.axhline(1, color=MUTED, lw=0.8, zorder=0)
    ax.axvline(0, color=MUTED, lw=0.8, zorder=0)
    yt = [t for t in rmo.Y_TICKS if yl[0] <= t <= yl[1]]
    ax.yaxis.set_major_locator(FixedLocator(yt))
    ax.yaxis.set_minor_locator(NullLocator())
    ax.set_yticklabels([rmo.tick_label(t) for t in yt])
    ax.set_xticks([t for t in MaxNLocator(nbins=5, steps=[1, 2, 2.5, 5, 10]).tick_values(*xl) if xl[0] <= t <= xl[1]])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:g}'.replace('-', '−')))
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'):
        ax.spines[s].set_color(MUTED)
        ax.spines[s].set_linewidth(0.8)
    ax.tick_params(colors=MUTED, labelcolor=INK2, labelsize=FONT['tick'], width=0.8, length=2.5)
    if bottom:
        ax.set_xlabel('Mean shift toward normal ÷ (normal − model gap)', fontsize=FONT['axis'], color=INK2, labelpad=2)
    if left:
        ax.set_ylabel('Variance ratio, A+B / A', fontsize=FONT['axis'], color=INK2, labelpad=2)
    # 제목·소제목·범례 (그림 위)
    top = by + H
    fig.text(cx - 0.075, top + 0.062, letter, fontsize=FONT['title'] + 1, fontweight='bold', color=INK, va='bottom')
    fig.text(cx - 0.045, top + 0.062, TITLE[spec['id']], fontsize=FONT['title'], color=INK, va='bottom')
    n_out = len(spec['endpoints'])
    q = {}
    for r in rows:
        q[quadrant(r)] = q.get(quadrant(r), 0) + 1
    sub = f'{len(pair_set)} A vs A+B pairs × {n_out} outcomes = {len(rows)} comparisons'
    if q.get('line'):
        sub += f'; {q["line"]} on a line'
    fig.text(cx - 0.045, top + 0.043, sub, fontsize=FONT['sub'], color=INK2, va='bottom')
    _, leg_texts = draw_legend_row(fig, cx - 0.045, top + 0.022, cx + W + 0.065, legend_entries(spec, colors))
    # 점: 바탕색 고리, 위 → 아래로(작은 분산비가 위에 오게)
    for r in sorted(rows, key=lambda z: -z['y']):
        a = ax.plot([r['x']], [r['y']], marker='o', ms=MARKER_PT, color=colors[r['B_added']], ls='',
                    zorder=3, path_effects=ring())[0]
        assert (float(a.get_xdata()[0]), float(a.get_ydata()[0])) == (r['x'], r['y'])
        assert xl[0] < r['x'] < xl[1] and yl[0] < r['y'] < yl[1]
    # 네 칸의 비교 수: 그림 밖 오른쪽, 패널 a 열쇠와 같은 배치의 2×2 (점을 가리지 않게)
    g = fig.add_axes([cx + W + 0.012, by + H * 0.28, 0.052, H * 0.44])
    g.set_xlim(0, 2)
    g.set_ylim(0, 2)
    g.add_patch(Rectangle((1, 0), 1, 1, facecolor=SHADE, edgecolor='none', zorder=0))
    g.axhline(1, color=MUTED, lw=0.8)
    g.axvline(1, color=MUTED, lw=0.8)
    g.set_xticks([])
    g.set_yticks([])
    for sp in g.spines.values():
        sp.set_visible(True)
        sp.set_color(MUTED)
        sp.set_linewidth(0.8)
    for key, (gx, gy) in {'up_left': (0.5, 1.5), 'up_right': (1.5, 1.5), 'down_left': (0.5, 0.5),
                          'down_right': (1.5, 0.5)}.items():
        is_target = key == 'down_right'
        g.text(gx, gy, str(q.get(key, 0)), ha='center', va='center', fontsize=FONT['count'] + (0.5 if is_target else 0),
               color=INK if is_target else INK2, fontweight='bold' if is_target else 'normal')
    return ax, q, leg_texts


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rmo.apply_style()
    plt.rcParams.update({'savefig.bbox': None, 'svg.fonttype': 'none', 'figure.facecolor': SURFACE,
                         'savefig.facecolor': SURFACE})
    cells, pairs = rmo.control_means()
    flags = {(f['set'], f['table'], f['endpoint'], f['group_A'], f['group_AB']): f for f in rmo.read(rmo.FLAGS)}
    specs = {s['id']: s for s in SETS}
    fig = plt.figure(figsize=(SIZE_MM[0] / 25.4, SIZE_MM[1] / 25.4))
    fig.canvas.draw()
    draw_question(fig, 0.985)
    col_x = [0.105, 0.585]
    block_top = [0.690, 0.455, 0.220]   # 각 행 그림 상자 위끝
    W, H = 0.33, 0.14
    all_rows, meta = [], {}
    for i, sid in enumerate(rmo.ORDER):
        spec = specs[sid]
        rows, _, pair_set, _, _ = rmo.prepare(spec, cells, pairs, flags)
        b_used = [h for h in spec['herbs'] if any(r['B_added'] == h for r in rows)]
        colors = {h: SERIES[spec['herbs'].index(h)] for h in b_used}   # 실험 안 본초 순서 = 색 칸
        cx = col_x[i % 2]
        top = block_top[i // 2]
        _, q, _ = draw_experiment(fig, [cx, top - H, W, H], spec, rows, pair_set, colors, 'bcdefg'[i],
                                  left=i % 2 == 0, bottom=i >= 4)
        assert sum(q.values()) == len(rows)
        meta[sid] = dict(panel='bcdefg'[i], points=len(rows), quadrants=q,
                         colours={NAME[h]: c for h, c in colors.items()}, x_limits=rmo.panel_lims(rows)[0],
                         y_limits=rmo.panel_lims(rows)[1])
        for r in rows:
            all_rows.append(dict(set=sid, panel='bcdefg'[i], table=r['table'], endpoint=r['endpoint'],
                                 group_A=r['group_A'], group_AB=r['group_AB'], B_added=NAME[r['B_added']],
                                 x_mean_shift_over_gap=r['x'], variance_ratio=r['y'], quadrant=quadrant(r),
                                 colour=colors[r['B_added']]))
    assert len(all_rows) == 263, len(all_rows)
    # 같은 본초는 같은 색: 당귀·홍화 두 패널
    jr, jm = meta['danggui_honghua_jin2017_rat']['colours'], meta['danggui_honghua_jin2017_mouse']['colours']
    assert all(jr[h] == c for h, c in jm.items()), (jr, jm)
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    fw = fig.bbox.width
    for t in fig.texts + [t for ax in fig.axes for t in ax.texts]:
        if t.get_text():
            bb = t.get_window_extent(rend)
            assert bb.x1 <= fw + 1 and bb.x0 >= -1, f'text overflow: {t.get_text()[:50]}'
    stem = 'fig6_main_v3'
    outputs = {}
    for ext in ('pdf', 'svg', 'png'):
        fig.savefig(OUT / f'{stem}.{ext}', dpi=300)
        outputs[f'{stem}.{ext}'] = hashlib.sha256((OUT / f'{stem}.{ext}').read_bytes()).hexdigest()
    plt.close(fig)
    write_csv(OUT / f'{stem}_plot_data.csv', all_rows)
    (OUT / 'metadata.json').write_text(json.dumps(dict(
        palette='dataviz references/palette.md categorical slots 1-3 (light); validate_palette.js --pairs all PASS, '
                'aqua contrast 2.74 WARN -> text legend always present',
        size_mm=SIZE_MM, sets=meta, outputs=outputs), indent=2, ensure_ascii=False) + '\n')
    for k, v in meta.items():
        print(v['panel'], k, v['quadrants'], v['colours'])


if __name__ == '__main__':
    main()
