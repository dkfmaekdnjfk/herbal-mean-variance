"""Figure 6 본문 시안 2판 읽는 법: 그림을 단계마다 다시 보여 주고, 설명하는 부분에 빨간 상자를 친 HTML (261112).

새로 썼다(그림을 바꾸지 않고 설명만 덧붙임). 가져온 것:
- run_main_overview.main() 을 그대로 실행해 같은 그림을 만들고(출력은 임시 폴더), 닫기 직전의 figure 에서
  제목·축·눈금·범례 항목·점의 픽셀 위치를 읽는다. 상자는 눈대중이 아니라 이 좌표로 놓는다.
- 임시 폴더의 PNG 가 main_overview/fig6_main_overview_draft.png 와 픽셀까지 같은지 단언한 뒤, 원래 PNG 를 HTML 에 넣는다.
- 예시 숫자는 그림 자료(_plot_data.csv)와 점검 표(point_audit/point_flags.csv)에서 읽는다(손으로 옮겨 적지 않음).
방식: 메모리 「상자 친 그림으로 설명」(annotate_li2025_tables.py 와 같은 생각: 원본을 잘라 빨간 상자 + 옆 설명).
실행: /tmp/cui_figure_overview_env/bin/python code/scripts/261111_cnki_fig6/explain_overview.py
출력: results/runs/2611/261111_cnki_fig6/main_overview/fig6_main_overview_draft_explained.html
"""
import base64
import csv
import html
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_main_overview as rmo  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

OUT_DIR = rmo.OUT
PNG = OUT_DIR / 'fig6_main_overview_draft.png'
HTML_OUT = OUT_DIR / 'fig6_main_overview_draft_explained.html'
FLAGS = rmo.FLAGS
PLOT_DATA = OUT_DIR / 'fig6_main_overview_draft_plot_data.csv'


# ---------------------------------------------------------------- 1. 같은 그림을 다시 만들고 figure 를 붙잡는다
def rebuild():
    captured = {}
    real_close = plt.close
    tmp = Path(tempfile.mkdtemp(prefix='fig6_explain_'))
    rmo.OUT = tmp
    plt.close = lambda fig=None: captured.setdefault('fig', fig)
    try:
        rmo.main()
    finally:
        plt.close = real_close
        rmo.OUT = OUT_DIR
    a = np.asarray(Image.open(tmp / PNG.name))
    b = np.asarray(Image.open(PNG))
    assert a.shape == b.shape and (a == b).all(), '다시 만든 그림이 저장된 PNG 와 다르다'
    return captured['fig'], b.shape


fig, (IMG_H, IMG_W, _) = rebuild()
fig.canvas.draw()
REND = fig.canvas.get_renderer()
S = 300 / fig.dpi
FH = fig.bbox.height


def px(b, pad=0):
    """matplotlib 화면 상자 → PNG 픽셀 (x, y, w, h), 위가 0."""
    return [b.x0 * S - pad, (FH - b.y1) * S - pad, b.width * S + 2 * pad, b.height * S + 2 * pad]


def union(*rs, pad=0):
    x0 = min(r[0] for r in rs); y0 = min(r[1] for r in rs)
    x1 = max(r[0] + r[2] for r in rs); y1 = max(r[1] + r[3] for r in rs)
    return [x0 - pad, y0 - pad, x1 - x0 + 2 * pad, y1 - y0 + 2 * pad]


def ext(artist, pad=0):
    return px(artist.get_window_extent(REND), pad)


panels = [ax for ax in fig.axes if ax.get_yscale() == 'log']
legends = [fig.axes[fig.axes.index(ax) + 1] for ax in panels]
assert len(panels) == 6
P = dict(zip('abcdef', panels))
L = dict(zip('abcdef', legends))


def plot(k, pad=0):
    return px(P[k].bbox, pad)


def title(k, pad=6):
    return union(*[ext(t) for t in P[k].texts[:2]], pad=pad)


def sub(k, pad=6):
    return ext(P[k].texts[2], pad)


def yticks(k, pad=6):
    return union(*[ext(t) for t in P[k].get_yticklabels() if t.get_text()], pad=pad)


def xticks(k, pad=6):
    return union(*[ext(t) for t in P[k].get_xticklabels() if t.get_text()], pad=pad)


def xtick(k, label, pad=8):
    t = [t for t in P[k].get_xticklabels() if t.get_text() == label]
    assert t, (k, label)
    return ext(t[0], pad)


def ylabel(k, pad=6):
    return ext(P[k].yaxis.label, pad)


def xlabel(k, pad=6):
    return ext(P[k].xaxis.label, pad)


def data_px(k, x, y):
    X, Y = P[k].transData.transform((x, y))
    return X * S, (FH - Y) * S


def data_box(k, x0, y0, x1, y1, pad=0):
    ax0, ay0 = data_px(k, x0, y0)
    ax1, ay1 = data_px(k, x1, y1)
    return [min(ax0, ax1) - pad, min(ay0, ay1) - pad, abs(ax1 - ax0) + 2 * pad, abs(ay1 - ay0) + 2 * pad]


def shade(k):
    xl, yl = P[k].get_xlim(), P[k].get_ylim()
    return data_box(k, 0, yl[0], xl[1], 1)


