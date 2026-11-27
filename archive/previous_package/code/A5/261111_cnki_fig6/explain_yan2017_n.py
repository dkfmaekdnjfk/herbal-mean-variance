"""도인-대황 실험(Yan Yonggang 2017, 中草药 48(17))의 쥐 수 흐름과 표마다 적힌 n 을 한 HTML 로 보인다.

왼쪽: group별 동물 수가 배정 → 사망·제외 → 표의 n 으로 이어지는지(원문 숫자만, 빼기는 표시)와
      표 2·3 별표가 인쇄된 n=8 과 맞는지(check_yan2017_n_from_p.py 의 결과를 읽음).
오른쪽: 각 숫자가 나온 원문 쪽을 잘라 빨간 상자로 짚고 원문·직역을 붙인다.

explain_nie_n.py 를 복사해 바꿨다. 그대로 둔 것: 쪽 렌더링, 글자 좌표로 상자 찾기, 상자 그리기, CSS, 2열 배치.
새로 쓴 것: 이 논문의 발췌·group 표·별표 검사 표. 상자 위치는 pdftotext -bbox 글자 좌표로 찾고
찾은 글자가 원문 문구와 같은지 단언한다.

실행(먼저 check_yan2017_n_from_p.py 를 scipy 가 있는 파이썬으로 한 번 돌려 star_check.csv 를 만든다):
  /opt/homebrew/bin/python3 code/scripts/261111_cnki_fig6/check_yan2017_n_from_p.py
  /tmp/cui_figure_overview_env/bin/python -I code/scripts/261111_cnki_fig6/explain_yan2017_n.py
"""
import base64
import io
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
PDF = ROOT / 'obsidian/99_Assets/papers/Yan2017_TaorenDahuang_RSM.pdf'
OUT = ROOT / 'results/runs/2611/261111_cnki_fig6/n_check/yan2017'
DPI = 200
S = DPI / 72




def page_chars(pg):
    """쪽의 줄마다 (글자, x0, x1, y0, y1) 목록. 한 낱말 안 글자 x 는 폭 가중(한자·전각 1, 반각 0.5)으로 나눠 근사."""
    x = subprocess.run(['pdftotext', '-f', str(pg), '-l', str(pg), '-bbox-layout', str(PDF), '-'],
                       capture_output=True, text=True, check=True).stdout
    x = re.sub(r'<!DOCTYPE[^>]*>', '', x).replace('xmlns="http://www.w3.org/1999/xhtml"', '')
    lines = []
    for ln in ET.fromstring(x).iter('line'):
        chars = []
        for w in ln.iter('word'):
            t = (w.text or '').replace(' ', '')
            a = [float(w.get(k)) for k in ('xMin', 'yMin', 'xMax', 'yMax')]
            wt = [1.0 if ord(c) > 0x2E80 else 0.5 for c in t]
            unit = (a[2] - a[0]) / sum(wt) if t else 0
            x0 = a[0]
            for c, k in zip(t, wt):
                chars.append((c, x0, x0 + k * unit, float(ln.get('yMin')), float(ln.get('yMax'))))
                x0 += k * unit
        lines.append(chars)
    return lines


def find_box(pg, needle, ctx=None):
    """needle 이 들어 있는 줄에서 그 글자들의 상자(pt). 한 줄 안에서만 찾는다. ctx 가 있으면 그 문구가 있는 줄만."""
    hits = []
    for chars in page_chars(pg):
        s = ''.join(c[0] for c in chars)
        if ctx and ctx not in s:
            continue
        i = s.find(needle)
        if i >= 0:
            seg = chars[i:i + len(needle)]
            assert ''.join(c[0] for c in seg) == needle
            hits.append((min(c[1] for c in seg), min(c[3] for c in seg), max(c[2] for c in seg), max(c[4] for c in seg)))
    assert len(hits) == 1, (pg, needle, len(hits))
    return hits[0]


def render(pg, tmp):
    stem = Path(tmp) / f'p{pg}'
    subprocess.run(['pdftoppm', '-f', str(pg), '-l', str(pg), '-r', str(DPI), '-png', '-singlefile', str(PDF), str(stem)],
                   check=True)
    return Image.open(f'{stem}.png').convert('RGB')


RED = (214, 39, 40)

def T(needle, g=None, ctx=None):
    return dict(n=needle, g=g, ctx=ctx)


def crop_with_boxes(img, crop_pt, boxes_pt, pad=2.5):
    im = img.copy()
    d = ImageDraw.Draw(im)
    for b, col in boxes_pt:
        d.rectangle([(b[0] - pad) * S, (b[1] - pad) * S, (b[2] + pad) * S, (b[3] + pad) * S], outline=col, width=5)
    c = im.crop([int(v * S) for v in crop_pt])
    buf = io.BytesIO()
    c.save(buf, 'PNG', optimize=True)
    return base64.b64encode(buf.getvalue()).decode()




