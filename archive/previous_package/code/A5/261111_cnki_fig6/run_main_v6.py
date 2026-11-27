"""Figure 6 본문 시안 6판: 5판의 점 색 앞 두 칸을 원래 Figure 6 의 색으로 (261112).

run_main_v5.py 를 복사해 색만 바꿨다. 사용자 261112 「파란색은 원래 figure6에서 썼던 것 같은 색상이 난 좋아 보이는데」,
이어 「빨간색도 기존 걸로 맞춰줘」.
첫째 칸 C_OKABE_BLUE #0072B2 → _figstyle.C_BLUE #25498A, 둘째 칸 C_OKABE_VERM #D55E00 → _figstyle.C_VERM #CA402A
(261031_cui_target_regions/run_figure.py:17,22-27 의 황금·황련 색과 같은 토큰). 셋째 칸 C_GREEN #009E73 은 그대로
(Okabe-Ito 청록, FIGURE_STYLE.md:21 예시의 C_BLUE·C_VERM·C_GREEN 조합; 원래 Figure 6 에는 셋째 색이 없다).
validate_palette.js --pairs all, 흰 바탕 (#25498A,#CA402A,#009E73): 밝기 띠만 FAIL(#25498A 0.415, 어두운 색),
색각 이상 구별 최악 ΔE 9.0(#009E73↔#CA402A, deutan)·정상 시각 하한 27.4·대비·채도 PASS.

--- 5판 설명 ---
Figure 6 본문 시안 5판: 4판의 글씨·선을 현 원고 Figure 6 과 같은 크기로 (261112).

run_main_v4.py 를 복사해 크기만 바꿨다. 사용자 261112 기존 그림과 나란히 본 뒤 「ㅇㅇ 그렇게 해줘」(권고: 원고 안 일관성을 위해
code/scripts/261031_cui_target_regions/run_figure.py:29-30,95,175 의 값으로 맞춤). 축 이름·제목 10, 눈금·범례 9, 패널 문자 12 pt,
축선 1.2, 기준선 1.1 pt 점선, 점 4.3 pt (FIGURE_STYLE.md 의 PROJECT_REFERENCE_BOLD_PROFILE 과 같은 위계).
글씨가 커진 만큼 범례를 「X added」로 줄였다(두 본초 실험은 제목에 두 본초가 있어 「to Y」가 정해진다).

--- 4판 설명 ---


run_main_v3.py 를 복사해 바꿨다(구성·자료·네 칸 개수 로직은 그대로). 사용자 261112 「글씨 크기나 설명 등에서 깔끔함이
줄었다… 임의의 색상 토큰을 쓴 것 같다」 → 「응 다시 그려줘」. 바꾼 것:
1. 색: dataviz 팔레트 값을 프로젝트 토큰(code/scripts/_figstyle.py)으로 바꿈. dataviz 는 방법은 두고 값만 바꾸라고 한다.
   점 = C_OKABE_BLUE·C_OKABE_VERM·C_GREEN (validate_palette.js --pairs all, 흰 바탕: 다섯 검사 모두 PASS.
   원래 Figure 6 의 C_BLUE #25498A 는 밝기 0.415 로 FAIL 이라 쓰지 않음).
   회색 칸 = FURUTACHI_FIG2_COLORS['selectivity_region'] #EAEAEA, 기준선 = C_REPORT_IDENTITY #606060 점선
   (FIGURE_STYLE.md 「0·identity 기준선 dashed」. dataviz 는 점선을 금하지만 원고의 다른 그림과 맞춤),
   글씨 = C_BLACK, 보조 글씨 = C_REPORT_GREY #767676, 바탕 = 흰색.
2. 글씨: 세 단계(FIGURE_STYLE.md Nature 시작값) — 패널 문자 8 굵게, 본문 7(제목·축 이름·범례·열쇠 칸), 작은 글씨 6.5
   (눈금·개수·모식 주석). 같은 역할은 같은 크기. 기울임·굵은 숫자 없앰.
3. 글: 패널 제목은 본초와 모형만, 출처·비교 수·선 위의 점 수는 캡션 초안(fig6_main_v4_caption.md)으로.
   패널 a 는 질문 한 줄·모식·열쇠만(열쇠 위 두 줄 삭제).
실행: /tmp/cui_figure_overview_env/bin/python code/scripts/261111_cnki_fig6/run_main_v4.py
출력: results/runs/2611/261111_cnki_fig6/main_v4/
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
sys.path.insert(0, str(ROOT / 'code/scripts'))
from _figstyle import (C_BLUE, C_VERM, C_OKABE_BLUE, C_OKABE_VERM, C_GREEN, C_BLACK, C_WHITE, C_REPORT_GREY,  # noqa: E402
                       C_REPORT_IDENTITY, FURUTACHI_FIG2_COLORS)

OUT = ROOT / 'results/runs/2611/261111_cnki_fig6/main_v6'
SERIES = [C_BLUE, C_VERM, C_GREEN]
SURFACE, INK, INK2 = C_WHITE, C_BLACK, C_REPORT_GREY
LINE_REF = C_REPORT_IDENTITY
SHADE = FURUTACHI_FIG2_COLORS['selectivity_region']
DASH = (0, (3, 2))
LW_AXIS, LW_REF = 1.2, 1.1
SIZE_MM = (183, 247)
LETTER, BODY, SMALL = 12, 10, 9
MARKER_PT = 4.3
NAME = {'PS': 'Taoren', 'RRR': 'Dahuang', 'ZZ': 'Zhizi', 'HB': 'Huangbai', 'GC': 'Gancao',
        'AR': 'Huangqi', 'PLR': 'Gegen', 'JQG': 'Jinquegen', 'SXJ': 'other herbs',
        'DG': 'Danggui', 'HH': 'Honghua'}
TITLE = {'taoren_dahuang_yan2017': 'Taoren + Dahuang, rat blood stasis',
         'zhizibaipi_lilei2014': 'Zhizi Baipi decoction split, rat jaundice',
         'huangqi_gegen_liu2014_2017': 'Huangqi + Gegen, diabetic rats',
         'jinquegen_shenxiao_nie2022': 'Jinquegen + Shenxiao Tongluo, diabetic kidney',
         'danggui_honghua_jin2017_rat': 'Danggui + Honghua, rat blood stasis',
         'danggui_honghua_jin2017_mouse': 'Danggui + Honghua, mouse blood deficiency'}
SOURCE = {'taoren_dahuang_yan2017': 'Yan 2017, Tables 2–3',
          'zhizibaipi_lilei2014': 'Li Lei 2014 thesis, Tables 5-1, 5-2, 6-3, 6-4',
          'huangqi_gegen_liu2014_2017': 'Liu Ye 2014 and Liu Qian 2017 theses (same experiment)',
          'jinquegen_shenxiao_nie2022': 'Nie 2022 thesis, Tables 2–5, 7, 9, 11',
          'danggui_honghua_jin2017_rat': 'Jin 2017 thesis, Table 2-1-1',
          'danggui_honghua_jin2017_mouse': 'Jin 2017 thesis, Table 2-2-1'}


def cap(s):
    return s[0].upper() + s[1:]


def legend_entries(spec, colors):
    """색 하나 = 더한 본초 하나. 두 본초 실험은 「B added to A」로 비교 자체를 적는다."""
    herbs = spec['herbs']
    out = []
    for h, c in colors.items():
        out.append((c, f'{cap(NAME[h])} added'))
    return out


def quadrant(r):
    if abs(r['y'] - 1) < 1e-9 or abs(r['x']) < 1e-9:
        return 'line'
    return ('up' if r['y'] > 1 else 'down') + ('_right' if r['x'] > 0 else '_left')


def ring():
    return [pe.withStroke(linewidth=1.8, foreground=SURFACE)]


# ---------------------------------------------------------------- panel a: 질문
def gauss(x, mu, sd):
    return np.exp(-0.5 * ((x - mu) / sd) ** 2) / sd


def style_axes(ax):
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'):
        ax.spines[s].set_color(INK)
        ax.spines[s].set_linewidth(LW_AXIS)
    ax.tick_params(colors=INK, labelcolor=INK, labelsize=SMALL, width=LW_AXIS, length=3.5)


def draw_question(fig, top):
    fig.text(0.025, top, 'a', fontsize=LETTER, fontweight='bold', color=INK, va='top')
    fig.text(0.065, top, 'Adding herb B to A at the same A dose: does the spread between animals shrink?',
             fontsize=BODY, color=INK, va='top')
    # 모식: 정상·모델 평균과 A, A+B 분포 (자료 아님 → 캡션에 적음)
    ax = fig.add_axes([0.04, top - 0.215, 0.52, 0.175])
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.42, 1.5)
    ax.axis('off')
    N, M = 1.6, 8.6
    muA, sdA, muB, sdB = 6.9, 1.15, 4.6, 0.62
    xs = np.linspace(0.2, 9.8, 400)
    hA = gauss(xs, muA, sdA) * sdB
    hB = gauss(xs, muB, sdB) * sdB
    ax.plot([0.2, 9.8], [0, 0], color=INK, lw=LW_AXIS)
    for xv, lab in ((N, 'Normal control'), (M, 'Disease model')):
        ax.plot([xv, xv], [0, 1.2], color=LINE_REF, lw=LW_REF, ls=DASH)
        ax.text(xv, 1.25, lab, ha='center', va='bottom', fontsize=SMALL, color=INK2)
    ax.fill_between(xs, 0, hA, color=SHADE, lw=0, zorder=1)
    ax.plot(xs, hA, color=INK2, lw=1.3, zorder=2)
    ax.plot(xs, hB, color=INK, lw=1.8, zorder=3)
    ax.text(muA + sdA * 1.05, gauss(muA + sdA, muA, sdA) * sdB + 0.03, 'A', fontsize=BODY, color=INK2,
            ha='left', va='bottom')
    ax.text(muB - sdB * 1.1, gauss(muB - sdB, muB, sdB) * sdB + 0.06, 'A + B', fontsize=BODY, color=INK,
            ha='right', va='bottom')
    for mu, sd, col in ((muA, sdA, INK2), (muB, sdB, INK)):
        yv = gauss(mu + sd, mu, sd) * sdB
        ax.annotate('', xy=(mu - sd, yv), xytext=(mu + sd, yv),
                    arrowprops=dict(arrowstyle='<->', color=col, lw=1.0, shrinkA=0, shrinkB=0))
        ax.text(mu, yv - 0.04, 'spread', fontsize=SMALL, color=col, ha='center', va='top')
    yv = 1.07
    ax.add_patch(FancyArrowPatch((muA, yv), (muB, yv), arrowstyle='-|>', mutation_scale=9, color=INK, lw=1.2))
    for mu in (muA, muB):
        ax.plot([mu, mu], [yv - 0.06, yv + 0.06], color=INK, lw=1.0)
    ax.text((muA + muB) / 2, yv + 0.05, 'mean shift', fontsize=SMALL, color=INK, ha='center', va='bottom')
    yg = -0.2
    ax.annotate('', xy=(N, yg), xytext=(M, yg), arrowprops=dict(arrowstyle='|-|', color=INK2, lw=1.0,
                                                                    mutation_scale=2.5, shrinkA=0, shrinkB=0))
    ax.text((N + M) / 2, yg - 0.05, 'normal − model', fontsize=SMALL, color=INK2, ha='center', va='top')

    # 네 칸 열쇠: 아래 패널과 같은 축
    k = fig.add_axes([0.665, top - 0.19, 0.31, 0.145])
    k.set_xlim(-1, 1)
    k.set_ylim(-1, 1)
    k.add_patch(Rectangle((0, -1), 1, 1, facecolor=SHADE, edgecolor='none', zorder=0))
    k.axhline(0, color=LINE_REF, lw=LW_REF, ls=DASH)
    k.axvline(0, color=LINE_REF, lw=LW_REF, ls=DASH)
    style_axes(k)
    k.set_xticks([0])
    k.set_yticks([0])
    k.set_yticklabels(['1'])
    cells = {(0.5, 0.5): 'toward normal\nmore spread', (0.5, -0.5): 'toward normal\nless spread',
             (-0.5, 0.5): 'toward model\nmore spread', (-0.5, -0.5): 'toward model\nless spread'}
    for (cx, cy), t in cells.items():
        k.text(cx, cy, t, ha='center', va='center', fontsize=SMALL, linespacing=1.15, color=INK)
    k.set_xlabel('Mean shift ÷ (normal − model)', fontsize=BODY, color=INK, labelpad=1.5)
    k.set_ylabel('Variance ratio, A+B / A', fontsize=BODY, color=INK, labelpad=1.5)
    return ax, k


# ---------------------------------------------------------------- panels b–g: 실험마다 답
def draw_legend_row(fig, x0, y, x1, entries):
    rend = fig.canvas.get_renderer()
    fw = fig.bbox.width
    x = x0
    sw = 12 / 72 * fig.dpi / fw     # 견본 칸 너비(그림 비율)
    gap = 8 / 72 * fig.dpi / fw
    line_h = SMALL * 1.45 / 72 * fig.dpi / fig.bbox.height
    texts, place = [], []
    line = 0
    for color, label in entries:
        t = fig.text(0, y, label, fontsize=SMALL, color=INK, va='center')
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
        ax.set_xlabel('Mean shift toward normal ÷ (normal − model)', fontsize=BODY, color=INK, labelpad=2)
    if left:
        ax.set_ylabel('Variance ratio, A+B / A', fontsize=BODY, color=INK, labelpad=2)
    # 제목·범례 (그림 위). 출처·비교 수는 캡션으로
    top = by + H
    fig.text(cx - 0.085, top + 0.05, letter, fontsize=LETTER, fontweight='bold', color=INK, va='bottom')
    fig.text(cx - 0.045, top + 0.05, TITLE[spec['id']], fontsize=BODY, color=INK, va='bottom')
    q = {}
    for r in rows:
        q[quadrant(r)] = q.get(quadrant(r), 0) + 1
    _, leg_texts = draw_legend_row(fig, cx - 0.045, top + 0.025, 0.995, legend_entries(spec, colors))
    # 점: 바탕색 고리, 위 → 아래로(작은 분산비가 위에 오게)
    for r in sorted(rows, key=lambda z: -z['y']):
        a = ax.plot([r['x']], [r['y']], marker='o', ms=MARKER_PT, color=colors[r['B_added']], ls='',
                    zorder=3, path_effects=ring())[0]
        assert (float(a.get_xdata()[0]), float(a.get_ydata()[0])) == (r['x'], r['y'])
        assert xl[0] < r['x'] < xl[1] and yl[0] < r['y'] < yl[1]
    # 네 칸의 비교 수: 그림 밖 오른쪽, 패널 a 열쇠와 같은 배치의 2×2 (점을 가리지 않게)
    g = fig.add_axes([cx + W + 0.015, by + H * 0.25, 0.065, H * 0.5])
    g.set_xlim(0, 2)
    g.set_ylim(0, 2)
    g.add_patch(Rectangle((1, 0), 1, 1, facecolor=SHADE, edgecolor='none', zorder=0))
    g.axhline(1, color=LINE_REF, lw=LW_REF, ls=DASH)
    g.axvline(1, color=LINE_REF, lw=LW_REF, ls=DASH)
    g.set_xticks([])
    g.set_yticks([])
    for sp in g.spines.values():
        sp.set_visible(True)
        sp.set_color(INK)
        sp.set_linewidth(LW_AXIS)
    for key, (gx, gy) in {'up_left': (0.5, 1.5), 'up_right': (1.5, 1.5), 'down_left': (0.5, 0.5),
                          'down_right': (1.5, 0.5)}.items():
        g.text(gx, gy, str(q.get(key, 0)), ha='center', va='center', fontsize=SMALL, color=INK)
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
    col_x = [0.11, 0.59]
    block_top = [0.683, 0.441, 0.199]   # 각 행 그림 상자 위끝
    W, H = 0.31, 0.142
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
        meta[sid] = dict(panel='bcdefg'[i], points=len(rows), quadrants=q, contrasts=len(pair_set),
                         outcomes=len(spec['endpoints']),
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
    stem = 'fig6_main_v6'
    outputs = {}
    for ext in ('pdf', 'svg', 'png'):
        fig.savefig(OUT / f'{stem}.{ext}', dpi=300)
        outputs[f'{stem}.{ext}'] = hashlib.sha256((OUT / f'{stem}.{ext}').read_bytes()).hexdigest()
    plt.close(fig)
    write_csv(OUT / f'{stem}_plot_data.csv', all_rows)
    (OUT / 'metadata.json').write_text(json.dumps(dict(
        palette='_figstyle C_BLUE, C_VERM, C_GREEN (original Figure 6 blue/red, user-chosen); dataviz validate_palette.js --pairs all on #ffffff: lightness band FAIL (#25498A 0.415), CVD worst dE 9.0, normal/contrast/chroma PASS',
        fonts_pt=dict(letter=LETTER, body=BODY, small=SMALL), marker_pt=MARKER_PT,
        size_mm=SIZE_MM, sets=meta, outputs=outputs), indent=2, ensure_ascii=False) + '\n')
    cap_lines = ['# Figure 6 caption draft (v6, generated)', '',
                 '(a) Schematic, not data: A and A+B distributions between the normal-control and disease-model means, '
                 'and the four regions that each comparison falls into. '
                 '(b–g) Each point is one outcome-specific comparison between A and A+B at the same nominal dose of A. '
                 'Horizontal: (mean A+B − mean A) ÷ (mean normal − mean model), all from the same table; positive values '
                 'are a shift in the normal-minus-model direction, not necessarily a smaller distance from the normal mean. '
                 'Vertical: reported sample variance ratio, A+B / A, log scale; printed s read as SD. Grey: shift toward '
                 'normal with a variance ratio below 1. Colour: herb added (B). Boxes at right: number of comparisons in each '
                 'region (points on a reference line are counted in none). Axis ranges differ by panel. Outcomes and '
                 'contrasts share animals and groups; points are not independent experiments.', '']
    for sid in rmo.ORDER:
        v = meta[sid]
        line = v['quadrants'].get('line', 0)
        spec = specs[sid]
        cap_lines.append(f"- ({v['panel']}) {SOURCE[sid]}: {v['contrasts']} A vs A+B contrasts × {v['outcomes']} outcomes "
                         f"= {v['points']} comparisons" + (f"; {line} on a reference line" if line else '') + '.')
    (OUT / f'{stem}_caption.md').write_text('\n'.join(cap_lines) + '\n', encoding='utf-8')
    for k, v in meta.items():
        print(v['panel'], k, v['quadrants'], v['colours'])


if __name__ == '__main__':
    main()