def hline(k, pad=10):
    xl = P[k].get_xlim()
    return data_box(k, xl[0], 1, xl[1], 1, pad)


def vline(k, pad=10):
    yl = P[k].get_ylim()
    return data_box(k, 0, yl[0], 0, yl[1], pad)


def point(k, x, y, r=34):
    cx, cy = data_px(k, x, y)
    return [cx - r, cy - r, 2 * r, 2 * r]


MK = 9 * fig.dpi / 72 * S   # 범례 기호 너비(draw_legend 의 mk)


def legend_items(k):
    """범례 글자 → (글, 상자). 항목 상자는 왼쪽 기호까지 넣는다. 머리말은 x = 0."""
    out = []
    for t in L[k].texts:
        r = ext(t)
        head = t.get_position()[0] == 0
        if not head:
            r = [r[0] - MK, r[1], r[2] + MK, r[3]]
        out.append((t.get_text(), r, head))
    return out


def legend_item(k, text, pad=5):
    hits = [r for s, r, h in legend_items(k) if s == text and not h]
    assert len(hits) == 1, (k, text, [s for s, _, _ in legend_items(k)])
    return union(hits[0], pad=pad)


def legend_line(k, i, pad=6):
    """i 번째 줄(0 색, 1 채움, 2 모양): 그 머리말부터 다음 머리말 앞까지의 모든 글자."""
    items = legend_items(k)
    heads = [j for j, (_, _, h) in enumerate(items) if h]
    lo = heads[i]
    hi = heads[i + 1] if i + 1 < len(heads) else len(items)
    return union(*[r for _, r, _ in items[lo:hi]], pad=pad)


def legend(k, pad=8):
    return union(*[r for _, r, _ in legend_items(k)], pad=pad)


def label(k, text, pad=6):
    hits = [ext(t, pad) for t in P[k].texts[3:] if t.get_text() == text]
    assert hits, (k, text)
    return hits


def block(k, pad=24):
    """패널 하나 전체(글자·제목·소제목·그림·눈금·축 이름·범례)."""
    parts = [title(k, 0), sub(k, 0), plot(k), yticks(k, 0), xticks(k, 0), legend(k, 0)]
    if P[k].yaxis.label.get_text():
        parts.append(ylabel(k, 0))
    if P[k].xaxis.label.get_text():
        parts.append(xlabel(k, 0))
    return union(*parts, pad=pad)


def footer(pad=8):
    return ext(fig.texts[0], pad)


# ---------------------------------------------------------------- 2. 예시 숫자 (자료에서 읽음)
def read(path):
    with open(path, encoding='utf-8') as f:
        return list(csv.DictReader(f))


PD = read(PLOT_DATA)
FL = read(FLAGS)


def row(panel, endpoint, gA, gAB):
    hit = [r for r in PD if r['panel'] == panel and r['endpoint'] == endpoint and r['group_A'] == gA and r['group_AB'] == gAB]
    assert len(hit) == 1, (panel, endpoint, gA, gAB, len(hit))
    r = hit[0]
    return r, float(r['x_scaled_mean_change']), float(r['variance_ratio'])


def flag(endpoint, gA, gAB):
    hit = [f for f in FL if f['endpoint'] == endpoint and f['group_A'] == gA and f['group_AB'] == gAB]
    assert len(hit) == 1, (endpoint, gA, gAB)
    return hit[0]


esr, esr_x, esr_y = row('a', 'ESR', 'PS (1)', 'PS-RRR (1:5, 6)')
assert esr['grey'] == '1' and esr['fill'] == 'open' and esr['shape'] == 'o' and esr['colour'] == rmo.SERIES[1]
mA, mAB, N, M = (float(esr[k]) for k in ('mA', 'mAB', 'normal_mean', 'model_mean'))
sA, sAB = float(esr['sdA']), float(esr['sdAB'])
assert abs((mAB - mA) / (N - M) - esr_x) < 1e-9 and abs((sAB / sA) ** 2 - esr_y) < 1e-9

c4, c4_x, c4_y = row('b', 'C4', '栀子组', '栀子黄柏组')
c4f = flag('C4', '栀子组', '栀子黄柏组')
c3, c3_x, c3_y = row('b', 'C3', '栀子组', '栀子甘草组')
c3f = flag('C3', '栀子组', '栀子甘草组')
assert c4['flag_sd_rounding'] == '1' and c3['flag_sd_rounding'] == '1' and c3['grey'] == '1'
g1, g1_x, g1_y = row('c', 'GLUT-4', '黄芪组', '黄芪葛根汤组')
g1f = flag('GLUT-4', '黄芪组', '黄芪葛根汤组')
assert g1['flag_single_group_cv'] == '1'
nie = [r for r in PD if r['panel'] == 'd' and r['flag_n_unit_not_printed'] == '1']
assert len(nie) == 8
# 패널 b 에서 분산비가 정확히 1 이고 반올림 표식이 붙은 점
b_one = [r for r in PD if r['panel'] == 'b' and abs(float(r['variance_ratio']) - 1) < 1e-9]
b_one_round = [r for r in b_one if r['flag_sd_rounding'] == '1']
meta = {k: dict(points=sum(r['panel'] == k for r in PD), grey=sum(r['panel'] == k and r['grey'] == '1' for r in PD))
        for k in 'abcdef'}