def words_bbox(pg):
    """쪽의 낱말마다 (글자, x0, y0, x1, y1) pt. 표 칸 숫자와 칸 오른쪽 위 별표를 찾는 데 쓴다."""
    x = subprocess.run(['pdftotext', '-f', str(pg), '-l', str(pg), '-bbox', str(PDF), '-'],
                       capture_output=True, text=True, check=True).stdout
    x = re.sub(r'<!DOCTYPE[^>]*>', '', x).replace('xmlns="http://www.w3.org/1999/xhtml"', '')
    return [((w.text or ''), float(w.get('xMin')), float(w.get('yMin')), float(w.get('xMax')), float(w.get('yMax')))
            for w in ET.fromstring(x).iter('word')]


def cell_box(pg, text):
    """표 칸 하나(mean±SD 낱말)와 그 오른쪽 위의 별표를 합친 상자. 낱말은 쪽에서 유일해야 한다."""
    ws = words_bbox(pg)
    hit = [w for w in ws if w[0] == text]
    assert len(hit) == 1, (pg, text, len(hit))
    _, x0, y0, x1, y1 = hit[0]
    box = [x0, y0, x1, y1]
    stars = [w for w in ws if re.fullmatch(r'[*#]+', w[0]) and abs(w[1] - x1) < 1.5 and y0 - 4.5 <= w[2] <= y0 - 0.5]
    for s in stars:
        box = [min(box[0], s[1]), min(box[1], s[2]), max(box[2], s[3]), max(box[3], y1)]
    return tuple(box), ''.join(s[0] for s in stars)


def row_box(pg, label_first_word_text, y_near, x_max=130):
    """표 행 이름(왼쪽 열) 상자. y 가까운 낱말들을 이어 붙인다."""
    ws = [w for w in words_bbox(pg) if w[1] < x_max and abs(w[2] - y_near) < 3]
    assert ws and ws[0][0] == label_first_word_text or any(w[0] == label_first_word_text for w in ws), (pg, y_near, ws)
    return (min(w[1] for w in ws), min(w[2] for w in ws), max(w[3] for w in ws), max(w[4] for w in ws)), ''.join(w[0] for w in ws)


# 상자 색: 빨강 = 동물 수 숫자, 파랑 = 투여·채혈 문장, 초록 = 표 수, 주황 = 모형·별표
GCOL = {'num': RED, 'proc': (31, 100, 200), 'tab': (40, 150, 60), 'star': (230, 120, 0)}

