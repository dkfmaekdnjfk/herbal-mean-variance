"""금작근 실험(聂浩坤 2022 학위논문)의 쥐 수 변천과 표마다 적힌 n 을 한 HTML 로 보인다.

왼쪽: 군별 쥐 수가 배정 → 사망 → 표의 n 으로 어떻게 이어지는지(원문 숫자만, 빼기는 표시).
오른쪽: 각 숫자가 나온 원문 쪽을 잘라 빨간 상자로 짚고, 직역을 붙인다.

새 설계(본체 공유 없음). 쪽 렌더링·상자 그리기 방식만 explain_overview.py 의 「빨간 상자 + 옆 설명」을 따랐다.
상자 위치는 pdftotext -bbox-layout 의 글자 좌표에서 찾고, 찾은 글자가 원문 문구와 같은지 단언한다.

실행: /tmp/cui_figure_overview_env/bin/python code/scripts/261111_cnki_fig6/explain_nie_n.py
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
PDF = ROOT / 'obsidian/99_Assets/papers/Nie2022_JinquegenShenxiao_thesis.pdf'
OUT = ROOT / 'results/runs/2611/261111_cnki_fig6/nie_n_explained'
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
# 군마다 상자 색 (출발 수의 근거를 군별로 짚는다). 빨강은 군이 아닌 숫자(70, 60, 52, 사망, n)
GCOL = {'S': (23, 160, 180), 'A0B0': (230, 120, 0), 'A1B1': (40, 150, 60), 'A1B0': (31, 100, 200),
        'A0B1': (140, 80, 190), 'Em': (120, 85, 60)}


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


# 원문 발췌: (번호, 제목, 쪽, 자를 범위 pt (x0,y0,x1,y1), 상자로 짚을 문구 또는 직접 좌표, 원문, 직역, 메모)
EXCERPTS = [
    ('0', '중문 초록 「方法」', 4, (60, 276, 540, 326),
     [T('假手术（Sham，', 'S'), T('S）组10只', 'S'), T('造模组60只', ctx='S）组10只')],
     '方法：将SD（Sprague Dawley，SD）大鼠随机分为假手术（Sham，S）组10只和造模组60只。',
     '방법: SD(Sprague Dawley) 쥐를 무작위로 가짜 수술(Sham, S)군 10마리와 모형 제작군 60마리로 나누었다.',
     '영문 초록의 같은 자리(「SD rats were randomly divided into sham-operated group (S) and modeling group」)에는 마리 수가 없다.'),
    ('1', '2.2 모형 만들기: 처음 70마리', 17, (60, 396, 540, 446),
     [T('70只SD大鼠'), T('假手术组10只', 'S'), T('造模组60只', ctx='假手术组10只')],
     '改进。70只SD大鼠适应性喂养1周，血糖及尿蛋白检测为阴性。采用完全随机法将大鼠分为假手术组10只和造模组60只。',
     '…개선하였다. SD 쥐 70마리를 1주 적응 사육하였고, 혈당 및 소변 단백 검사는 음성이었다. 완전 무작위법으로 쥐를 가짜 수술군 10마리와 모형 제작군 60마리로 나누었다.',
     ''),
    ('2', '2.2 모형 만들기: 성공 52마리', 17, (60, 594, 540, 644),
     [T('造模成功52只'), T('10', 'S', ctx='造模成功52只'), T('只假手术（S）组大鼠', 'S')],
     '取24h尿，U-mAlb>20mg·d-1时确定DKD模型建立，造模成功52只。10只假手术（S）组大鼠仅切开皮肤及肌层后缝合',
     '24시간 소변을 받아 U-mAlb > 20 mg·d⁻¹ 일 때 DKD 모형이 확립된 것으로 정하였고, 모형 제작에 성공한 것은 52마리였다. 가짜 수술(S)군 쥐 10마리는 피부와 근육층만 절개한 뒤 봉합하였고…',
     '모형 제작군 60마리 가운데 8마리(60 − 52)는 모형이 되지 않았다(이 빼기는 원문에 없고 우리가 한 것).'),
    ('3', '2.4 군 배정과 사망', 18, (60, 160, 540, 362),
     [T('将52只成模SD大鼠'), T('模型组（A0B0）12只', 'A0B0'), T('肾消通络方组', 'A1B1', ctx='将52只'), T('（A1B1）10只', 'A1B1'),
      T('金雀根组（A1B0）10只', 'A1B0'), T('肾消通络方-金雀根组（A0B1）', 'A0B1'), T('10只', 'A0B1', ctx='阳性对照恩格列净组'),
      T('阳性对照恩格列净组（Em）10只', 'Em'), T('实验期间，假手术组大鼠死亡1只，其余各'), T('组死亡3只', ctx='组死亡3只。')],
     '将52只成模SD大鼠随机分为模型组（A0B0）12只、肾消通络方组（A1B1）10只、金雀根组（A1B0）10只、肾消通络方-金雀根组（A0B1）10只、阳性对照恩格列净组（Em）10只。……连续灌胃8周。实验期间，假手术组大鼠死亡1只，其余各组死亡3只。',
     '모형이 된 SD 쥐 52마리를 무작위로 모형군(A0B0) 12마리, 신소통락방군(A1B1) 10마리, 금작근군(A1B0) 10마리, 신소통락방-금작근군(A0B1) 10마리, 양성 대조 엠파글리플로진군(Em) 10마리로 나누었다. …… 8주 동안 연속으로 위에 투여하였다. 실험 기간 중 가짜 수술군 쥐 1마리가 죽었고, 나머지 각 군에서 3마리가 죽었다.',
     'A0B1 은 같은 절 다음 문장에서 「肾消通络方去金雀根」(금작근을 뺀 신소통락방) 12.2 g/kg 을 받는다. 12 + 10 × 4 = 52 로 배정 수 합은 맞는다.'),
    ('4', '표 2 체중: n 열 (표 3–5 도 같은 n)', 36, (60, 325, 540, 612),
     [((122.0, 399.0, 136.8, 585.5), None)],
     '表2 各组大鼠体重的比较（x̄±s） / Group n: S 9, A0B0 7, EM 7, A1B1 7, A0B1 7, A1B0 7',
     '표 2 각 군 쥐 체중의 비교 (x̄±s). n 열: S 9, A0B0 7, EM 7, A1B1 7, A0B1 7, A1B0 7.',
     '표 3(공복혈당), 표 4(24시간 소변 미세알부민), 표 5(BUN·Scr) 도 같은 n 열(PDF 37–38쪽).'),
    ('5', '표 7 면역염색: n=10', 39, (95, 108, 500, 398),
     [T('s,n=10）')],
     '表7 各组大鼠肾组织CD68、iNOS蛋白表达的比较（x̄±s,n=10）',
     '표 7 각 군 쥐 콩팥 조직 CD68, iNOS 단백 발현의 비교 (x̄±s, n=10)',
     '표 안에 군마다 n 을 따로 적지 않고 제목에 n 하나만 적었다.'),
    ('6', '염색 방법 2.6.7 의 마지막 단계', 20, (60, 402, 540, 474),
     [T('11）借助光学显微镜，观察巨噬细胞标志蛋白CD68、M1型巨噬细'), T('胞标志物iNOS并摄片，采用ImageproPlus6.0软件对图片进行半定量分'), T('析。', ctx='析。')],
     '11）借助光学显微镜，观察巨噬细胞标志蛋白CD68、M1型巨噬细胞标志物iNOS并摄片，采用Imagepro Plus6.0软件对图片进行半定量分析。',
     '11) 광학 현미경을 이용하여 대식세포 표지 단백 CD68, M1형 대식세포 표지물 iNOS 를 관찰하고 사진을 찍었으며, Image-Pro Plus 6.0 소프트웨어로 사진에 대해 반정량 분석을 하였다.',
     '몇 마리에서, 한 마리당 몇 장·몇 시야를 찍었는지는 이 절과 통계 절(3장)에 없다.'),
    ('7', '표 9 Western blot: n=4', 40, (70, 108, 525, 450),
     [T('s,n=4）')],
     '表9 各组大鼠肾组织p-p38MAPK/p38MAPK、OPN、TGF-β1蛋白表达的比较（x̄±s,n=4）',
     '표 9 각 군 쥐 콩팥 조직 p-p38MAPK/p38MAPK, OPN, TGF-β1 단백 발현의 비교 (x̄±s, n=4)', ''),
    ('8', '표 11 PCR: n=8', 41, (100, 133, 520, 364),
     [T('s,n=8）')],
     '表11 各组大鼠肾组织OPN、TGF-β1 mRNA的相对表达量比较（x̄±s,n=8）',
     '표 11 각 군 쥐 콩팥 조직 OPN, TGF-β1 mRNA 상대 발현량 비교 (x̄±s, n=8)',
     'S 군 값이 1.00±0.00 으로, S 군 평균을 1 로 맞춘 상대값이다.'),
]

# 군별 수: 원문 숫자(출처 번호)와 우리가 뺀 값
GROUPS = ['S', 'A0B0', 'A1B1', 'A1B0', 'A0B1', 'Em']
GNAME = {'S': '가짜 수술', 'A0B0': '모형', 'A1B1': '신소통락방 전체', 'A1B0': '금작근만', 'A0B1': '금작근 뺀 방', 'Em': '엠파글리플로진'}
ROLE = {'A1B1': 'A+B', 'A1B0': 'A (다른 본초를 더함)', 'A0B1': 'A (금작근을 더함)', 'S': '정상 평균', 'A0B0': '모형 평균'}
ALLOC = dict(S=10, A0B0=12, A1B1=10, A1B0=10, A0B1=10, Em=10)
DEATH = dict(S=1, A0B0=3, A1B1=3, A1B0=3, A0B1=3, Em=3)
T2 = dict(S=9, A0B0=7, A1B1=7, A1B0=7, A0B1=7, Em=7)


def cell(v, cls='', note=''):
    return f'<td class="{cls}">{v}{f"<div class=note>{note}</div>" if note else ""}</td>'


def sw(g):
    return f'<span class=sw style="background:rgb{GCOL[g]}"></span>'


# 출발 수의 근거: 군마다 원문 문구와 자리 (문구는 find_box 로 쪽에서 다시 찾아 확인)
START = [
    ('S', 10, [('假手术（Sham，S）组10只', '⓪ 중문 초록, PDF 4쪽'), ('假手术组10只', '① 2.2절, PDF 17쪽'),
               ('10只假手术（S）组大鼠', '② 2.2절, PDF 17쪽')]),
    ('A0B0', 12, [('模型组（A0B0）12只', '③ 2.4절, PDF 18쪽')]),
    ('A1B1', 10, [('肾消通络方组（A1B1）10只', '③ 2.4절, PDF 18쪽')]),
    ('A1B0', 10, [('金雀根组（A1B0）10只', '③ 2.4절, PDF 18쪽')]),
    ('A0B1', 10, [('肾消通络方-金雀根组（A0B1）10只', '③ 2.4절, PDF 18쪽')]),
    ('Em', 10, [('阳性对照恩格列净组（Em）10只', '③ 2.4절, PDF 18쪽')]),
]


def start_card(fulltext):
    flat = fulltext.replace(' ', '').replace('\n', '')
    rows = []
    for g, n, quotes in START:
        assert n == ALLOC[g]
        for q, _ in quotes:
            assert q in flat, q
        rows.append(f'<tr><td>{sw(g)}<b>{g}</b> <span class=note>{GNAME[g]}</span></td><td class=num>{n}</td><td>'
                    + '<br>'.join(f'「{q}」 <span class=note>{w}</span>' for q, w in quotes) + '</td></tr>')
    n12 = flat.count('12只')
    assert n12 == 1, n12
    assert 10 + 60 == 70 and 12 + 10 * 4 == 52
    return f'''<div class=card id=x-start><h3><span class=src>★</span>출발 수 10 · 12 · 10 · 10 · 10 · 10 의 근거</h3><div class=tx>
<table class=qt><tr><th>군</th><th>출발</th><th>원문 문구 (아래 발췌의 같은 색 상자)</th></tr>{''.join(rows)}</table>
<ul class=chk>
<li><b>합이 맞는다:</b> 처음 70마리 = 가짜 수술 10 + 모형 제작 60 (⓪①). 모형 성공 52마리 (②) = 12 + 10 + 10 + 10 + 10 (③).</li>
<li><b>모델군 12 의 출처는 한 곳뿐:</b> 원문 전체 글자에서 「12只」 는 ③ 의 「模型组（A0B0）12只」 한 번만 나온다(코드로 셈). 성공 52 와 합이 맞으므로 12 는 오기가 아니라 배정 수로 읽힌다.</li>
<li><b>가짜 수술군 10 은 세 곳</b>(⓪ 초록, ① 2.2 앞, ② 2.2 끝)에서 같다.</li>
<li><b>마리 수가 없는 곳(확인함):</b> 영문 초록 방법(「randomly divided into sham-operated group (S) and modeling group」), 표 1(2×2 析因设计, 군 이름만).</li>
</ul></div></div>'''


def table_html():
    alive = {g: ALLOC[g] - DEATH[g] for g in GROUPS}
    rows = []
    rows.append('<tr><th>군<div class=note>색 = 원문 상자 색</div></th>' + ''.join(f'<th>{sw(g)}<b>{g}</b><div class=note>{GNAME[g]}</div>'
                                             f'{f"<div class=role>{ROLE[g]}</div>" if g in ROLE else ""}</th>' for g in GROUPS) + '</tr>')
    rows.append('<tr><th>배정 <span class=src>⓪–③</span></th>' + ''.join(cell(ALLOC[g]) for g in GROUPS) + '</tr>')
    rows.append('<tr><th>8주 동안 사망 <span class=src>③</span></th>' + ''.join(cell(f'−{DEATH[g]}') for g in GROUPS) + '</tr>')
    rows.append('<tr><th>끝까지 산 쥐<div class=note>배정 − 사망 (우리가 뺌)</div></th>'
                + ''.join(cell(alive[g], 'calc') for g in GROUPS) + '</tr>')
    rows.append('<tr><th>표 2–5 n <span class=src>④</span><div class=note>체중·혈당·소변·혈액</div></th>'
                + ''.join(cell(T2[g], 'ok' if T2[g] == alive[g] else 'bad', '' if T2[g] == alive[g] else f'빼기로는 {alive[g]}')
                          for g in GROUPS) + '</tr>')
    for lab, src, n, what in (('표 7 n', '⑤', 10, 'CD68·iNOS 염색'), ('표 11 n', '⑧', 8, 'OPN·TGF-β1 mRNA'),
                              ('표 9 n', '⑦', 4, 'Western blot')):
        rows.append(f'<tr><th>{lab} <span class=src>{src}</span><div class=note>{what}</div></th>'
                    + ''.join(cell(n, 'bad' if n > alive[g] else 'ok', f'산 쥐 {alive[g]}마리' if n > alive[g] else '')
                              for g in GROUPS) + '</tr>')
    return '<table class=grid>' + '\n'.join(rows) + '</table>'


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


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cards = []
    with tempfile.TemporaryDirectory() as tmp:
        imgs = {}
        for num, title, pg, crop, targets, zh, ko, memo in EXCERPTS:
            if pg not in imgs:
                imgs[pg] = render(pg, tmp)
            boxes = [(t[0], RED) if isinstance(t, tuple) else (find_box(pg, t['n'], t['ctx']), GCOL[t['g']] if t['g'] else RED)
                     for t in targets]
            for b, _ in boxes:
                assert crop[0] <= b[0] and b[2] <= crop[2] and crop[1] <= b[1] and b[3] <= crop[3], (num, b, crop)
            b64 = crop_with_boxes(imgs[pg], crop, boxes)
            cards.append(f'<div class=card id=x{num}><h3><span class=src>{"⓪①②③④⑤⑥⑦⑧"[int(num)]}</span>{title} '
                         f'<span class=pg>PDF {pg}쪽</span></h3><img alt="원문 {pg}쪽 발췌" src="data:image/png;base64,{b64}">'
                         f'<div class=tx><div class=zh>{zh}</div><div class=ko>{ko}</div>'
                         f'{f"<div class=memo>{memo}</div>" if memo else ""}</div></div>')
    # 표 2 n 열 상자 안 글자가 9,7,7,7,7,7 인지 확인
    t2 = [c[0] for chars in page_chars(36) for c in chars if 122 <= c[1] and c[2] <= 137 and 440 <= c[3] <= 585]
    assert t2 == list('977777'), t2
    fulltext = subprocess.run(['pdftotext', str(PDF), '-'], capture_output=True, text=True, check=True).stdout
    cards.insert(0, start_card(fulltext))
    variance = """