def f3(v):
    return f'{v:.2f}'


# ---------------------------------------------------------------- 3. 단계: (제목, 보이는 범위, [(번호, 상자, 배지 위치)], 오른쪽 글)
def item(n, text):
    return f'<li data-n="{n}"><span class="badge">{n}</span><div>{text}</div></li>'


def items(*xs):
    return '<ol class="items">' + ''.join(item(i + 1, t) for i, t in enumerate(xs)) + '</ol>'


def crop(r, pad=0):
    x, y, w, h = r
    x0, y0 = max(0, x - pad), max(0, y - pad)
    return [x0, y0, min(IMG_W, x + w + pad) - x0, min(IMG_H, y + h + pad) - y0]


STEPS = []

# 0. 전체
STEPS.append(dict(
    title='그림 전체: 실험 하나가 패널 하나',
    view=[0, 0, IMG_W, IMG_H],
    boxes=[(i + 1, block(k, 14), 'tl') for i, k in enumerate('abcdef')] + [(7, footer(), 'tl')],
    body='<p>여섯 패널이 모두 <b>같은 질문</b>을 서로 다른 실험에 던집니다. '
         '「A에 B를 더했을 때(A 용량은 그대로), 개체 사이 흔들림이 줄었나, 평균은 어느 쪽으로 움직였나」.</p>' + items(
        '<b>a</b> 도인(桃仁)과 대황(大黄), 쥐 혈어 모형 (Yan 2017).',
        '<b>b</b> 치자백피탕(栀子柏皮汤)을 세 약재로 나눈 것: 치자·황백·감초. 쥐 황달 모형 (Li Lei 2014 학위논문).',
        '<b>c</b> 황기(黄芪)와 갈근(葛根), 당뇨 쥐 (Liu Ye 2014, Liu Qian 2017. 같은 실험을 두 학위논문이 나눠 보고).',
        '<b>d</b> 금작근(金雀根)과 신소통락방(肾消通络方)의 나머지 약재, 당뇨병성 신증 쥐 (Nie 2022).',
        '<b>e</b> 당귀(当归)와 홍화(红花), 쥐 혈어 모형 (Jin 2017).',
        '<b>f</b> 당귀와 홍화, 생쥐 혈허 모형 (Jin 2017, 같은 학위논문의 다른 실험).',
        '맨 아래 각주: 두 축의 정의와 테두리 표시의 뜻. 아래 단계에서 하나씩 짚습니다.')))

# 1. 패널 하나의 구성
STEPS.append(dict(
    title='패널 하나의 구성 (패널 a로 보기)',
    view=crop(block('a', 30)),
    boxes=[(1, title('a'), 'tl'), (2, sub('a'), 'tl'), (3, plot('a', 4), 'tr'), (4, legend('a'), 'tl')],
    body=items(
        '패널 글자와 제목: 어떤 약재 조합, 어떤 동물 모형, 어떤 논문인지.',
        f'개수 줄. <code>6 contrasts × 10 outcomes = 60 points</code> 는 「A군 대 A+B군 비교 6개 × 측정 항목 10개 = 점 60개」입니다. '
        f'<code>shaded 31</code> 은 회색 칸에 든 점 수, <code>ratio ≤ 1/2: 12</code> 는 그중 분산이 절반 이하로 준 점 수입니다. '
        f'(자료 대조: 점 {meta["a"]["points"]}개, 회색 {meta["a"]["grey"]}개)',
        '그림 영역. <b>점 하나 = 한 표 안의 비교 하나(A군 대 A+B군) × 측정 항목 하나</b>. '
        '패널 a의 측정 항목 10개는 전혈 점도 4개(전단 속도 200·30·5·1/s), 적혈구 침강 속도(ESR), 적혈구 응집 지수, PT, APTT, TT, 피브리노겐입니다.',
        '범례 세 줄: 색, 채움, 모양이 각각 무엇을 뜻하는지. 뒤 단계에서 하나씩 봅니다.')))

# 2. 세로축
ka = 'a'
yl = P[ka].get_ylim()
xl = P[ka].get_xlim()
STEPS.append(dict(
    title='세로축: B를 더하자 흔들림이 줄었나',
    view=crop(union(plot(ka), ylabel(ka, 0), yticks(ka, 0), xticks(ka, 0)), 30),
    boxes=[(1, ylabel(ka), 'tl'), (2, yticks(ka), 'tl'), (3, hline(ka), 'tr'),
           (4, data_box(ka, xl[0], 1.08, xl[1], yl[1], -6), 'tr'), (5, data_box(ka, xl[0], yl[0], xl[1], 0.93, -6), 'br')],
    body=items(
        '<b>분산비 = (A+B군 SD ÷ A군 SD)²</b>. 같은 표에 인쇄된 두 군의 SD로 계산합니다. '
        '여기서 흔들림은 같은 처치를 받은 동물들 사이의 차이(개체차)입니다.',
        '로그 눈금이고 한 칸이 4배입니다. 1/4 은 분산이 1/4, 곧 SD가 절반이라는 뜻입니다. 16 은 SD가 4배.',
        '점선 1: 두 군의 흔들림이 같음.',
        '1 위: B를 더한 군이 <b>더</b> 흔들림.',
        '1 아래: B를 더한 군이 <b>덜</b> 흔들림. 연구 주장 「더하면 분산이 주는 조합이 있다」를 직접 보는 쪽입니다.')))