# 원문 발췌: (번호, 제목, 쪽, 자를 범위 pt (x0,y0,x1,y1), 상자 대상 목록, 원문, 직역, 메모)
# 상자 대상: T(문구, 색, ctx) = 쪽 글자 좌표에서 찾음 / ('cell', 낱말, 색) = 표 칸+별표 / ('row', 첫 낱말, y, 색) = 행 이름
EXCERPTS = [
    ('0', '1.1 동물', 2, (40, 462, 285, 535),
     [T('SPF级SD大鼠，雌雄各半', 'proc')],
     'SPF级SD大鼠，雌雄各半，体质量（270±20）g，由第四军医大学实验动物中心提供，许可证号SCXK-（军）2012-0007。',
     'SPF 등급 SD 쥐, 암수 반반, 체중(270±20) g, 제4군의대학 실험동물센터에서 공급, 허가증 번호 SCXK-(군) 2012-0007.',
     '암수 반반이라는 말뿐이며 group마다 암수가 몇 마리씩인지는 없다.'),
    ('1', '2.3 동물 분조 및 투여: 224마리, 28 group, group마다 8마리', 2, (290, 456, 535, 640),
     [T('224只', 'num'), T('28组', 'num'), T('每组8只', 'num'), T('连续给药21d', 'proc'), T('次给药后1h腹主动脉取血', 'proc')],
     '取SD大鼠224只，按体质量随机分为28组，每组8只，分为对照组、模型组、PS-RRR不同比例给药组。PS、RRR单味药不同剂量分别为临床等效量（根据《中国药典》2015年版用量，2药均取生药量10 g为临床等效量）的0.5、1、2、4、6、10倍。具体组别代号及剂量见表1。对照组和模型组ig给予同体积的生理盐水，各给药组ig给予相应药物，连续给药21 d。于第20天除对照组外其余各组按照“2.2”项方法复制急性血瘀模型，于末次给药后1 h腹主动脉取血，测定血液流变学和凝血四项相关指标。',
     'SD 쥐 224마리를 체중에 따라 무작위로 28 group 으로 나누었고 group마다 8마리이며, 대조 group, 모형 group, PS-RRR 배합비별 투여 group 으로 나누었다. PS, RRR 단미의 서로 다른 용량은 각각 임상 등가량(《중국약전》2015년판 용량에 따라 두 약 모두 생약량 10 g 을 임상 등가량으로 하였다)의 0.5, 1, 2, 4, 6, 10배이다. 구체적인 group 기호와 용량은 표 1 에 있다. 대조 group 과 모형 group 에는 같은 부피의 생리식염수를 위에 투여하고, 각 투여 group 에는 해당 약물을 위에 투여하였으며 21일 동안 연속 투여하였다. 20일째에 대조 group 을 뺀 나머지 모든 group 에 “2.2” 항의 방법으로 급성 혈어 모형을 만들었고, 마지막 투여 1시간 뒤 복부 대동맥에서 채혈하여 혈액유변학과 응고 네 항목 관련 지표를 측정하였다.',
     '원문 쪽 전체에서 마리 수는 이 문단의 224와 8 두 곳뿐이다. 사망, 탈락, 제외, 모형 실패를 적은 문장은 원문 어디에도 없다(★ 카드의 글자 검색).'),
    ('2', '2.4 검측 지표: 채혈', 2, (290, 655, 535, 715),
     [T('实验动物造模结束后2h', 'proc'), T('取血量8mL', 'proc')],
     '实验动物造模结束后2h，以10%水合氯醛（3 mL/kg）ip麻醉，固定于鼠板上，采用腹主动脉取血，取血量8mL。测定血液流变学指标：全血黏度（WBV）、血沉（ESR）、红细胞聚集指数（EAI）；凝血指标：凝血酶原时间（PT）、活化部分凝血活酶时间（APTT）、纤维蛋白原数（FIB）、凝血酶时间（TT）。',
     '실험 동물의 모형 제작이 끝난 2시간 뒤 10% 포수클로랄(3 mL/kg)을 복강 주사로 마취하고 쥐 판에 고정한 뒤 복부 대동맥에서 채혈하였으며 채혈량은 8 mL 이다. 혈액유변학 지표 전혈 점도(WBV), 혈침(ESR), 적혈구 응집 지수(EAI), 응고 지표 프로트롬빈 시간(PT), 활성화 부분 트롬보플라스틴 시간(APTT), 피브리노겐(FIB), 트롬빈 시간(TT)을 측정하였다.',
     '채혈 시점이 2.3절은 “마지막 투여 1시간 뒤”, 2.4절은 “모형 제작이 끝난 2시간 뒤”로 두 문장이 다르다(동물 수와는 별개로 기록). 한 마리에서 몇 번 측정했는지는 없다.'),
    ('3', '표 1: group 28개 = 대조 + 모형 + 약물 26', 3, (40, 70, 540, 360),
     [T('PS和RRR不同配比及具体剂量', 'tab')],
     '表1 PS和RRR不同配比及具体剂量: 왼쪽 13행 + 오른쪽 13행 = 샘플 26개 (PS 6, RRR 6, PS-RRR 14)',
     '표 1 PS 와 RRR 의 배합비별 구체적 용량. 왼쪽 열 13개, 오른쪽 열 13개, 합 26개 샘플.',
     '26 + 대조 + 모형 = 28 = 224 ÷ 8 로 2.3절의 28 group 과 맞는다(행 수는 코드로 셈). 시약 목록에 복방단삼편(复方丹参片)이 있으나 표 1·2·3 에 이 약을 준 group 은 없다.'),
    ('4', '2.5 통계 처리', 3, (40, 378, 285, 432),
     [T('单因素方差分析法', 'star'), T('组间比较用t检验', 'star')],
     '数据以x̄±s表示，采用SPSS 21.0统计软件进行统计分析，实验结果采用单因素方差分析法进行分析，组间比较用t检验。',
     '자료는 x̄±s 로 나타내고 SPSS 21.0 통계 소프트웨어로 통계 분석하였으며, 실험 결과는 일원 분산분석법으로 분석하고 group 사이 비교는 t 검정을 쓴다.',
     '사후검정 이름이나 다중비교 보정은 없다. P 값을 숫자로 인쇄한 곳도 원문에 없다(표 2·3 은 별표뿐).'),
    ('5', '3.1·3.2 모형 성공: 문장은 group 평균 비교뿐', 3, (40, 698, 540, 746),
     [T('证明造模', 'star', ctx='EAI均明显升高'), T('成功', 'star', ctx='成功。与模型组相比，各给药组大鼠血液流变学各'),
      T('证明造模成功', 'star', ctx='各给药组均有不同')],
     '与对照组相比，模型组大鼠的WBV、ESR、EAI均明显升高，差异显著（P＜0.01），证明造模成功。',
     '대조 group 과 비교해 모형 group 쥐의 WBV, ESR, EAI 가 모두 뚜렷이 높아졌고 차이가 유의하며(P<0.01), 모형 제작의 성공을 증명한다. (3.2절은 PT, APTT, TT 상승과 FIB 감소로 같은 문장.)',
     '모형 성공을 group 평균의 차이로 서술하고, 쥐 개체별 성공·실패 마리 수는 쓰지 않았다. 낱말 成功 은 원문 전체에 이 두 곳뿐이다.'),
    ('6', '표 2: 혈액유변학, n = 8 과 별표 각주', 4, (40, 70, 540, 600),
     [T('n=8', 'tab', ctx='不同配比PS-RRR对急性血瘀模型大鼠血液流变学指标的影响'),
      T('与对照组比较：##P＜0.01；与模型组比较：*P＜0.05', 'star')],
     '表2 不同配比PS-RRR对急性血瘀模型大鼠血液流变学指标的影响（x̄±s，n=8）。 각주: 与对照组比较：##P＜0.01；与模型组比较：*P＜0.05，**P＜0.01，下同',
     '표 2 배합비별 PS-RRR 이 급성 혈어 모형 쥐의 혈액유변학 지표에 미치는 영향 (x̄±s, n=8). 각주: 대조 group 과 비교 ##P<0.01; 모형 group 과 비교 *P<0.05, **P<0.01, 아래도 같다.',
     '표 2 는 28행(대조, 모형, 샘플 26)과 6개 지표 열(코드로 셈). 표 안에 group마다 n 을 따로 쓰지 않고 제목에 8 하나만 있다. 각주는 표 2 에만 있고 표 3 에는 없다.'),
    ('7', '표 2 한 칸: 별표가 t 검정과 어긋나는 예 (WBV 5 s⁻¹, PS-RRR 1:5 합계 6)', 4, (40, 100, 540, 392),
     [('cell', '19.96±2.37', 'star'), ('cell', '17.81±2.46', 'star'), ('row', 'PS-RRR', 374.2, 'star'), ('row', '模型', 154.2, 'star')],
     '모형: 19.96±2.37 (##)    PS-RRR (1∶5, 6): 17.81±2.46 (*, 칸 오른쪽 위)',
     '두 칸을 인쇄된 n=8 로 합동분산 t 검정하면 P = 0.097 이다(우리 계산, 평균·SD 반올림 폭 안에서도 0.05 아래로 내려가지 않음).',
     '원문이 별표를 붙인 칸의 mean±SD 와 n=8 만으로는 P<0.05 가 나오지 않는다. 별표가 무엇으로 계산됐는지(통계 절에 사후검정 이름 없음)는 원문에서 확인할 수 없다. 이 칸은 그림에 쓰인 6개 비교 가운데 PS(1) 대 PS-RRR(1:5, 6) 의 WBV 5 s⁻¹ 이다.'),
    ('8', '표 3: 응고 지표, n = 8', 5, (40, 70, 540, 560),
     [T('n=8', 'tab', ctx='不同配比PS-RRR对急性血瘀模型大鼠的凝血指标的影响')],
     '表3 不同配比PS-RRR对急性血瘀模型大鼠的凝血指标的影响（x̄±s，n=8）',
     '표 3 배합비별 PS-RRR 이 급성 혈어 모형 쥐의 응고 지표에 미치는 영향 (x̄±s, n=8)',
     '28행과 4개 지표 열(코드로 셈). 별표는 표 2 와 같은 방식으로 달려 있으나 각주는 없다.'),
    ('9', '표 4: 표준화한 효과값, n = 8 (그림에는 쓰지 않음)', 6, (40, 70, 540, 250),
     [T('n=8', 'tab', ctx='各指标标化后的效应值及总效应值')],
     '表4 各指标标化后的效应值及总效应值（x̄±s，n=8）',
     '표 4 지표별 표준화한 효과값과 총 효과값 (x̄±s, n=8)',
     '표 4 의 칸은 숫자 하나씩이며(mean 을 표준화한 값으로 읽힘) 쥐 수 정보가 더 있지는 않다. 제목의 n=8 이 표 2·3 과 같은 값이다.'),
]

