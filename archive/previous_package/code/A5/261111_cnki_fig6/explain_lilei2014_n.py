"""李磊 Li Lei 2014 학위논문(栀子柏皮汤 拆方, 6장)의 쥐 수 흐름과 표마다 적힌 n 을 한 HTML 로 보인다.

Figure 6 패널 c 의 원문. 그림에 쓴 표: 표 5-1, 5-2, 6-3, 6-4(모두 6장 안의 표).
왼쪽: group 별 배정, 사망·제외, 표마다 n, 역산 결과(원문 숫자만, 더한 값은 표시).
오른쪽: 각 숫자가 나온 원문 쪽을 잘라 빨간 상자로 짚고 직역을 붙인다.

explain_nie_n.py 를 복사해 쪽 렌더링·글자 좌표(page_chars, find_box)·상자 그리기·CSS 를 그대로 두고, 발췌·표·판정만 바꿨다.
상자 위치는 pdftotext -bbox-layout 글자 좌표에서 찾고 찾은 글자가 원문 문구와 같은지 단언한다.
먼저 check_lilei2014_n_from_p.py 를 실행해 n_check/lilei2014/*.csv 를 만들어 둔다(scipy 필요: system python3 로 실행).

실행: /tmp/cui_figure_overview_env/bin/python -I code/scripts/261111_cnki_fig6/explain_lilei2014_n.py
"""
import base64
import csv
import io
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
PDF = ROOT / 'obsidian/99_Assets/papers/LiLei2014_Zhizibaipi_thesis.pdf'
OUT = ROOT / 'results/runs/2611/261111_cnki_fig6/n_check/lilei2014'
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


def find_box(pg, needle, ctx=None, nth=None):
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
    if nth is not None:
        hits.sort(key=lambda b: b[1])
        return hits[nth]
    assert len(hits) == 1, (pg, needle, len(hits))
    return hits[0]


def render(pg, tmp):
    stem = Path(tmp) / f'p{pg}'
    subprocess.run(['pdftoppm', '-f', str(pg), '-l', str(pg), '-r', str(DPI), '-png', '-singlefile', str(PDF), str(stem)],
                   check=True)
    return Image.open(f'{stem}.png').convert('RGB')


RED = (214, 39, 40)
# 군마다 상자 색 (출발 수의 근거를 군별로 짚는다). 빨강은 군이 아닌 숫자(70, 60, 52, 사망, n)
GCOL = {'S': (23, 160, 180), 'A0B0': (230, 120, 0), 'A1B1': (40, 150, 60), 'A1B0': (31, 100, 200),
        'A0B1': (140, 80, 190), 'Em': (120, 85, 60)}


def T(needle, g=None, ctx=None, nth=None):
    return dict(n=needle, g=g, ctx=ctx, nth=nth)