# 3. 가로축
ke = 'e'
STEPS.append(dict(
    title='가로축: 평균은 어느 방향으로, 얼마나 움직였나 (패널 e로 보기)',
    view=crop(union(plot(ke), xlabel(ke, 0), yticks(ke, 0), xticks(ke, 0), ylabel(ke, 0)), 30),
    boxes=[(1, xlabel(ke), 'bl'), (2, vline(ke), 'tl'), (3, xtick(ke, '1'), 'br'), (4, xtick(ke, '−1'), 'bl')],
    body=items(
        '<b>(A+B군 평균 − A군 평균) ÷ (정상군 평균 − 모델군 평균)</b>. 네 평균 모두 <b>같은 표</b>에서 가져옵니다. '
        '점도, 효소, mRNA처럼 단위가 다른 항목을 한 축에 놓으려고, 그 표의 「정상과 모델의 차이」를 1로 삼아 나눴습니다.',
        '점선 0: B를 더해도 평균이 그대로. 오른쪽이면 평균이 「모델에서 정상 쪽」 방향으로 움직였고, 왼쪽이면 반대(모델 쪽)로 움직였습니다.',
        '1: 정상과 모델의 차이만큼 정상 방향으로 움직였다는 뜻입니다.',
        '−1: 그만큼 모델 쪽으로 움직였습니다.'
        '<div class="note">주의: 출발점이 정상군이 아니라 <b>A군</b>입니다. 그래서 양수가 「정상에 더 가까워졌다」를 뜻하지는 않습니다. '
        'A군이 이미 정상 근처였다면 오른쪽으로 간 것이 정상을 지나친 것일 수 있습니다. '
        '양수인 203개 중 5개가 실제로 그렇습니다(EXP 261111b §12). 그래서 이 값을 회복의 정도로 읽지 않습니다.</div>')))

# 4. 회색 칸
STEPS.append(dict(
    title='회색 칸: 평균은 정상 쪽으로, 흔들림은 덜',
    view=crop(union(plot(ka), ylabel(ka, 0), yticks(ka, 0), xticks(ka, 0), sub(ka, 0)), 30),
    boxes=[(1, shade(ka), 'br'), (2, sub(ka), 'tl')],
    body=items(
        '<b>가로 &gt; 0 이고 세로 &lt; 1 인 칸</b>입니다. B를 더했더니 평균은 정상 방향으로 움직였고, 동물 사이 흔들림은 줄었습니다. '
        '초안의 효용 U = E[f] − λ·Var(f) 처럼 평균과 분산을 함께 보면, 두 쪽이 모두 좋아진 칸입니다.',
        '그 칸에 든 점 수가 소제목의 <code>shaded</code> 숫자입니다. 괄호 안은 분산이 절반 이하(세로 ≤ 1/2)인 점 수.'
        '<div class="note">회색 칸에 들었다고 그 점을 믿을 수 있다는 뜻은 아닙니다. 인쇄 자릿수나 튀는 SD 때문에 '
        '믿기 어려운 점은 테두리로 따로 표시합니다(뒤 단계).</div>')))

# 5. 점 하나 따라가기
esr_box = point(ka, esr_x, esr_y)
STEPS.append(dict(
    title='점 하나 따라가기: 패널 a의 ESR',
    view=crop(union(plot(ka), legend(ka, 0), yticks(ka, 0), xticks(ka, 0)), 30),
    boxes=[(1, esr_box, 'tr'), (2, legend_item(ka, 'RRR added'), 'tl'), (3, legend_item(ka, 'PS 0.16'), 'tl'),
           (4, legend_item(ka, 'PS 0.16+RRR 0.8'), 'bl')],
    body=items(
        f'이 점입니다. 항목은 적혈구 침강 속도(ESR, 높을수록 나쁨).'
        f'<table><tr><th>군</th><th>평균</th><th>SD</th></tr>'
        f'<tr><td>정상</td><td>{N:g}</td><td></td></tr><tr><td>모델</td><td>{M:g}</td><td></td></tr>'
        f'<tr><td>A = 도인 0.16 단독</td><td>{mA:g}</td><td>{sA:g}</td></tr>'
        f'<tr><td>A+B = 도인 0.16 + 대황 0.8</td><td>{mAB:g}</td><td>{sAB:g}</td></tr></table>'
        f'가로 = ({mAB:g} − {mA:g}) ÷ ({N:g} − {M:g}) = {mAB - mA:+.2f} ÷ {N - M:+.2f} = <b>{f3(esr_x)}</b>. '
        f'대황을 더해 평균이 정상 방향으로, 정상과 모델 차이의 {esr_x * 100:.0f}%만큼 움직였습니다.<br>'
        f'세로 = ({sAB:g} ÷ {sA:g})² = <b>{f3(esr_y)}</b>. 분산이 약 {esr_y * 100:.0f}%로 줄었습니다. 그래서 회색 칸입니다.',
        '<b>색 주황</b> = 더한 본초 B가 대황.',
        '<b>빈 기호</b> = A(도인 단독)의 용량이 0.16 g/kg/일(이 패널의 가장 낮은 용량).',
        '<b>동그라미</b> = 비교한 A+B군이 「도인 0.16 + 대황 0.8」.'
        '<div class="note">원표: Yan 2017 表2. 숫자는 그림 자료 '
        '<code>fig6_main_overview_draft_plot_data.csv</code> 에서 읽었습니다.</div>')))