SRC = '⓪①②③④⑤⑥⑦⑧⑨'


def cell(v, cls='', note=''):
    return f'<td class="{cls}">{v}{f"<div class=note>{note}</div>" if note else ""}</td>'


def full_text_card():
    """원문 전체 글자에서 동물 수 문장을 코드로 찾는다(검색이 아니라 정독 뒤 확인용)."""
    full = subprocess.run(['pdftotext', str(PDF), '-'], capture_output=True, text=True, check=True).stdout
    flat = re.sub(r'\s+', '', full)
    nums = re.findall(r'\d+只', flat)
    assert sorted(nums) == ['224只', '8只'], nums
    assert len(re.findall(r'n=8', flat)) == 6, len(re.findall(r'n=8', flat))
    absent = ['死亡', '死', '失败', '淘汰', '剔除', '脱落', '意外', '排除', '丢失', '缺失', '损失', '无效', 'died', 'dead', 'excluded', 'dropout']
    cnt = {k: len(re.findall(re.escape(k), flat if k.isascii() is False else flat.lower())) for k in absent}
    assert all(v == 0 for v in cnt.values()), cnt
    assert flat.count('成功') == 2, flat.count('成功')   # 한 문장이 줄 바꿈으로 갈라지므로 낱말 成功 로 센다
    # 표 행 수
    rows = {}
    for pg in (4, 5):
        ys = sorted({round(w[2]) for w in words_bbox(pg) if re.fullmatch(r'[\d.]+±[\d.]+', w[0])})
        merged = []
        for y in ys:
            if not merged or y - merged[-1] > 5:
                merged.append(y)
        rows[pg] = len(merged)
    assert rows == {4: 28, 5: 28}, rows
    return f'''<div class=card id=x-all><h3><span class=src>★</span>원문 전체에서 동물 수에 관한 문장(코드로 확인)</h3><div class=tx>
<table class=qt><tr><th>찾은 것</th><th>횟수</th><th>자리</th></tr>
<tr><td>“숫자 + 只(마리)”</td><td class=num>2</td><td>224只(2.3절), 8只(2.3절 “每组8只”). 둘뿐. ①</td></tr>
<tr><td>제목의 n=8</td><td class=num>6</td><td>표 2, 표 3, 표 4 의 중문 제목 + 영문 제목 각 1 (3표 × 2). ⑥⑧⑨</td></tr>
<tr><td>사망·탈락·제외·모형 실패·결측 낱말 (死亡 死 失败 淘汰 剔除 脱落 意外 排除 丢失 缺失 损失 无效, died dead excluded dropout)</td><td class=num>0</td><td>전부 0회</td></tr>
<tr><td>成功(성공)</td><td class=num>2</td><td>3.1절·3.2절 “证明造模成功”(group 평균 비교 문장) 뿐. ⑤</td></tr>
<tr><td>표 2·3 의 행 수</td><td class=num>28 · 28</td><td>대조, 모형, 샘플 26. ③⑥⑧</td></tr></table>
<div class=memo>원문 정독 범위: 초록(중·영), 1 재료, 2 방법 전부(2.1~2.5), 3 결과 3.1~3.4, 표 1~4, 4 토론, 참고문헌 목록까지. 이 논문은 8쪽이다.</div></div></div>'''