def crop_with_boxes(img, crop_pt, boxes_pt, pad=2.5):
    im = img.copy()
    d = ImageDraw.Draw(im)
    for b, col in boxes_pt:
        d.rectangle([(b[0] - pad) * S, (b[1] - pad) * S, (b[2] + pad) * S, (b[3] + pad) * S], outline=col, width=5)
    c = im.crop([int(v * S) for v in crop_pt])
    buf = io.BytesIO()
    c.save(buf, 'PNG', optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


CSS = """
:root{--bg:#ffffff;--ink:#1d1d1f;--ink2:#5a5a5f;--line:#d9d9de;--card:#f6f6f8;--ok:#e8f3ec;--none:#f0f0f0;--bad:#fbe6e4;--badline:#c8372d;--calc:#eef1f8;--accent:#25498A}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#17181b;--ink:#ececf0;--ink2:#a3a3ad;--line:#33343a;--card:#202126;--ok:#1d3326;--none:#2a2b30;--bad:#3d1f1c;--badline:#ff7a6e;--calc:#1f2738;--accent:#8fb0ec}}
:root[data-theme="dark"]{--bg:#17181b;--ink:#ececf0;--ink2:#a3a3ad;--line:#33343a;--card:#202126;--ok:#1d3326;--none:#2a2b30;--bad:#3d1f1c;--badline:#ff7a6e;--calc:#1f2738;--accent:#8fb0ec}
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
td.none{background:var(--none);font-size:12px;font-weight:400}th.used{background:var(--card)}
"""

# 원문 발췌: (번호, 제목, 쪽, 자를 범위 pt (x0,y0,x1,y1), 상자로 짚을 문구 목록, 원문, 직역, 메모)
EXCERPTS = [
    ('0', '6.1.1 실험 동물: 80마리', 60, (60, 178, 545, 222),
     [T('80只')],
     '6.1.1 实验动物 SD 大鼠，SPF 级，雄性，80只，体重(180-220)g，由湖南斯莱克景达实验动物有限公司提供，许可证号 SCXK(湘）2011-0003。',
     '6.1.1 실험 동물. SD 쥐, SPF 등급, 수컷, 80마리, 체중 (180–220) g, 후난 스레이커 징다 실험동물 유한공사 제공, 허가증 번호 SCXK(湘) 2011-0003.',
     '6장(拆方 실험)의 출발 수.'),
    ('1', '6.2.1 분조: 10개 group 에 group 마다 8마리', 61, (60, 400, 545, 472),
     [T('80只'), T('10组'), T('每组8只')],
     '将80只 SD 大鼠随机分10组，每组8只，即正常组、阳黄证模型组、阳性药组、全方组、栀子黄柏组、栀子甘草组、黄柏甘草组、栀子组、黄柏组和甘草组。',
     'SD 쥐 80마리를 무작위로 10개 group 으로 나누어 group 마다 8마리로 하였다. 곧 정상 group, 양황증 모형 group, 양성 약 group, 전방 group, 치자황백 group, 치자감초 group, 황백감초 group, 치자 group, 황백 group, 감초 group.',
     '10 × 8 = 80 으로 출발 수의 합이 맞는다(이 곱셈은 원문에 없고 우리가 한 것). 모든 group 이 같은 8마리다.'),
    ('2', '6.2.1 채혈·간 적출 문장', 61, (60, 685, 545, 765),
     [T('实验期间，各组均自由饮食饮水')],
     '实验期间，各组均自由饮食饮水。ANIT 灌胃48h 后，乙醚麻醉，摘取眼球快速取血，并于冰台中迅速分离肝脏组织，用于病理切片和肝脏组织生化指标的检测。',
     '실험 기간 중 각 group 은 모두 자유롭게 먹고 마셨다. ANIT 위 투여 48 h 뒤 에테르로 마취하고 안구를 적출하여 빠르게 채혈하였으며, 얼음 위에서 신속히 간 조직을 분리하여 병리 절편과 간 조직 생화학 지표 검측에 쓰였다.',
     '금작근 논문의 "실험 기간 중 … 사망" 에 해당하는 문장이 이 자리에 없다. 한 마리에서 혈액과 간 한 조각을 얻는다고 읽히며, 몇 마리를 어느 검사에 나누었다는 말도 없다.'),
    ('3', '6.2.3 병리 점수식', 62, (60, 232, 545, 322),
     [T('积分数=（肝细胞浑浊、水肿×1'), T('+炎细胞浸润×2')],
     '积分数=（肝细胞浑浊、水肿×1+肝细胞变性、点状坏死×2+肝细胞片状坏死×3）+炎细胞浸润×2，求出各组积分（x̄±s）。',
     '점수 = (간세포 혼탁·부종 ×1 + 간세포 변성·점상 괴사 ×2 + 간세포 편상 괴사 ×3) + 염증 세포 침윤 ×2, 각 group 의 점수(x̄±s)를 구하였다.',
     '각 항목의 정도가 정수이면 한 마리의 점수는 정수다(우리의 읽기). 표 6-4 점수의 n 을 정수 조합으로 확인한 근거(왼쪽 아래 표).'),
    ('4', '6.2.4 통계 분석', 62, (60, 325, 545, 372),
     [T('t检验')],
     '统计学处理采用 SPSS19.0软件，t 检验，数据结果用均数±标准差（x̄±s）表示。组间比较方法，P<0.05为有统计学意义。',
     '통계 처리는 SPSS 19.0 소프트웨어를 사용하여 t 검정으로 하였고, 데이터 결과는 평균±표준편차(x̄±s)로 나타내었다. group 사이 비교 방법은 P<0.05 를 통계적으로 의의가 있다고 하였다.',
     '분산분석·사후검정에 관한 말이 없고, 어느 표에도 P 숫자는 없다(별표만). 그래서 P 에서 n 을 역산할 수 없다.'),
    ('5', '6.3.1 쥐 상태', 62, (60, 405, 545, 470),
     [T('各组大鼠造模前生长状况和精神状况良好')],
     '各组大鼠造模前生长状况和精神状况良好，饮水饮食正常，被毛光滑、关泽度较好，粪便呈现颗粒状；造模过程中，除正常组外，其余各组均表现为大鼠皮毛粗糙、发黄且光泽度明显降低，体重减轻明显，…',
     '각 group 쥐는 모형 제작 전 생장 상태와 정신 상태가 좋았고, 물과 먹이 섭취가 정상이었으며, 털이 매끄럽고 광택 정도가 비교적 좋았고, 대변은 알갱이 모양이었다; 모형 제작 과정에서 정상 group 을 제외한 나머지 각 group 은 쥐의 털이 거칠고 누렇게 되며 광택이 뚜렷이 줄고, 체중이 뚜렷이 줄었으며, …',
     '결과 절의 첫 문장도 상태 서술뿐이고 사망·탈락이 없다. 책 전체 글자에서 "死亡"은 19쪽 문헌 고찰에만 나온다(코드로 셈).'),
    ('6', '표 5-1: n=8 (ALT, AST, TBIL)', 63, (90, 95, 545, 180),
     [T('（x\uf0b1s,n\uf03d8）', ctx='响（', nth=0)],
     '表5-1 栀子柏皮汤及其拆方对阳黄证大鼠血清中 ALT，AST，TBIL 含量的影响（x̄±s, n=8）',
     '표 5-1 치자백피탕 및 그 분해 처방이 양황증 쥐 혈청 ALT, AST, TBIL 함량에 미치는 영향 (x̄±s, n=8)',
     '표 안에 group 마다 n 을 따로 적지 않고 제목에 하나만 적었다. 번호는 5-1 이지만 6장 안의 표다(5장의 표는 4-1 부터 4-5).'),
    ('7', '표 5-2: n=8 (TBA, C3, C4)', 63, (90, 520, 545, 605),
     [T('（x\uf0b1s,n\uf03d8）', ctx='响（', nth=1)],
     '表5-2 栀子柏皮汤及其拆方对阳黄证大鼠血清 TBA 含量和补体 C3，C4的影响（x̄±s, n=8）',
     '표 5-2 치자백피탕 및 그 분해 처방이 양황증 쥐 혈청 TBA 함량과 보체 C3, C4 에 미치는 영향 (x̄±s, n=8)',
     'C4 의 SD 는 0.001 로 한 자리 유효숫자라서 이 지표의 SD 비는 반올림에 크게 흔들린다(그림 값과는 별개의 문제).'),
    ('8', '표 6-3: n=8 (MDA, SOD)', 64, (60, 350, 545, 435),
     [T('（x\uf0b1s,n\uf03d8）', ctx='影响')],
     '表6-3 栀子柏皮汤及其拆方对大鼠肝组织 MDA，SOD 活性的影响（x̄±s, n=8）',
     '표 6-3 치자백피탕 및 그 분해 처방이 쥐 간 조직 MDA, SOD 활성에 미치는 영향 (x̄±s, n=8)',
     ''),
    ('9', '표 6-4: n=8 (간 병변 점수)', 65, (60, 325, 545, 670),
     [T('（n＝8）', ctx='积分的影响')],
     '表6-4 栀子柏皮汤对阳黄证大鼠肝脏病变积分的影响（n＝8）',
     '표 6-4 치자백피탕이 양황증 쥐 간 병변 점수에 미치는 영향 (n=8)',
     '병변 정도 네 칸(-, +, ++, +++)의 마리 수를 가로로 더하면 10개 group 모두 8이다(우리가 더함). 이 표만 정도별 마리 수가 있어 n 을 표 안에서 직접 센다.'),
    ('10', '5장은 다른 실험: 56마리, 7개 group', 53, (60, 305, 545, 352),
     [T('56只'), T('每组8只')],
     '将56只 SD 大鼠随机分7组，每组8只，即正常组、湿热模型组、阳黄证模型组、阳性药组、栀子柏皮汤低剂量组、栀子柏皮汤中剂量组和栀子柏皮汤高剂量组。',
     'SD 쥐 56마리를 무작위로 7개 group 으로 나누어 group 마다 8마리로 하였다. 곧 정상 group, 습열 모형 group, 양황증 모형 group, 양성 약 group, 치자백피탕 저용량 group, 중용량 group, 고용량 group.',
     '전방의 용량 3단계(2.0, 4.0, 8.0 g/kg) 실험이며 표는 4-1–4-5 다. Figure 6 패널 c 의 단일 본초·두 본초 비교는 6장 표에서 왔으므로 이 쪽은 쓰지 않는다. 56 = 7 × 8 (우리가 곱함).'),
    ('11', '7장도 80마리', 68, (60, 668, 545, 738),
     [T('80只')],
     '7.1.4 实验动物 SD 大鼠，SPF 级，雄性，80只，体重(180-220)g，…',
     '7.1.4 실험 동물. SD 쥐, SPF 등급, 수컷, 80마리, 체중 (180–220) g, …',
     '7장(함약 혈청의 스펙트럼-효능 관계)은 69쪽에서 "按照6.2.1建立大鼠中医阳黄证模型" 로 같은 방법을 쓴다고만 하며, 6장의 80마리와 같은 쥐인지 따로 80마리인지는 적지 않았다. 그림에 쓴 표는 6장 것이다.'),
]
NUM = ['⓪', '①', '②', '③', '④', '⑤', '⑥', '⑦', '⑧', '⑨', '⑩', '⑪']

GROUPS = ['정상', '모형', '양성약', '전방', '치자+황백', '치자+감초', '황백+감초', '치자', '황백', '감초']
GCH = ['正常组', '阳黄证模型组', '阳性药组', '全方组', '栀子黄柏组', '栀子甘草组', '黄柏甘草组', '栀子组', '黄柏组', '甘草组']
USED = {'치자': 'A (단일 본초)', '황백': 'A (단일 본초)', '감초': 'A (단일 본초)',
        '치자+황백': 'A+B, 다음 단계의 A', '치자+감초': 'A+B, 다음 단계의 A', '황백+감초': 'A+B, 다음 단계의 A',
        '전방': 'A+B (세 본초 전체)'}
ALLOC = 8
TBLN = {'표5-1': 8, '표5-2': 8, '표6-3': 8, '표6-4': 8}
GRADES = [(7, 1, 0, 0), (0, 1, 2, 5), (3, 2, 3, 0), (4, 1, 3, 0), (2, 3, 2, 1), (2, 2, 3, 1), (0, 2, 3, 3), (0, 3, 2, 3), (0, 2, 3, 3), (0, 2, 2, 4)]

CHK = ROOT / 'results/runs/2611/261111_cnki_fig6/n_check/lilei2014'
EFF = ROOT / 'results/runs/2611/261111_cnki_cui_like/cnki_run/effects.csv'
PLOT = ROOT / 'results/runs/2611/261111_cnki_fig6/main_v15/fig6_main_v15_plot_data.csv'


def read_csv(p):
    with open(p, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def cell(v, cls='', note=''):
    return f'<td class="{cls}">{v}{f"<div class=note>{note}</div>" if note else ""}</td>'


def figure_n_check():
    """그림에 쓴 행의 nA·nAB 와 표를 코드로 확인한다."""
    eff = [r for r in read_csv(EFF) if 'LiLei2014' in r['key']]
    plot = [r for r in read_csv(PLOT) if r['set'] == 'zhizibaipi_lilei2014']
    ns = {r['nA'] for r in eff} | {r['nAB'] for r in eff} | {r['nA'] for r in plot} | {r['nAB'] for r in plot}
    assert ns == {'8.0'}, ns
    tabs = sorted({r['table'] for r in plot})
    return len(eff), len(plot), tabs, sorted({r['group_A'] for r in plot} | {r['group_AB'] for r in plot})


def doc_checks():
    """원문 글자 검사: 사망·제외 어휘가 6장(60–69쪽)에 없고 문서 전체에서 19쪽에만 있는지."""
    hits = {}
    for pg in range(1, 91):
        t = subprocess.run(['pdftotext', '-f', str(pg), '-l', str(pg), str(PDF), '-'], capture_output=True, text=True, check=True).stdout
        t = t.replace(' ', '').replace('\n', '')
        for w in ('死亡', '淘汰', '剔除', '脱落', '意外', '存活'):
            if w in t:
                hits.setdefault(w, []).append(pg)
    assert hits == {'死亡': [19]}, hits
    return hits


def left_tables(figinfo):
    sc = read_csv(CHK / 'score_integer_check.csv')
    star = read_csv(CHK / 'star_vs_n.csv')
    miss = read_csv(CHK / 'starred_but_nonsignificant_n8.csv')
    # 표 6-4: 모든 group 에서 가능한 n 의 교집합
    common0 = set(range(4, 17))
    common1 = set(range(4, 17))
    for r in sc:
        common0 &= {int(x) for x in r['n_ok_ddof0'].split()}
        common1 &= {int(x) for x in r['n_ok_ddof1'].split()} if r['n_ok_ddof1'] else set()
    assert common0 == {8, 16}, common0
    n1_groups = [r['group'] for r in sc if '8' in r['n_ok_ddof1'].split()]
    # 1: group 별 흐름 표
    rows = ['<tr><th>group<div class=note>그림에 쓴 7개는 음영</div></th><th>배정 <span class=src>①</span></th><th>사망·제외 <span class=src>②⑤</span></th>'
            '<th>표 5-1 n <span class=src>⑥</span></th><th>표 5-2 n <span class=src>⑦</span></th><th>표 6-3 n <span class=src>⑧</span></th>'
            '<th>표 6-4 n <span class=src>⑨</span></th><th>표 6-4 등급 마리 수 합<div class=note>우리가 더함</div></th></tr>']
    for g, ch, gr in zip(GROUPS, GCH, GRADES):
        assert sum(gr) == 8
        used = g in USED
        rows.append(f'<tr><th class="{"used" if used else ""}"><b>{g}</b><div class=note>{ch}</div>'
                    f'{f"<div class=role>{USED[g]}</div>" if used else ""}</th>' + cell(ALLOC) + cell('서술 없음', 'none')
                    + ''.join(cell(TBLN[t]) for t in ('표5-1', '표5-2', '표6-3', '표6-4')) + cell(sum(gr), 'calc') + '</tr>')
    grid = '<table class=grid>' + '\n'.join(rows) + '</table>'
    # 2: 역산 표
    def agg(tab, n, col):
        return sum(int(r[col]) for r in star if r['table'] == tab and r['n_tried'] == str(n))
    inv = ['<tr><th>표</th><th>인쇄된 n</th><th>원문 P 를 재현하는 n</th><th>별표는 있는데 t 검정 P≥0.05<div class=note>n=8 / n=12</div></th>'
           '<th>별표 없는데 P<0.05<div class=note>n=8 / n=12</div></th></tr>']
    for tab, what in (('표5-1', 'ALT·AST·TBIL'), ('표5-2', 'TBA·C3·C4'), ('표6-3', 'MDA·SOD'), ('표6-4', '병변 점수')):
        inv.append(f'<tr><th>{tab}<div class=note>{what}</div></th>' + cell(8) + cell('P 숫자 없음<br>역산 불가', 'none')
                   + cell(f'{agg(tab, 8, "starred_but_P_ge_0_05")} / {agg(tab, 12, "starred_but_P_ge_0_05")}',
                          'bad' if agg(tab, 12, 'starred_but_P_ge_0_05') else 'ok')
                   + cell(f'{agg(tab, 8, "unstarred_but_P_lt_0_05")} / {agg(tab, 12, "unstarred_but_P_lt_0_05")}') + '</tr>')
    inv_t = '<table class=grid>' + ''.join(inv) + '</table>'
    sc_rows = ['<tr><th>표 6-4 group</th><th>점수</th><th>정수 점수로 mean·SD 가 맞는 n<div class=note>SD 분모 n / 분모 n−1</div></th></tr>']
    for r in sc:
        sc_rows.append(f'<tr><th>{r["group"]}</th>' + cell(f'{r["mean"]}±{r["sd"]}') + cell(f'{r["n_ok_ddof0"].replace(" ", ", ")}<br>/ {r["n_ok_ddof1"].replace(" ", ", ") or "없음"}') + '</tr>')
    sc_t = '<table class=grid>' + ''.join(sc_rows) + '</table>'
    return grid, inv_t, sc_t, miss, n1_groups


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cards = []
    with tempfile.TemporaryDirectory() as tmp:
        imgs = {}
        for num, title, pg, crop, targets, zh, ko, memo in EXCERPTS:
            if pg not in imgs:
                imgs[pg] = render(pg, tmp)
            boxes = [(find_box(pg, t['n'], t['ctx'], t['nth']), RED) for t in targets]
            for b, _ in boxes:
                assert crop[0] <= b[0] and b[2] <= crop[2] and crop[1] <= b[1] and b[3] <= crop[3], (num, b, crop)
            b64 = crop_with_boxes(imgs[pg], crop, boxes)
            cards.append(f'<div class=card id=x{num}><h3><span class=src>{NUM[int(num)]}</span>{title} '
                         f'<span class=pg>PDF {pg}쪽</span></h3><img alt="원문 {pg}쪽 발췌" src="data:image/png;base64,{b64}">'
                         f'<div class=tx><div class=zh>{zh}</div><div class=ko>{ko}</div>'
                         f'{f"<div class=memo>{memo}</div>" if memo else ""}</div></div>')
    hits = doc_checks()
    figinfo = figure_n_check()
    grid, inv_t, sc_t, miss, n1_groups = left_tables(figinfo)
    miss_rows = ''.join(f'<li>{r["table"]} {r["endpoint"]}, {r["group"]} 대 {r["versus"]}: 원문 윗첨자 {r["printed_sup"]}), t 검정 P = {r["P_student_n8"]}</li>' for r in miss)
    html = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>치자백피탕 실험 쥐 수</title><style>{CSS}</style></head><body>
<header><h1>치자백피탕 분해 처방 실험(李磊 2014 학위논문): 쥐 수는 어떻게 변했고, 표마다 n 은 얼마로 적혔나</h1>
<p>Figure 6 패널 c 의 원문(6장 栀子柏皮汤及其拆方对阳黄证大鼠的治疗作用研究). 그림에 쓴 표는 표 5-1, 표 5-2, 표 6-3, 표 6-4. 왼쪽 표의 붉은 번호(⓪–⑪)가 오른쪽 원문 발췌와 이어진다. 원문 파일: <code>obsidian/99_Assets/papers/LiLei2014_Zhizibaipi_thesis.pdf</code></p></header>
<div class=wrap><div class=left>
<div class=flow><span class=b>SD 쥐 80 <span class=src>⓪</span></span><span class=ar>→</span><span class=b>10개 group × 8마리 <span class=src>①</span></span>
<span class=ar>→</span><span class=b>ANIT 투여 48 h 뒤 채혈·간 적출 <span class=src>②</span></span><span class=ar>→</span>
<span class=b>표 5-1, 5-2, 6-3, 6-4 모두 n=8 <span class=src>⑥–⑨</span></span>
<span class=b style="border-style:dashed">사망·제외 문장: 없음 <span class=note>(60–69쪽 읽음, "死亡"은 19쪽 문헌 고찰뿐)</span></span></div>
{grid}
<div class=legend><span style="background:var(--calc)">우리가 더한 값</span><span style="background:var(--ok)">원문 숫자, 배정과 같음</span><span style="background:var(--none)">원문에 서술이 없음</span></div>
<div class=box><h2>판정</h2>
<ul>
<li><b>n 이 생존 수를 넘는 표: 없다.</b> 배정은 모든 group 에서 8(① 61쪽)이고, 사망·제외·탈락을 적은 문장이 6장에 없다(②⑤ 와 책 전체 글자 검색). 네 표 모두 n=8 이므로 표의 n 은 배정과 같다.</li>
<li><b>설명 없는 제외: 없다.</b> 배정 8 에서 표 8 로 줄어든 group 이 없다. 금작근처럼 표 n 이 배정 합에서 빠진 수와 어긋나는 일이 없다.</li>
<li><b>표 6-4 에서 n=8 을 표 안에서 직접 센다.</b> 병변 정도 네 칸의 마리 수가 10개 group 모두 합 8 이다(⑨). 점수 mean×n 이 정수가 되는 n 은 모든 group 에 공통으로 8 과 16 뿐이다(아래 표).</li>
<li><b>표 5-1·5-2·6-3 의 n 을 P 에서 역산하지 못한다.</b> 원문은 P 숫자 없이 별표(1–4)만 인쇄한다(④). 인쇄된 n=8 이 모순된다고도, 맞다고도 이 방법으로는 말할 수 없다. 별표는 모형 대 정상(1, 2), 나머지 대 모형(3, 4) 으로 읽었다.</li>
<li><b>별표 자체가 t 검정과 어긋나는 자리가 있다(n 문제가 아니다).</b> n=8 에서 별표는 있는데 t 검정 P 가 0.05 이상인 비교 {len(miss)}개:<ul>{miss_rows}</ul>
 n 을 12 로 키워도 3개(표 6-3 MDA 치자+감초 P=0.108, 표 6-4 황백+감초 P=0.301, 표 6-4 치자 P=0.197)는 별표가 있는데 P≥0.05 다. 반대로 별표가 없는데 n=8 에서 P&lt;0.05 인 비교도 4개 있다. 그래서 별표는 n 의 단서로 쓰지 않는다. 원문이 t 검정이라고 쓴 것(④)과 인쇄된 mean±SD 로는 이 별표가 재현되지 않는다는 사실만 기록한다.</li>
<li><b>표 6-4 SD 의 분모.</b> 정수 점수 8개로 mean±SD 가 맞는 조합은 SD 분모를 n 으로 둘 때 10개 group 모두에서 있고, 분모를 n−1 로 두면 {len(n1_groups)}개 group({', '.join(n1_groups)})에서만 있다. 점수가 마리당 정수라는 읽기(③)가 맞다면 이 표의 SD 는 분모 n 이다. 두 group 의 n 이 같으므로 SD 비는 분모와 무관하다.</li>
<li><b>그림에 쓴 값은 영향 없다.</b> 그림에 쓴 비교는 9개(단일 본초 → 두 본초 6개, 두 본초 → 전방 3개)이고 effects.csv {figinfo[0]}행, 그림 데이터 {figinfo[1]}행(표 {', '.join(figinfo[2])} 의 9개 지표)이 모두 nA=nAB=8 이다. 정상·모형·양성 약 group 은 그림에 쓰지 않았다.</li>
</ul></div>
<div class=box><h2>표 6-4 점수로 본 n 역산 (정수 점수 가정)</h2>{sc_t}</div>
<div class=box><h2>별표 판정과 n (P 재현 대신)</h2>{inv_t}
<p class=note>t 검정은 인쇄된 mean±SD 와 같은 n 으로 독립 두 표본(Student). 반올림 폭 안에서 흔든 최소 어긋남과 Welch 결과는 <code>n_check/lilei2014/star_vs_n.csv</code>.</p></div>
</div><div class=right>
{''.join(cards)}
</div></div></body></html>"""
    path = OUT / 'lilei2014_animal_counts.html'
    path.write_text(html, encoding='utf-8')
    print(path, len(html) // 1024, 'KB', hits, figinfo)


if __name__ == '__main__':
    main()