# 6. 색
STEPS.append(dict(
    title='색 = 더한 본초 B',
    view=crop(union(plot(ka), legend(ka, 0)), 30),
    boxes=[(1, legend_item(ka, 'RRR added'), 'tl'), (2, legend_item(ka, 'PS added'), 'tl')],
    body=items(
        '<b>주황 = 대황을 더함.</b> 출발점 A가 도인 단독군(용량 0.16, 0.32, 1.6)이고, 여기에 대황을 넣은 배합군과 비교했습니다. 비교 4개.',
        '<b>파랑 = 도인을 더함.</b> 출발점 A가 대황 단독군(0.32)이고, 여기에 도인을 넣은 배합군과 비교했습니다. 비교 2개.'
        '<div class="note">색은 <b>패널 안에서만</b> 뜻이 있습니다. 파랑이 a에서는 도인, c에서는 황기, d에서는 금작근, '
        'f에서는 홍화입니다. e에서는 홍화가 주황이라, 같은 홍화가 e와 f에서 다른 색입니다. 읽기 어렵게 만드는 부분입니다.</div>')))

# 7. 채움
STEPS.append(dict(
    title='채움 = A의 용량',
    view=crop(union(plot(ka), legend(ka, 0)), 30),
    boxes=[(1, legend_line(ka, 1), 'tl')],
    body=items(
        '빈 기호 = 도인 0.16, 아래 반만 채움 = 도인 0.32, 꽉 채움 = 도인 1.6 또는 대황 0.32 (단위 g/kg/일, 생약량). '
        '꽉 채운 기호가 두 가지 A를 함께 뜻하지만, 색으로 갈립니다: 주황이면 A가 도인 1.6, 파랑이면 A가 대황 0.32.'
        '<div class="note">b, c, d는 A군마다 용량이 하나뿐이라 모든 기호가 꽉 채워져 있습니다. 그 패널의 채움 줄은 정보가 없습니다.</div>')))

# 8. 모양
dia = row('a', 'ESR', 'PS (2)', 'PS-RRR (1:1, 4)')
dia2 = row('a', 'ESR', 'RRR (2)', 'PS-RRR (1:1, 4)')
STEPS.append(dict(
    title='모양 = 어느 A+B군과 비교했나',
    view=crop(union(plot(ka), legend(ka, 0)), 30),
    boxes=[(1, legend_line(ka, 2), 'tl'), (2, point(ka, dia[1], dia[2]), 'tl'), (3, point(ka, dia2[1], dia2[2]), 'tr')],
    body=items(
        '○ △ ◇ ▽ 가 배합군 네 개입니다. 모양은 패널 안에서만 뜻이 있습니다.',
        f'같은 마름모(도인 0.32 + 대황 0.32)를 <b>두 출발점</b>과 비교할 수 있습니다. 이 점은 주황·반 채움: A = 도인 0.32 단독, 더한 것 = 대황. '
        f'(ESR, 가로 {f3(dia[1])}, 세로 {f3(dia[2])})',
        f'이 점은 파랑·꽉 채움: 같은 배합군을 A = 대황 0.32 단독과 비교, 더한 것 = 도인. '
        f'(ESR, 가로 {f3(dia2[1])}, 세로 {f3(dia2[2])}) 두 비교는 A+B군이 같아 세로 값이 같고, A군이 달라 가로 값이 다릅니다.')))

# 9. 패널 b
kb = 'b'
STEPS.append(dict(
    title='패널 b: 처방을 나눈 실험이라 색이 셋',
    view=crop(block(kb, 30)),
    boxes=[(1, legend_line(kb, 0), 'tl'), (2, legend_line(kb, 2), 'bl'), (3, sub(kb), 'tl')],
    body=items(
        '치자(ZZ), 황백(HB), 감초(GC) 세 약재를 하나씩 더해 갑니다. 색 = 더한 약재: 파랑 치자, 주황 황백, 초록 감초.',
        '모양 = 비교한 A+B군. ○ 치자+황백, △ 치자+감초, ◇ 황백+감초, ▽ 세 약재 모두(전방). '
        '예: ▽ 주황은 「치자+감초」에 황백을 더해 전방이 된 비교입니다.',
        '비교 9개 = 한 약재 → 두 약재 6개 + 두 약재 → 전방 3개. 측정 항목 9개(ALT, AST, 총빌리루빈, 담즙산, C3, C4, 간 MDA, 간 SOD, 간 병변 점수).')))