CSS = """
:root{--bg:#ffffff;--ink:#1d1d1f;--ink2:#5a5a5f;--line:#d9d9de;--card:#f6f6f8;--ok:#e8f3ec;--bad:#fbe6e4;--badline:#c8372d;--calc:#eef1f8;--accent:#25498A}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#17181b;--ink:#ececf0;--ink2:#a3a3ad;--line:#33343a;--card:#202126;--ok:#1d3326;--bad:#3d1f1c;--badline:#ff7a6e;--calc:#1f2738;--accent:#8fb0ec}}
:root[data-theme="dark"]{--bg:#17181b;--ink:#ececf0;--ink2:#a3a3ad;--line:#33343a;--card:#202126;--ok:#1d3326;--bad:#3d1f1c;--badline:#ff7a6e;--calc:#1f2738;--accent:#8fb0ec}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 -apple-system,"Apple SD Gothic Neo","Noto Sans KR",sans-serif}
header{padding:20px 16px 8px;max-width:1500px;margin:auto}h1{font-size:21px;margin:0 0 6px}header p{margin:4px 0;color:var(--ink2)}
.wrap{display:grid;grid-template-columns:minmax(0,560px) minmax(0,1fr);gap:24px;max-width:1500px;margin:auto;padding:8px 16px 40px}
@media (max-width:980px){.wrap{grid-template-columns:1fr}.left{position:static!important}}
.left{position:sticky;top:12px;align-self:start}
.flow{display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin:6px 0 14px;font-size:14px}
.flow .b{border:1px solid var(--line);background:var(--card);border-radius:6px;padding:4px 8px}.flow .ar{color:var(--ink2)}
table.grid{border-collapse:collapse;width:100%;font-size:14px}table.grid th,table.grid td{border:1px solid var(--line);padding:5px 4px;text-align:center;vertical-align:middle}
table.grid th:first-child{text-align:left;width:150px}table.grid td{font-weight:600;font-size:16px}
td.ok{background:var(--ok)}td.bad{background:var(--bad);outline:2px solid var(--badline);outline-offset:-2px}td.calc{background:var(--calc)}
.note{font-size:11.5px;font-weight:400;color:var(--ink2);line-height:1.3}.role{font-size:11px;color:var(--accent);font-weight:600}
.src{display:inline-block;color:var(--badline);font-weight:700}
.legend{font-size:13px;color:var(--ink2);margin-top:8px}.legend span{display:inline-block;padding:0 6px;margin-right:6px;border-radius:3px}
.box{border:1px solid var(--line);border-radius:8px;padding:12px 14px;margin-top:16px;background:var(--card)}.box h2{font-size:16px;margin:0 0 6px}.box p,.box li{margin:4px 0}
.card{border:1px solid var(--line);border-radius:8px;margin-bottom:18px;overflow:hidden}
.card h3{margin:0;padding:8px 12px;font-size:15px;border-bottom:1px solid var(--line);background:var(--card)}
.card h3 .src{margin-right:6px}.card .pg{color:var(--ink2);font-weight:400;font-size:13px}
.card img{display:block;width:100%;height:auto;background:#fff}
.card .tx{padding:8px 12px}.zh{color:var(--ink2);font-size:13.5px}.ko{margin-top:4px}.sw{display:inline-block;width:11px;height:11px;border-radius:2px;margin-right:4px;vertical-align:-1px}
table.qt{border-collapse:collapse;width:100%;font-size:14px;margin:4px 0 8px}table.qt th,table.qt td{border:1px solid var(--line);padding:5px 7px;text-align:left;vertical-align:top}
table.qt td.num{text-align:center;font-weight:700;font-size:16px}.chk li{margin:3px 0;font-size:14px}
.memo{margin-top:6px;font-size:13.5px;color:var(--ink2);border-left:3px solid var(--line);padding-left:8px}
"""