<div class=box><h2>n 이 정확하지 않으면 분산 값이 흔들리나?</h2>
<ul>
<li><b>그림의 숫자는 그대로다.</b> 세로축은 두 군 SD 의 비를 제곱한 값 (s<sub>A+B</sub> / s<sub>A</sub>)², 가로축은 평균만 쓴다. n 은 어느 계산에도 들어가지 않는다.</li>
<li>표 하나 안에서는 모든 군에 같은 n 이 적혀 있다. 그래서 ± 뒤의 값이 SD 가 아니라 표준오차(SD ÷ √n)였더라도 두 군의 비에서는 n 이 지워져 분산비가 같다.</li>
<li><b>흔들리는 것은 뜻과 정밀도다.</b>
 ① 10 이 쥐 수가 아니라 시야·사진 수라면, 그 SD 에는 쥐 사이 차이에 같은 쥐 안 사진 사이 차이가 섞인다. 그러면 분산비는 「본초를 더해 동물 사이 흔들림이 줄었나」를 그대로 나타내지 않는다.
 ② 실제로 몇 마리에서 잰 값인지에 따라, 같은 실험을 되풀이했을 때 분산비가 얼마나 달라질지(정밀도)가 달라진다. 쥐가 적을수록 더 크게 달라진다.</li>