# 10. 동그라미 테두리
c4_box = point(kb, c4_x, c4_y)
c3_box = point(kb, c3_x, c3_y)
STEPS.append(dict(
    title='동그라미 테두리: 인쇄 자릿수가 짧아 분산비를 믿기 어려운 점',
    view=crop(union(plot(kb), yticks(kb, 0), xticks(kb, 0)), 30),
    boxes=[(1, hline(kb, 22), 'tl'), (2, c4_box, 'tr'), (3, c3_box, 'br'), (4, label(kb, 'C3')[0], 'tr')],
    body=items(
        f'패널 b에는 세로가 정확히 1인 점이 줄지어 있습니다({len(b_one)}개 중 {len(b_one_round)}개에 동그라미). '
        '원문이 SD를 한 자리로만 인쇄해서 두 군의 SD가 같은 숫자로 찍힌 경우가 많기 때문입니다.',
        f'예: 보체 C4, 치자군 대 치자+황백군. 인쇄값 {html.escape(c4f["printed_A"])} 와 {html.escape(c4f["printed_AB"])}. '
        f'SD 0.001 은 실제로 0.0005 이상 0.0015 미만 어디든 될 수 있어, 분산비가 <b>{float(c4f["vr_lo"]):.2f} 에서 {float(c4f["vr_hi"]):.0f}</b> 사이 어디든 될 수 있습니다. '
        '이 범위의 위아래 끝이 4배보다 넓으면 동그라미를 쳤습니다.',
        f'회색 칸에 든 동그라미 점: 보체 C3, 치자군 대 치자+감초군. 인쇄값 {html.escape(c3f["printed_A"])} 와 {html.escape(c3f["printed_AB"])}. '
        f'그림의 세로 값은 {f3(c3_y)} 이지만, 반올림을 감안하면 {float(c3f["vr_lo"]):.2f} 에서 {float(c3f["vr_hi"]):.2f}. '
        '위 끝이 정확히 1이라, 줄었다고 확정할 수 없습니다.',
        '회색 칸에 들면서 테두리가 붙은 점에만 항목 이름을 달았습니다.')))

# 11. 네모 테두리
kc = 'c'
g1_box = point(kc, g1_x, g1_y)
STEPS.append(dict(
    title='네모 테두리: 한 군의 SD만 유난히 크거나 작은 점 (패널 c)',
    view=crop(union(plot(kc), yticks(kc, 0), xticks(kc, 0), ylabel(kc, 0)), 30),
    boxes=[(1, g1_box, 'tr'), (2, label(kc, 'GLUT-4 mRNA')[0], 'tr')],
    body=items(
        f'GLUT-4 mRNA, 황기군 대 황기갈근탕군. 인쇄값 {html.escape(g1f["printed_A"])} 와 {html.escape(g1f["printed_AB"])}. '
        f'변동계수(SD ÷ 평균)가 A군 {float(g1f["cv_A"]):.3f}, A+B군 {float(g1f["cv_AB"]):.3f} 이고, 같은 항목의 모든 군 중앙값은 {float(g1f["cv_median_column"]):.3f} 입니다. '
        'A+B군만 중앙값의 1/3 아래라 네모를 쳤습니다(3배 넘게 크거나 1/3 밑으로 작으면 표시).',
        f'세로 {f3(g1_y)}, 회색 칸이라 이름을 달았습니다. 분산이 크게 준 것처럼 보이지만, 그 줄어듦이 한 군의 유난히 작은 SD 하나에서 나옵니다. '
        '원표 숫자를 다시 확인할 대상이지, 그것만으로 오류라는 뜻은 아닙니다.')))

# 12. 작은 검은 점
kd = 'd'
d_boxes = [(1, point(kd, float(r['x_scaled_mean_change']), float(r['variance_ratio']), 26), 'tl' if i == 0 else None)
           for i, r in enumerate(sorted(nie, key=lambda r: float(r['x_scaled_mean_change'])))]
STEPS.append(dict(
    title='작은 검은 점: n의 단위가 인쇄되지 않은 표 (패널 d)',
    view=crop(union(plot(kd), yticks(kd, 0), xticks(kd, 0)), 30),
    boxes=d_boxes,
    body=items(
        f'점 오른쪽 위의 작은 검은 점은 Nie 2022 表7(신장 면역염색 CD68, iNOS)과 表11(PCR) 에서 온 점입니다(모두 {len(nie)}개). '
        '두 표는 n=10, n=8을 적었지만 그 n이 쥐 수인지, 현미경 시야나 절편 수인지 방법 절에 적혀 있지 않습니다.',
        '그래서 이 점들의 흔들림이 쥐 사이 개체차인지 한 쥐 안의 시야 사이 차이인지 원문으로 가릴 수 없습니다. '
        '「개체차가 아니다」라고 단정하지 않고, 가릴 수 없다는 것만 표시했습니다(fulltext_recheck/notes.md:30-31).')))

# 13. 축 범위
STEPS.append(dict(
    title='축 범위는 패널마다 다릅니다',
    view=crop(union(block('e', 0), block('f', 0)), 10),
    boxes=[(1, yticks('e'), 'tl'), (2, yticks('f'), 'tl'), (3, xticks('e'), 'bl'), (4, xticks('f'), 'bl')],
    body=items(
        '패널 e의 세로는 1/256 에서 64. 기본 범위(1/16 에서 16) 밖에 점이 있는 패널만 넓혔습니다(원래 Figure 6과 14쪽 판의 규칙).',
        '패널 f는 기본 범위 그대로입니다. 그래서 같은 높이라도 패널마다 뜻하는 배수가 다릅니다. 눈금 숫자를 보고 비교해야 합니다.',
        '가로는 0과 모든 점이 들어가게 패널마다 맞췄습니다(폭의 8% 여백). e는 −1 에서 1까지.',
        'f는 −0.25 에서 0.5까지. 같은 너비가 패널마다 다른 크기를 뜻하므로, 가로 위치도 눈금 숫자로 비교합니다.')))