FIG_GROUPS = ['PS (1)', 'PS (2)', 'PS (10)', 'RRR (2)', 'PS-RRR (1:5, 6)', 'PS-RRR (2:5, 7)', 'PS-RRR (1:1, 4)', 'PS-RRR (5:1, 12)']
FIG_ROLE = {'PS (1)': 'A (PS 0.16 g/kg)', 'PS (2)': 'A (PS 0.32)', 'PS (10)': 'A (PS 1.6)', 'RRR (2)': 'A (RRR 0.32)',
            'PS-RRR (1:5, 6)': 'A+B (합계 0.96)', 'PS-RRR (2:5, 7)': 'A+B (1.12)', 'PS-RRR (1:1, 4)': 'A+B (0.64)',
            'PS-RRR (5:1, 12)': 'A+B (1.92)'}


def load_star_check():
    import csv
    import json
    rows = list(csv.DictReader(open(OUT / 'star_check.csv', encoding='utf-8')))
    summ = json.load(open(OUT / 'star_check_summary.json', encoding='utf-8'))
    return rows, summ


def star_cell(rows, groups):
    sel = [r for r in rows if r['n_tried'] == '8' and r['group'] in groups]
    k = sum(int(r['contradict_pooled']) for r in sel)
    weak = sum(1 for r in sel if r['dir_pooled'] == 'printed weaker')
    strong = sum(1 for r in sel if r['dir_pooled'] == 'printed stronger')
    return len(sel), k, weak, strong


def table_html(rows):
    head = ('<tr><th>group</th><th>배정 <span class=src>①</span></th><th>사망·제외·모형 실패<div class=note>원문 문장</div></th>'
            '<th>끝까지 산 쥐<div class=note>8 − 0, 우리가 뺌</div></th><th>표 2 n <span class=src>⑥</span></th>'
            '<th>표 3 n <span class=src>⑧</span></th><th>표 4 n <span class=src>⑨</span></th>'
            '<th>별표 어긋남<div class=note>n=8, 우리 계산</div></th></tr>')
    out = [head]
    base = lambda: cell(8) + cell('없음', 'ok', '서술 자체가 없음') + cell(8, 'calc') + cell(8, 'ok') + cell(8, 'ok') + cell(8, 'ok')
    ctl_sel = [r for r in rows if r['n_tried'] == '8' and r['group'] == '模型']
    k = sum(int(r['contradict_pooled']) for r in ctl_sel)
    out.append(f'<tr><th>对照<div class=note>대조</div></th>{base()}' + cell('비교 기준', '', '별표 없음') + '</tr>')
    out.append(f'<tr><th>模型<div class=note>모형</div></th>{base()}' + cell(f'{k} / {len(ctl_sel)}', 'ok' if k == 0 else 'bad', '대조와 비교한 ## 10개') + '</tr>')
    for g in FIG_GROUPS:
        n, k, w, s = star_cell(rows, [g])
        out.append(f'<tr><th>{g}<div class=role>{FIG_ROLE[g]}</div></th>{base()}'
                   + cell(f'{k} / {n}', 'ok' if k == 0 else 'bad', f'인쇄가 약함 {w}, 강함 {s}' if k else '') + '</tr>')
    others = [r['group'] for r in rows if r['n_tried'] == '8' and r['group'] not in FIG_GROUPS + ['模型']]
    og = sorted(set(others))
    assert len(og) == 18, len(og)
    n, k, w, s = star_cell(rows, og)
    out.append(f'<tr><th>표 1 의 나머지 18 group<div class=note>그림에 쓰지 않음</div></th>{base()}'
               + cell(f'{k} / {n}', 'bad', f'인쇄가 약함 {w}, 강함 {s}') + '</tr>')
    return '<table class=grid>' + '\n'.join(out) + '</table>'