<li>원문에는 단위가 없어서 둘 중 무엇인지 정할 수 없다. 표 제목의 n 이 군 배정 수(10)를 옮겨 적은 것일 가능성도 있다.</li>
</ul></div>"""
    html = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>금작근 실험 쥐 수</title><style>{CSS}</style></head><body>
<header><h1>금작근 실험(聂浩坤 2022 학위논문): 쥐 수는 어떻게 변했고, 표마다 n 은 얼마로 적혔나</h1>
<p>Figure 6 패널 e 의 원문. 왼쪽 표의 숫자 옆 붉은 번호(①–⑧)가 오른쪽 원문 발췌와 이어진다. 원문 파일: <code>obsidian/99_Assets/papers/Nie2022_JinquegenShenxiao_thesis.pdf</code></p></header>
<div class=wrap><div class=left>
<div class=flow><span class=b>SD 쥐 70 <span class=src>①</span></span><span class=ar>→</span><span class=b>가짜 수술 10</span><span class=ar>+</span>
<span class=b>모형 제작 60 <span class=src>①</span></span><span class=ar>→</span><span class=b>모형 성공 52 <span class=src>②</span></span>
<span class=b style="border-style:dashed">모형 실패로 빠짐 8 <span class=note>(60 − 52, 우리가 뺌)</span></span><span class=ar>→</span><span class=b>5개 군으로 배정 52 <span class=src>③</span></span>
<span class=b>6개 군 합 = 10 + 52 = 62</span></div>
{table_html()}
<div class=legend><span style="background:var(--calc)">우리가 뺀 값</span><span style="background:var(--ok)">빼기와 맞음 또는 그 이하</span><span style="background:var(--bad);outline:2px solid var(--badline)">끝까지 산 쥐보다 크거나 빼기와 다름</span></div>
<div class=box><h2>무엇이 맞고 무엇이 안 맞나</h2>
<ul>
<li>우리 그림의 비교는 A1B0 → A1B1(다른 본초를 더함), A0B1 → A1B1(금작근을 더함). 세 군 모두 10마리에서 3마리가 죽어 7마리이고, 표 2–5 의 n 7 과 맞는다.</li>
<li><b>표 7(염색) n=10:</b> 어느 군도 끝까지 산 쥐가 10마리가 아니다(많아야 9). 제목의 n 하나가 모든 군에 붙어 있으므로 이 10 은 군마다 산 쥐 수일 수 없다. 무엇을 센 수인지는 방법 ⑥ 과 통계 절에 없다.</li>
<li><b>표 11(PCR) n=8:</b> 우리가 쓰는 세 군(7마리)보다 크다.</li>
<li><b>표 9(Western) n=4:</b> 산 쥐보다 작다. 일부 쥐만 골랐을 수 있다(골랐다는 말은 없음).</li>
<li><b>모형군 A0B0:</b> 12 − 3 = 9 인데 표 2–5 는 7. 원문만으로는 설명되지 않는다. 모형군은 분산비 계산에 쓰지 않고, 가로축 분모에 평균만 들어간다.</li>
<li>「其余各组死亡3只」을 「나머지 군 합쳐 3마리」로 읽어도, 가짜 수술군은 10 − 1 = 9 라서 「모든 군 n=10」은 성립하지 않는다.</li>
</ul></div>
{variance}
</div><div class=right>
{''.join(cards)}
</div></div></body></html>"""
    path = OUT / 'nie_animal_counts.html'
    path.write_text(html, encoding='utf-8')
    print(path, len(html) // 1024, 'KB')


if __name__ == '__main__':
    main()
