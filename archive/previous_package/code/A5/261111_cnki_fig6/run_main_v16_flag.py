"""Figure 6 15판 + 금작근(e) 표7·표11 점을 세모로 표시한 확인용 판 (261112).

run_main_v15.py 를 복사해 바꿨다. 사용자 261112 「문제가 되는 애들을 figure에서 세모로 해서 표시한 버전을 보여줘」.
표7(CD68·iNOS, 제목 n=10 이 생존 rats 수 초과, 분석 단위 미기재) ▲, 표11(OPN·TGF-β1 mRNA, 제목 n=8, P 역산 n=7) ▼.
근거: check_nie_n_from_p.py, results/runs/2611/261111_cnki_fig6/nie_n_explained/n_from_anova_p.csv.

--- 15판 이전 설명 ---
Figure 6 본문 시안 10판: 네 칸 상자를 더한 본초마다 하나씩 나란히 (261112).

run_main_v9.py 를 복사해 바꿨다. 사용자 261112 「기존에는 G1, G2를 비교하면 황련이 추가되었을 때 이렇게 되는구나
이런 느낌이 있었잖아」 → 상자를 더한 본초별로 나누는 안 → 「기존 버전과 나란히 둔 버전 모두 보여줘봐」.
상자 머리에 그 본초 색 점, 상자 한 변 0.045(정사각형). c 의 상자 셋이 들어가도록 패널 폭 W 0.30→0.23, 상자 한 변 0.05.
상자 위 「contrasts / outcomes / n」은 패널 전체 값 그대로.

--- 9판 설명 ---
Figure 6 본문 시안 9판: b 의 도인 세 용량을 빈 원·반 채운 원·채운 원으로 (261112).

run_main_v8.py 를 복사해 바꿨다. 사용자 261112 「세 단계면 원 반만 채워진 원 빈 원 이렇게 해서 해줘」.
b(도인+대황)에서 대황을 더한 비교의 A 인 도인 0.16·0.32·1.6 g/kg/day 를 빈 원·아래 반 채운 원·채운 원으로.
data.SETS 의 A 셋째 칸('none'/'bottom'/'full', 2판에서 이미 정한 값)을 그대로 쓴다. 대황 0.32 단일 용량은 채운 원.
범례: 세 용량 패널은 Low/Mid/High A dose, 두 용량 패널(f, g)은 Low/High A dose.

--- 8판 설명 ---
Figure 6 본문 시안 8판: 채움 = A 용량(기존 Figure 6 규칙), 패널마다 n, 점검 속 빈 원은 뺌 (261112).

run_main_v7.py 를 복사해 바꿨다. 사용자 261112: 점검 표식은 「그 숫자를 우리가 표시하는 건 핵심이 아닐 듯」,
「특이한걸 새로 그리려 하지 말고, figure6에서 원래 있던 것을 제안해줘」 → 제안 중 둘을 「적용해 보자」·「적용하자」.
1. 채움 = A 용량: 기존 Figure 6(261031_cui_target_regions/run_figure.py:22-27)처럼 낮은 용량 빈 기호, 높은 용량 채운 기호.
   A 용량이 둘인 실험만: f(당귀 2·4×, 홍화 6·10×), g(당귀 1·2×). data.SETS 의 A 셋째 칸('none'/'full')을 쓴다.
   b 의 도인은 0.16·0.32·1.6 세 단계라 둘로 나눌 수 없어 모두 채움(캡션에 밝힘). c, d, e 는 A 용량이 하나라 모두 채움.
2. 상자 위 셋째 줄 「n = …」: effects.csv 의 nA·nAB(그 패널 점들의 값 범위).
3. 7판의 회색 칸 점검 속 빈 원과 그 범례는 뺌(점검은 보충표로). 속 빈 원은 이제 낮은 A 용량만 뜻한다.

--- 7판 설명 ---
Figure 6 본문 시안 7판: 6판에 점검 표식(속 빈 원)과 패널마다 비교 쌍 수·지표 수를 더함 (261112).

run_main_v6.py 를 복사해 두 가지만 더했다. 사용자 261112 「ㅇㅇ 권고대로 넣어줘」(검토
08_Reviews/Review 261111 Figure 6 본문 배치와 가로축.md:64,66 의 두 권고를 본문에 반영하는 방식):
1. 속 빈 원: 회색 칸 점 중 audit_points.py 점검에 걸린 5개(SD 인쇄 반올림만으로 분산비 범위가 4배를 넘거나
   [ROUND_FACTOR, audit_points.py:35,92], A 또는 A+B 의 변동계수가 같은 표 열 중앙값의 3배 초과·1/3 미만
   [CV_FACTOR, :36,83-84]). 위치는 보고값 그대로. 회색 칸 밖의 점검 점(34개)은 표시하지 않고 보충표로.
   범례는 걸린 점이 있는 패널에만 속 빈 회색 견본으로.
2. 네 칸 상자 위에 「N contrasts / M outcomes」: 한 패널의 점들이 같은 군·동물을 나눠 쓴다는 것을 보이게
   (모양·G 글자 대신; 점 수십 개에 모양을 섞으면 색 구별이 흐려짐). 공간을 내려 패널 폭 W 0.31→0.30,
   상자 위치를 조금 내림.

--- 6판 설명 ---
Figure 6 본문 시안 6판: 5판의 점 색 앞 두 칸을 원래 Figure 6 의 색으로 (261112).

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

OUT = ROOT / 'results/runs/2611/261111_cnki_fig6/main_v16_flag'
FLAG_MARKER = {('jinquegen_shenxiao_nie2022', '表7'): '^', ('jinquegen_shenxiao_nie2022', '表11'): 'v'}
SERIES = [C_BLUE, C_VERM, C_GREEN]
SURFACE, INK, INK2 = C_WHITE, C_BLACK, C_REPORT_GREY
LINE_REF = C_REPORT_IDENTITY
SHADE = FURUTACHI_FIG2_COLORS['selectivity_region']
DASH = (0, (3, 2))
LW_AXIS, LW_REF = 1.2, 1.1
SIZE_MM = (183, 247)
LETTER, BODY, SMALL = 12, 10, 9
MARKER_PT = 4.3
BOX_EW = 1.8      # 본초 색 상자 테두리(pt): 검은 축선 1.2 와 구별되게 굵게
HOLLOW_EW = 1.0   # 점 테두리(pt) = 기존 Figure 6 MARKER_EDGE_PT (261031_cui_target_regions/run_figure.py:29)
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


TWO_DOSE = ('danggui_honghua_jin2017_rat', 'danggui_honghua_jin2017_mouse')   # A 용량이 둘인 실험
DOSE_FILL = TWO_DOSE + ('taoren_dahuang_yan2017',)                              # + 도인 세 용량


def fill_state(r, spec):
    """A 용량 → 'none'(낮음)·'bottom'(가운데, 도인만)·'full'(높음 또는 단일 용량). 기존 Figure 6 채움 규칙."""
    return spec['A'][r['group_A']][2] if spec['id'] in DOSE_FILL else 'full'


def hollow(r, spec):
    return fill_state(r, spec) != 'full'


def marker_fill(state, c):
    """빈 원은 바탕색으로 채우고, 반 채운 원은 아래 반 = 본초 색, 위 반 = 바탕색."""
    if state == 'bottom':
        return dict(fillstyle='bottom', markerfacecolor=c, markerfacecoloralt=SURFACE)
    return dict(fillstyle='full', markerfacecolor=SURFACE if state == 'none' else c)


def marker_layers(state, c):
    """바탕색 고리는 온전한 원에만 두른다. 반 채운 원은 고리 두른 빈 원 위에 고리 없는 반쪽을 겹친다
    (반쪽에 고리를 두르면 가운데 경계에도 흰 줄이 생김)."""
    if state == 'bottom':
        return [dict(path_effects=ring(), **marker_fill('none', c)), dict(**marker_fill('bottom', c))]
    return [dict(path_effects=ring(), **marker_fill(state, c))]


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
    for color, label, *rest in entries:
        t = fig.text(0, y, label, fontsize=SMALL, color=INK, va='center')
        w = t.get_window_extent(rend).width / fw
        if x > x0 and x + sw + w > x1:
            line += 1
            x = x0
        st = rest[0] if rest else 'full'
        mk = rest[1] if len(rest) > 1 else 'o'
        place.append((color, t, x, line, {True: 'none', False: 'full'}.get(st, st), mk))
        texts.append(t)
        x += sw + w + gap
    y += line * line_h / 2          # 두 줄이 되면 위로 반 줄 올려 그림 위끝과 띄운다
    for color, t, xx, ln, st, mk in place:
        yy = y - ln * line_h
        for kw in marker_layers(st, color):
            fig.lines.append(plt.Line2D([xx + sw * 0.35], [yy], marker=mk, ms=MARKER_PT, color=color, ls='',
                                        markeredgewidth=HOLLOW_EW, transform=fig.transFigure, figure=fig, **kw))
        t.set_position((xx + sw, yy))
    y -= line * line_h
    return y, texts


# 지표별 n (표에 인쇄된 값 그대로, 해석 없이). 근거: data.py 각 실험의 n 문구, Nie2022 학위논문 표2(n 7)·표7(n=10)·표9(n=4)·표11(n=8).
# 표7·표11 의 n 은 단위가 원문에 없다(261111b §「틀렸거나 과했던 지적」①) → 「animals」라 부르지 않는다.
N_DETAIL = {
    'huangqi_gegen_liu2014_2017': 'n = 3 for mRNA and protein ratios to β-actin (Liu Ye, Tables 8–9) and 11 for all other outcomes.',
    'jinquegen_shenxiao_nie2022': 'n = 4 for Western blot ratios, 7 for body weight, fasting glucose, urine microalbumin, BUN and '
                                  'creatinine, 8 for mRNA and 10 for CD68 and iNOS staining.',
}


def draw_experiment(fig, box, spec, rows, pair_set, colors, letter, left, bottom):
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
    entries = legend_entries(spec, colors)
    n_flag = sum(hollow(r, spec) for r in rows)
    if n_flag:
        if any(fill_state(r, spec) == 'bottom' for r in rows):
            entries += [(INK2, 'Low A dose', 'none'), (INK2, 'Mid A dose', 'bottom'), (INK2, 'High A dose', 'full')]
        else:
            entries += [(INK2, 'Low A dose', 'none'), (INK2, 'High A dose', 'full')]
    flagged = sorted({FLAG_MARKER[(spec['id'], r['table'])] for r in rows if (spec['id'], r['table']) in FLAG_MARKER})
    if flagged:
        entries += [(INK2, 'Table 7', 'full', '^'), (INK2, 'Table 11', 'full', 'v')]
    x1 = 0.495 if left else 0.995     # 왼쪽 열 범례는 오른쪽 열 패널 문자(0.505) 앞에서 줄을 바꾼다
    _, leg_texts = draw_legend_row(fig, cx - 0.045, top + 0.025, x1, entries)
    fig.canvas.draw()
    for t in leg_texts:
        assert t.get_window_extent(fig.canvas.get_renderer()).x1 / fig.bbox.width <= x1 + 0.002, t.get_text()
    # 점: 바탕색 고리, 위 → 아래로(작은 분산비가 위에 오게)
    for r in sorted(rows, key=lambda z: -z['y']):
        c = colors[r['B_added']]
        for kw in marker_layers(fill_state(r, spec), c):
            a = ax.plot([r['x']], [r['y']], marker=FLAG_MARKER.get((spec['id'], r['table']), 'o'), ms=MARKER_PT, color=c, ls='',
                        markeredgewidth=HOLLOW_EW, zorder=3, **kw)[0]
        assert (float(a.get_xdata()[0]), float(a.get_ydata()[0])) == (r['x'], r['y'])
        assert xl[0] < r['x'] < xl[1] and yl[0] < r['y'] < yl[1]
    # 네 칸의 비교 수: 그림 밖 오른쪽, 패널 a 열쇠와 같은 배치의 2×2 (점을 가리지 않게)
    # 네 칸 상자를 더한 본초마다 하나씩 나란히. 기존 Figure 6 의 G 짝 읽기(「황련을 더하면 이렇다」)를
    # 패널 단위로 대신한다. 11판: 상자 머리의 색 점을 빼고 상자 테두리를 그 본초 색으로, 빈 높이만큼 상자를 키움.
    BW = 0.053                                    # 상자 폭(그림 폭 비율) = c 의 세 상자가 오른쪽 끝에 닿는 최대
    BH = H * 0.5                                  # 12판: 높이·위치를 9판 상자(run_main_v9.py:325,329)와 같게
    GAP = 0.004
    herbs = list(colors)
    group_w = len(herbs) * BW + (len(herbs) - 1) * GAP
    # 13판: 상자 묶음을 산점도 오른쪽 끝과 열 오른쪽 끝 사이 가운데에 (상자 1·2개 패널이 왼쪽에 붙지 않게)
    lo, hi = cx + W + 0.008, (0.497 if left else 0.995)
    gx0 = (lo + hi - group_w) / 2
    assert gx0 >= lo - 1e-9, (spec['id'], gx0, lo)
    yb = by + H * 0.12
    for j, h in enumerate(herbs):
        qh = {}
        for r in rows:
            if r['B_added'] == h:
                qh[quadrant(r)] = qh.get(quadrant(r), 0) + 1
        x0 = gx0 + j * (BW + GAP)
        g = fig.add_axes([x0, yb, BW, BH])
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
    tx = fig.text(gx0 + group_w / 2, by + H * 0.66, f'{len(pair_set)} contrasts\n{len(spec["endpoints"])} outcomes\n{n_txt}',
             ha='center', va='bottom', fontsize=SMALL, color=INK, linespacing=1.2)
    assert gx0 + group_w <= (0.497 if left else 0.995), (spec['id'], gx0 + group_w)
    fig.canvas.draw()
    assert tx.get_window_extent(fig.canvas.get_renderer()).x0 / fig.bbox.width >= cx + W, spec['id']   # 글자가 산점도를 덮지 않음
    assert sum(sum(v.values()) for v in q_by_herb.values()) == len(rows)
    return ax, q, leg_texts, n_flag, n_txt, q_by_herb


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
    W, H = 0.23, 0.142
    all_rows, meta = [], {}
    for i, sid in enumerate(rmo.ORDER):
        spec = specs[sid]
        rows, _, pair_set, _, _ = rmo.prepare(spec, cells, pairs, flags)
        b_used = [h for h in spec['herbs'] if any(r['B_added'] == h for r in rows)]
        colors = {h: SERIES[spec['herbs'].index(h)] for h in b_used}   # 실험 안 본초 순서 = 색 칸
        cx = col_x[i % 2]
        top = block_top[i // 2]
        _, q, _, n_flag, n_txt, q_by_herb = draw_experiment(fig, [cx, top - H, W, H], spec, rows, pair_set, colors, 'bcdefg'[i],
                                  left=i % 2 == 0, bottom=i >= 4)
        assert sum(q.values()) == len(rows)
        meta[sid] = dict(panel='bcdefg'[i], points=len(rows), quadrants=q, contrasts=len(pair_set), lower_dose_open=n_flag, n_per_group=n_txt, quadrants_by_herb={NAME[h]: v for h, v in q_by_herb.items()},
                         outcomes=len(spec['endpoints']),
                         colours={NAME[h]: c for h, c in colors.items()}, x_limits=rmo.panel_lims(rows)[0],
                         y_limits=rmo.panel_lims(rows)[1])
        for r in rows:
            all_rows.append(dict(set=sid, panel='bcdefg'[i], table=r['table'], endpoint=r['endpoint'],
                                 group_A=r['group_A'], group_AB=r['group_AB'], B_added=NAME[r['B_added']],
                                 x_mean_shift_over_gap=r['x'], variance_ratio=r['y'], quadrant=quadrant(r), A_dose=spec['A'][r['group_A']][0], A_dose_fill=fill_state(r, spec), nA=r['nA'], nAB=r['nAB'],
                                 colour=colors[r['B_added']]))
    assert len(all_rows) == 263, len(all_rows)
    assert all((v['lower_dose_open'] > 0) == (k in DOSE_FILL) for k, v in meta.items())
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
    stem = 'fig6_main_v16_flag'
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
    cap_lines = ['# Figure 6 caption draft (v15, generated)', '',
                 '(a) Schematic, not data: A and A+B distributions between the normal-control and disease-model means, '
                 'and the four regions that each comparison falls into. '
                 '(b–g) Each point is one outcome-specific comparison between A and A+B at the same nominal dose of A. '
                 'Horizontal: (mean A+B − mean A) ÷ (mean normal − mean model), all from the same table; positive values '
                 'are a shift in the normal-minus-model direction, not necessarily a smaller distance from the normal mean. '
                 'Vertical: reported sample variance ratio, A+B / A, log scale; printed s read as SD. Grey: shift toward '
                 'normal with a variance ratio below 1. Colour: herb added (B). Fill: dose of A, as in the original Figure 6 '
                 '(open, low; half-filled, middle; filled, high or single dose): (b) Taoren 0.16, 0.32 and 1.6 g/kg/day '
                 '(Dahuang, single dose); (f) Danggui 2× and 4×, Honghua 6× and 10×; (g) Danggui 1× and 2× the '
                 'clinical-equivalent dose; (c–e) one dose of each A. Boxes at right, one per added herb (frame in its colour): number of comparisons in each region (points on a reference line are counted in none); '
                 'above each box, the number of A vs A+B contrasts, of outcomes, and n per group as printed in each table (minimum–maximum where outcomes differ; see below). Comparisons within a panel share '
                 'groups and animals, so points are not independent experiments. Axis ranges differ by panel.', '']
    for sid in rmo.ORDER:
        v = meta[sid]
        line = v['quadrants'].get('line', 0)
        spec = specs[sid]
        cap_lines.append(f"- ({v['panel']}) {SOURCE[sid]}: {v['contrasts']} A vs A+B contrasts × {v['outcomes']} outcomes "
                         f"= {v['points']} comparisons" + (f"; {line} on a reference line" if line else '') + '.'
                         + (f" {N_DETAIL[sid]}" if sid in N_DETAIL else ''))
    (OUT / f'{stem}_caption.md').write_text('\n'.join(cap_lines) + '\n', encoding='utf-8')
    for k, v in meta.items():
        print(v['panel'], k, v['quadrants'], v['colours'])


if __name__ == '__main__':
    main()