def n_table(summ):
    head = '<tr><th>가정한 n</th><th>전체 270개 비교<div class=note>합동분산 t</div></th><th>전체 270개<div class=note>Welch t</div></th><th>그림 group 80개<div class=note>합동분산 t</div></th></tr>'
    body = []
    for n in range(4, 13):
        cls = ' class=hl' if n == 8 else ''
        body.append(f'<tr{cls}><td>{n}{" (인쇄)" if n == 8 else ""}</td><td>{summ["all_pooled"][str(n)]}</td>'
                    f'<td>{summ["all_welch"][str(n)]}</td><td>{summ["figure_pooled"][str(n)]}</td></tr>')
    return f'<table class=qt>{head}{"".join(body)}</table>'


EXTRA_CSS = """
.wrap{grid-template-columns:minmax(0,640px) minmax(0,1fr)}
table.grid th:first-child{width:120px}table.grid td{font-size:14px}
table.qt tr.hl td{background:var(--ok);font-weight:700}table.qt td{text-align:center}
.flow .b.dash{border-style:dashed}
"""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows, summ = load_star_check()
    cards = []
    with tempfile.TemporaryDirectory() as tmp:
        imgs = {}
        for num, title, pg, crop, targets, zh, ko, memo in EXCERPTS:
            if pg not in imgs:
                imgs[pg] = render(pg, tmp)
            boxes = []
            for t in targets:
                if isinstance(t, dict):
                    boxes.append((find_box(pg, t['n'], t['ctx']), GCOL[t['g']]))
                elif t[0] == 'cell':
                    b, st = cell_box(pg, t[1])
                    boxes.append((b, GCOL[t[2]]))
                    if t[1] == '17.81±2.46':
                        assert st == '*', st
                    if t[1] == '19.96±2.37':
                        assert st == '##', st
                else:
                    b, lab = row_box(pg, t[1], t[2])
                    assert lab.replace(' ', '') in ('PS-RRR(1∶5,6)', '模型'), lab
                    boxes.append((b, GCOL[t[3]]))
            for b, _ in boxes:
                assert crop[0] <= b[0] and b[2] <= crop[2] and crop[1] <= b[1] and b[3] <= crop[3], (num, b, crop)
            b64 = crop_with_boxes(imgs[pg], crop, boxes)
            cards.append(f'<div class=card id=x{num}><h3><span class=src>{SRC[int(num)]}</span>{title} '
                         f'<span class=pg>PDF {pg}쪽</span></h3><img alt="원문 {pg}쪽 발췌" src="data:image/png;base64,{b64}">'
                         f'<div class=tx><div class=zh>{zh}</div><div class=ko>{ko}</div>'
                         f'{f"<div class=memo>{memo}</div>" if memo else ""}</div></div>')
    cards.insert(0, full_text_card())
    sw_ = lambda c: f'<span class=sw style="background:rgb{c}"></span>'
    html = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>도인 대황 실험 쥐 수</title><style>{CSS}{EXTRA_CSS}</style></head><body>