# 14. 각주
STEPS.append(dict(
    title='각주',
    view=crop(footer(0), 30),
    boxes=[(1, footer(), 'tl')],
    body=items(
        '첫 줄: 가로축 정의(같은 표 안의 평균으로 계산, 양수는 정상과 모델 차이 방향의 이동이지 정상까지의 거리가 아님), '
        '세로축은 인쇄된 s를 SD로 읽음. 둘째 줄: 축 범위 규칙과 테두리·점 표시의 기준(동그라미 4배, 네모 3배·1/3, 검은 점 n 단위 미기재).')))


# ---------------------------------------------------------------- 4. HTML
ABBR = [('PS', '도인(桃仁)', 'Persicae Semen', 'a'), ('RRR', '대황(大黄)', 'Rhei Radix et Rhizoma', 'a'),
        ('ZZ', '치자(栀子)', 'Gardeniae Fructus', 'b'), ('HB', '황백(黄柏)', 'Phellodendri Chinensis Cortex', 'b'),
        ('GC', '자감초(炙甘草)', 'honey-fried Glycyrrhizae Radix', 'b'), ('AR', '황기(黄芪)', 'Astragali Radix', 'c'),
        ('PLR', '갈근(葛根)', 'Puerariae Lobatae Radix', 'c'), ('JQG', '금작근(金雀根)', 'Caraganae Sinicae Radix', 'd'),
        ('SXJ', '신소통락방에서 금작근을 뺀 나머지', 'Shenxiao Tongluo formula without JQG', 'd'),
        ('DG', '당귀(当归), 1× = 10 g', 'Angelicae Sinensis Radix', 'e, f'), ('HH', '홍화(红花), 1× = 8 g', 'Carthami Flos', 'e, f')]


def svg(step, idx):
    vx, vy, vw, vh = step['view']
    r = max(vw, vh * 0.75) * 0.017
    parts = [f'<svg viewBox="{vx:.1f} {vy:.1f} {vw:.1f} {vh:.1f}" preserveAspectRatio="xMidYMid meet">',
             f'<image class="fig" x="0" y="0" width="{IMG_W}" height="{IMG_H}"/>']
    for n, (x, y, w, h), pos in step['boxes']:
        parts.append(f'<rect class="box" data-n="{n}" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r * 0.25:.1f}"/>')
        if pos is None:
            continue
        bx = x if 'l' in pos else x + w
        by = y if 't' in pos else y + h
        bx = min(max(bx, vx + r * 1.1), vx + vw - r * 1.1)
        by = min(max(by, vy + r * 1.1), vy + vh - r * 1.1)
        parts.append(f'<g class="pin" data-n="{n}"><circle cx="{bx:.1f}" cy="{by:.1f}" r="{r:.1f}"/>'
                     f'<text x="{bx:.1f}" y="{by:.1f}" font-size="{r * 1.25:.1f}">{n}</text></g>')
    parts.append('</svg>')
    return ''.join(parts)


sections = []
for i, st in enumerate(STEPS):
    sections.append(f'<section class="step" id="s{i}"><div class="fig-col">{svg(st, i)}</div>'
                    f'<div class="text-col"><div class="step-no">{i + 1} / {len(STEPS)}</div><h2>{st["title"]}</h2>{st["body"]}</div></section>')

abbr_rows = ''.join(f'<tr><td><code>{a}</code></td><td>{k}</td><td>{e}</td><td>{p}</td></tr>' for a, k, e, p in ABBR)
toc = ''.join(f'<li><a href="#s{i}">{st["title"]}</a></li>' for i, st in enumerate(STEPS))
b64 = base64.b64encode(PNG.read_bytes()).decode()