<header><h1>도인-대황 실험(Yan Yonggang 2017): 쥐 수는 어떻게 흘렀고, 표마다 n 은 얼마로 적혔나</h1>
<p>Figure 6 패널 b 의 원문. 왼쪽 표의 붉은 번호(①~⑨)가 오른쪽 원문 발췌와 이어진다. 원문 파일: <code>obsidian/99_Assets/papers/Yan2017_TaorenDahuang_RSM.pdf</code> (8쪽).
질문은 금작근 실험에서 나온 두 문제, 곧 표의 n 이 끝까지 산 쥐 수를 넘는 것과 인쇄된 n 이 아닌 n 에서만 원문 P 가 재현되는 것이 이 논문에도 있는가이다.</p></header>
<div class=wrap><div class=left>
<div class=flow><span class=b>SD 쥐 224 <span class=src>①</span></span><span class=ar>→</span><span class=b>28 group × 8 <span class=src>①</span></span>
<span class=b>28 = 대조 1 + 모형 1 + 약물 26 <span class=src>③</span></span><span class=ar>→</span>
<span class=b class=dash>사망·탈락·제외·모형 실패: 서술 없음 <span class=src>★</span></span><span class=ar>→</span><span class=b>표 2·3·4 의 n = 8 <span class=src>⑥⑧⑨</span></span></div>
{table_html(rows)}
<div class=legend><span style="background:var(--calc)">우리가 뺀 값</span><span style="background:var(--ok)">배정 수와 같음 또는 어긋남 0</span><span style="background:var(--bad);outline:2px solid var(--badline)">별표가 t 검정과 어긋남</span></div>
<div class=box><h2>금작근에서 나온 두 문제가 여기에도 있나</h2>
<ul>
<li><b>표의 n 이 끝까지 산 쥐 수를 넘는 표: 확인되지 않음.</b> 표 2·3·4 의 n=8 은 배정 수 8(2.3절, PDF 2쪽)과 같다. 다만 원문에 사망·탈락·제외 문장이 하나도 없어서(★), 8마리가 실제로 끝까지 산 수인지는 원문이 말하지 않는다. 금작근에서는 “死亡3只” 문장이 있어 산 쥐 7~9마리와 표 n 10 의 모순이 문장끼리 비교로 드러났지만, 이 논문에는 그 비교의 재료인 사망 문장이 없다.</li>
<li><b>설명 없는 제외: 문장으로는 알 수 없음.</b> 제외했다는 말이 없고 표 n 과 배정 수가 같으므로 표 수준의 불일치는 없다. 표 n 이 배정 수보다 작은 곳도 없다.</li>
<li><b>검정 통계량(P, F, t)에서 n 을 역산: 할 수 없음.</b> 원문은 P 를 숫자로 인쇄하지 않고 별표(*P&lt;0.05, **P&lt;0.01, ##P&lt;0.01)만 단다. 별표는 세 단계라 n 하나를 가려내지 못한다. 그래서 아래처럼 별표가 인쇄된 n 과 모순되는지만 본다.</li>
</ul></div>
<div class=box><h2>별표가 인쇄된 n=8 과 맞나</h2>
<p>통계 절이 “group 사이 비교는 t 검정”이라고 하므로, 표 2·3 의 칸마다 약물 group 을 모형 group 과(모형은 대조와) 두 표본 t 검정하여 별표 등급을 다시 계산했다. mean·SD 는 인쇄 자리 반올림 폭 안에서 흔들었다. 비교 270개(약물 26 group × 지표 10개 + 모형 대 대조 10개). 표는 가정한 n 마다 인쇄된 별표와 맞지 않는 비교의 수이다.</p>
{n_table(summ)}
<ul>
<li><b>확인한 사실:</b> 모형 대 대조의 ## 10개는 n=6 이상에서 모두 P&lt;0.01 이라 n=8 과 맞는다(n=5 이하에서 어긋남). 약물 대 모형 별표는 어떤 n 에서도 어긋남이 53개 아래로 내려가지 않고, n=8 에서 합동분산 t 는 77개, Welch 는 71개가 어긋난다. 인쇄된 별표를 재현하는 n 이 없으므로 이 별표로 n 을 정할 수 없다.</li>
<li><b>어긋남의 방향(n=8, 합동분산 t):</b> 인쇄가 t 검정보다 약한 비교 72개, 강한 비교 5개. 강한 5개는 P 가 0.051~0.097 인데 *가 붙은 칸이며, 그림에 쓰이는 칸은 표 2 의 WBV 5 s⁻¹ PS-RRR(1:5, 6) 하나(P=0.097, ⑦)다.</li>
<li><b>해석(원문에서 확인한 것이 아님):</b> 인쇄가 약한 쪽이 대부분이므로 t 검정보다 보수적인 사후검정을 썼을 가능성이 있으나, 통계 절에는 사후검정 이름이 없어 이 방법이 무엇인지 원문으로는 정할 수 없다. 별표 판정 방법의 불명확함이지 쥐 수 문제로 읽을 근거는 아니다.</li>
</ul></div>
<div class=box><h2>Figure 6 패널 b 에 무엇을 뜻하나</h2>
<ul>
<li>그림의 세로축은 두 group SD 의 비를 제곱한 값이고 n 은 계산에 들어가지 않는다. 비교하는 두 group 모두 n=8 로 인쇄되어 있어 표 안에서 n 이 서로 다르다는 증거는 없다. 이 논문의 점은 n 때문에 뺄 이유가 확인되지 않는다.</li>
<li>다만 표 n=8 이 끝까지 산 쥐 수라는 보증은 사망 서술이 없는 상태에서 “서술이 없으니 없었다”는 읽기이다. 실제로 일부가 죽었다면 SD 는 더 적은 쥐에서 나온 값이고 분산비의 정밀도가 그만큼 낮다. 이는 원문으로는 가릴 수 없다.</li>
<li>SD 가 쥐 사이의 흔들림이라는 읽기에는 “쥐 한 마리에서 값 하나”라는 가정이 들어간다. 2.4절은 복부 대동맥 채혈 8 mL 와 측정 항목만 쓰고 마리당 측정 횟수를 쓰지 않았다(②).</li>
</ul></div>
</div><div class=right>
{''.join(cards)}
</div></div></body></html>"""
    path = OUT / 'yan2017_animal_counts.html'
    path.write_text(html, encoding='utf-8')
    print(path, len(html) // 1024, 'KB')


if __name__ == '__main__':
    main()