PAGE = f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Figure 6 시안 읽는 법</title>
<style>
:root {{ --bg:#fcfcfb; --ink:#0b0b0b; --ink2:#52514e; --muted:#898781; --line:#e1e0d9; --red:#d7191c; --card:#ffffff; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--bg); color:var(--ink); font:15px/1.65 -apple-system, "Apple SD Gothic Neo", "Noto Sans KR", sans-serif; }}
header, .abbr, .why {{ max-width:1400px; margin:0 auto; padding:28px 24px 8px; }}
h1 {{ font-size:24px; margin:0 0 6px; }}
header p {{ color:var(--ink2); margin:4px 0; }}
nav ol {{ columns:2; color:var(--ink2); font-size:14px; padding-left:22px; }}
nav a {{ color:inherit; }}
.step {{ max-width:1400px; margin:18px auto; padding:18px 24px; display:grid; grid-template-columns:minmax(0,1.35fr) minmax(0,1fr); gap:28px;
         border-top:1px solid var(--line); align-items:start; }}
.fig-col {{ position:sticky; top:12px; background:var(--card); border:1px solid var(--line); border-radius:8px; padding:6px; }}
.fig-col svg {{ width:100%; height:auto; max-height:88vh; display:block; }}
.box {{ fill:none; stroke:var(--red); stroke-width:2.4; vector-effect:non-scaling-stroke; transition:stroke-width .15s; }}
.box.hot {{ stroke-width:4.5; fill:rgba(215,25,28,.07); }}
.pin circle {{ fill:var(--red); stroke:#fff; stroke-width:1.5; vector-effect:non-scaling-stroke; }}
.pin text {{ fill:#fff; font-weight:700; text-anchor:middle; dominant-baseline:central; font-family:-apple-system, sans-serif; }}
.step-no {{ color:var(--muted); font-size:13px; }}
h2 {{ font-size:19px; margin:2px 0 12px; }}
.items {{ list-style:none; padding:0; margin:0; }}
.items li {{ display:grid; grid-template-columns:28px 1fr; gap:10px; padding:9px 8px; border-radius:6px; }}
.items li:hover {{ background:rgba(215,25,28,.05); }}
.badge {{ width:24px; height:24px; border-radius:50%; background:var(--red); color:#fff; font-weight:700; font-size:13px;
          display:flex; align-items:center; justify-content:center; margin-top:1px; }}
.note {{ margin-top:8px; padding:8px 10px; background:#f3f2ee; border-left:3px solid var(--muted); color:var(--ink2); font-size:14px; }}
table {{ border-collapse:collapse; margin:8px 0; font-size:14px; }}
th, td {{ border-bottom:1px solid var(--line); padding:4px 10px 4px 0; text-align:left; }}
code {{ font-size:13px; background:#f0efea; padding:1px 4px; border-radius:3px; }}
.why li {{ margin:6px 0; }}
@media (max-width:900px) {{
  .step {{ grid-template-columns:1fr; padding:14px 16px; }}
  .fig-col {{ position:static; }}
  header, .abbr, .why {{ padding-left:16px; padding-right:16px; }}
  nav ol {{ columns:1; }}
}}
</style></head><body>
<header>
<h1>Figure 6 본문 시안 2판 읽는 법</h1>
<p>왼쪽은 시안 그림(<code>results/runs/2611/261111_cnki_fig6/main_overview/fig6_main_overview_draft.png</code>)을 그대로 잘라 보인 것이고,
빨간 상자는 오른쪽 같은 번호의 설명이 가리키는 부분입니다. 오른쪽 항목에 마우스를 올리면 왼쪽 상자가 굵어집니다.</p>
<p>상자 위치는 그림을 그린 코드의 좌표에서 계산했습니다(<code>code/scripts/261111_cnki_fig6/explain_overview.py</code>).
예시 숫자는 그림 자료와 점검 표에서 읽었습니다.</p>
<nav><ol>{toc}<li><a href="#abbr">약어 풀이</a></li><li><a href="#why">이 그림이 어려운 이유</a></li></ol></nav>
</header>
{''.join(sections)}
<section class="abbr" id="abbr"><h2>약어 풀이</h2>
<p>그림의 약어는 표준 약어가 아니라 이번 작업에서 붙인 것입니다. 다음 판에서 약재 이름으로 바꿀 대상입니다.</p>
<table><tr><th>그림</th><th>약재</th><th>라틴명</th><th>패널</th></tr>{abbr_rows}</table>
<p>용량 단위: a·b·c·d 는 생약 g/kg/일, e·f 의 「×」는 임상 등가 용량의 배수.</p></section>
<section class="why" id="why"><h2>이 그림이 어려운 이유</h2><ol>
<li>부호가 여섯 겹입니다: 색, 채움, 모양, 동그라미 테두리, 네모 테두리, 작은 검은 점.</li>
<li>색·채움·모양의 뜻이 패널마다 다시 정해집니다. 같은 홍화가 e에서는 주황, f에서는 파랑입니다.</li>
<li>b·c·d 의 채움 줄은 「용량 하나뿐」이라 정보 없이 자리만 차지합니다.</li>
<li>약어(PS, RRR, ZZ, HB, GC, AR, PLR, JQG, SXJ, DG, HH)가 표준이 아닙니다.</li>
<li>가로축은 출발점이 A군이라 「정상에 얼마나 가까워졌나」로 읽히기 쉽지만 그런 뜻이 아닙니다.</li>
</ol></section>
<script>
const SRC = "data:image/png;base64,{b64}";
document.querySelectorAll('image.fig').forEach(el => el.setAttribute('href', SRC));
document.querySelectorAll('.step').forEach(sec => {{
  sec.querySelectorAll('.items li').forEach(li => {{
    const n = li.dataset.n;
    const set = on => sec.querySelectorAll(`.box[data-n="${{n}}"]`).forEach(b => b.classList.toggle('hot', on));
    li.addEventListener('mouseenter', () => set(true));
    li.addEventListener('mouseleave', () => set(false));
  }});
}});
</script>
</body></html>
'''

# 상자와 설명 번호가 맞는지
for st in STEPS:
    n_items = st['body'].count('<li data-n=')
    n_boxes = {n for n, _, _ in st['boxes']}
    assert n_boxes <= set(range(1, n_items + 1)), (st['title'], n_boxes, n_items)
HTML_OUT.write_text(PAGE, encoding='utf-8')
print(HTML_OUT, len(PAGE) // 1024, 'KB', len(STEPS), 'steps')
