"""황기+갈근 실험(刘烨 2014, 刘倩 2017 학위논문)의 쥐 수 흐름과 표마다 적힌 n 을 한 HTML 로 보인다.

왼쪽: group 별 쥐 수가 배정 → 사망·모형 안 됨 → 표의 n 으로 어떻게 이어지는지(원문 숫자만, 빼기는 표시)와,
표마다 「인쇄된 n / 원문 P 를 재현하는 n」(check_liu2014_2017_n_from_p.py 의 결과 CSV).
오른쪽: 각 숫자가 나온 원문 쪽을 잘라 빨간 상자로 짚고, 직역을 붙인다.

본체 로직 재사용: explain_nie_n.py(금작근)에서 cp 한 뒤 쪽 렌더링(render), 글자 좌표 찾기(page_chars, find_box),
상자 그리기(crop_with_boxes), CSS, 표 칸(cell)을 그대로 두고 두 PDF 를 받도록 바꿨다. 발췌·표·판정은 이 실험용으로 새로 썼다.
상자 위치는 pdftotext -bbox-layout 의 글자 좌표에서 찾고, 찾은 글자가 원문 문구와 같은지 단언한다.

실행: /tmp/cui_figure_overview_env/bin/python code/scripts/261111_cnki_fig6/check_liu2014_2017_n_from_p.py  (먼저)
      /tmp/cui_figure_overview_env/bin/python code/scripts/261111_cnki_fig6/explain_liu2014_2017_n.py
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
PDFS = {'LY': ROOT / 'obsidian/99_Assets/papers/LiuYe2014_HuangqiGegen_thesis.pdf',
        'LQ': ROOT / 'obsidian/99_Assets/papers/LiuQian2017_HuangqiGegen_thesis.pdf'}
OUT = ROOT / 'results/runs/2611/261111_cnki_fig6/n_check/liu2014_2017'
DPI = 200
S = DPI / 72


def CW(c):
    """글자 폭 가중: 한자·전각 1, 숫자·영문 0.5, 마침표·쉼표 0.25, 괄호·붙임표 0.33, ± 0.6 (표의 「8.81±1.17(11)」 같은 낱말 안 위치를 맞추려고)."""
    if ord(c) > 0x2E80:
        return 1.0
    return {'.': 0.25, ',': 0.25, '(': 0.33, ')': 0.33, '-': 0.33, '±': 0.6}.get(c, 0.5)


def page_chars(doc, pg):
    """쪽의 줄마다 (글자, x0, x1, y0, y1) 목록. 한 낱말 안 글자 x 는 폭 가중(한자·전각 1, 반각 0.5)으로 나눠 근사."""
    x = subprocess.run(['pdftotext', '-f', str(pg), '-l', str(pg), '-bbox-layout', str(PDFS[doc]), '-'],
                       capture_output=True, text=True, check=True).stdout
    x = re.sub(r'<!DOCTYPE[^>]*>', '', x).replace('xmlns="http://www.w3.org/1999/xhtml"', '')
    lines = []
    for ln in ET.fromstring(x).iter('line'):
        chars = []
        for w in ln.iter('word'):
            t = (w.text or '').replace(' ', '')
            a = [float(w.get(k)) for k in ('xMin', 'yMin', 'xMax', 'yMax')]
            wt = [CW(c) for c in t]
            unit = (a[2] - a[0]) / sum(wt) if t else 0
            x0 = a[0]
            for c, k in zip(t, wt):
                chars.append((c, x0, x0 + k * unit, float(ln.get('yMin')), float(ln.get('yMax'))))
                x0 += k * unit
        lines.append(chars)
    return lines


def find_box(doc, pg, needle, ctx=None):
    """needle 이 들어 있는 줄에서 그 글자들의 상자(pt). 한 줄 안에서만 찾는다. ctx 가 있으면 그 문구가 있는 줄만."""
    hits = []
    for chars in page_chars(doc, pg):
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


def render(doc, pg, tmp):
    stem = Path(tmp) / f'{doc}{pg}'
    subprocess.run(['pdftoppm', '-f', str(pg), '-l', str(pg), '-r', str(DPI), '-png', '-singlefile', str(PDFS[doc]), str(stem)],
                   check=True)
    return Image.open(f'{stem}.png').convert('RGB')



RED = (214, 39, 40)
# 군마다 상자 색 (출발 수의 근거를 군별로 짚는다). 빨강은 군이 아닌 숫자(70, 60, 52, 사망, n)
GCOL = {'N': (23, 160, 180), 'M': (230, 120, 0), 'AB': (40, 150, 60), 'A': (31, 100, 200),
        'B': (140, 80, 190), 'C': (120, 85, 60)}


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


def row_box(doc, pg, label, x1=505):
    """표의 행 이름 줄에서 시작해 오른쪽 끝까지 이어지는 상자(그 행의 숫자 전체)."""
    b = find_box(doc, pg, label)
    return (b[0], b[1], x1, b[3])


def R(label, g=None):
    return dict(row=label, g=g)


# 원문 발췌: (번호, 문서, 제목, 쪽, 자를 범위 pt (x0,y0,x1,y1), 상자 대상, 원문, 직역, 메모)
# 대상: T(문구, group, ctx) 또는 R(행 이름, group). group 키는 GCOL, None 이면 빨강.
LYN = '刘烨 2014'
LQN = '刘倩 2017'


def ncells(doc, rows, tok):
    return [T(tok(c), g, ctx=c) for c, g in rows]


EX = [
    ('LY', '중문 초록 “材料与方法”', 4, (60, 252, 540, 300),
     [T('86只'), T('正常组11', 'N'), T('15只', 'M', ctx='15只，分别为')],
     '将86只SD雄性大鼠根据血糖因素随机分成6组，除正常组11之外，其余每组15只，分别为（1）正常组、（2）模型组、（3）中药对照组(金芪降糖片)、（4）黄芪组、（5）葛根组，（6）黄芪葛根汤组。',
     'SD 수컷 쥐 86마리를 혈당 인자에 따라 6개 group 으로 무작위로 나누었다. 정상 group 11 을 제외하고 나머지 각 group 은 15마리이며, (1) 정상 group, (2) 모형 group, (3) 중약 대조 group(金芪降糖片), (4) 황기 group, (5) 갈근 group, (6) 황기갈근탕 group 이다.',
     '11 + 15 × 5 = 86 으로 합이 맞는다(우리가 더함).'),
    ('LY', '영문 초록 Methods: “14 each group”', 7, (60, 312, 540, 405),
     [T('14each', 'M'), T('(11rats)', 'N')],
     '86 SD male rats were randomly divided into 6 group, … ,14 each group, except normol group (11 rats).',
     '86마리 SD 수컷 쥐를 6개 group 으로 무작위로 나누었다 …, group 마다 14, 정상 group(11마리)은 제외.',
     '중문 초록·2.2절의 “15” 와 다르다. 14 × 5 + 11 = 81 이라 86 과 합이 맞지 않는다(우리가 더함). 영문 쪽의 오기로 읽히나 원문은 설명하지 않는다.'),
    ('LY', '2.1 모형 성공 기준과 2.2 group 배정', 17, (60, 66, 540, 206),
     [T('血糖≥16.8mmol·L-1确定模型成功，统计处理时删除未成模的样本', None), T('86只'), T('正常组11', 'N'), T('其余每组15', 'M')],
     '血糖≥16.8 mmol·L-1确定模型成功，统计处理时删除未成模的样本。 … 将86只SD雄性大鼠按血糖因素随机分成6组，除正常组11之外，其余每组15只大鼠：即（1）正常组、（2）模型组、（3）中药对照药组（金芪降糖片）、（4）黄芪组、（5）葛根组,（6）黄芪葛根汤组。',
     '혈당 ≥16.8 mmol·L-1 이면 모형 성공으로 확정하고, 통계 처리할 때 모형이 되지 않은 표본을 삭제하였다. … SD 수컷 쥐 86마리를 혈당 인자에 따라 6개 group 으로 무작위로 나누되, 정상 group 11 을 제외하고 나머지 각 group 은 쥐 15마리이다: 즉 (1) 정상 group, (2) 모형 group, (3) 중약 대조약 group(金芪降糖片), (4) 황기 group, (5) 갈근 group, (6) 황기갈근탕 group.',
     '삭제한 표본의 수와 시점은 이 논문에 없다. 사망·모형 실패의 마리 수는 刘倩 2017 의 2.5절(아래)에만 있다.'),
    ('LY', '2.7 통계 방법', 21, (60, 418, 540, 470),
     [T('单味药物组间比较采用单因素方差分析加LSD法'), T('药物的主效应及药物间的')],
     '单味药物组间比较采用单因素方差分析加LSD法；药物的主效应及药物间的交互效应采用析因设计方差分析；数据结果以均数±标准差(x̄±s)表示。',
     '단미 약물 group 간 비교는 일원 분산분석에 LSD 법을 쓰고, 약물의 주효과 및 약물 간 interaction 효과는 요인 설계 분산분석을 쓰며, 데이터 결과는 mean ± SD 로 나타낸다.',
     '검정 통계량은 별표(▲, △)와 요인 분산분석 P 로 인쇄한다. 표본 수를 따로 적은 문장은 없다.'),
    ('LY', '표 1 혈당: 조모형 전 n 과 치료 30 d n, A×B P=0.058', 22, (60, 518, 540, 742),
     [T('（A×B：P', None), T('=0.058>0.05', None)]
     + [T('(11)', 'N', ctx='8.81±1.17(11)'), T('(15)', 'M', ctx='8.35±1.08(15)'), T('(15)', 'C', ctx='8.40±1.13(15)'),
        T('(15)', 'A', ctx='8.46±1.01(15)'), T('(15)', 'B', ctx='8.28±1.16(15)'), T('(15)', 'AB', ctx='8.57±1.05(15)'),
        T('(11)', 'N', ctx='6.14±0.60(11)'), T('(11)', 'M', ctx='28.38±2.46(11)'), T('(11)', 'C', ctx='26.49±4.29(11)'),
        T('(11)', 'A', ctx='21.84±4.63(11)'), T('(11)', 'B', ctx='16.97±7.04(11)'), T('(11)', 'AB', ctx='16.16±4.25(11)')],
     '药物间交互作用分析：黄芪与葛根的交互作用无统计学意义（A×B：P=0.058>0.05）。结果见表1。 / 表1 对糖尿病大鼠血糖的影响（x̄±s，mmol·L-1）: 造模前血糖 정상 8.81±1.17(11), 모형 8.35±1.08(15), … / 治疗30d血糖 6.14±0.60(11), 28.38±2.46(11), …',
     '약물 간 interaction 분석: 황기와 갈근의 interaction 은 통계적 의의가 없다(A×B: P=0.058>0.05). 결과는 표 1 참조. / 표 1 당뇨 쥐 혈당에 대한 영향. 조모형 전 혈당: 정상 group 11, 나머지 15. 치료 30 d 혈당: 모든 group 11.',
     '같은 표에서 모형 처리 전에는 15마리, 30 d 에는 11마리이다. 이 표가 4마리 감소를 직접 보이는 곳이다. 刘倩 2017 표 4 가 같은 숫자를 싣는다(아래).'),
    ('LY', '표 2 CHO·TG: n=11 과 표 3 의 P', 23, (60, 185, 540, 548),
     [T('n=11', None, ctx='表2'), R('黄芪×葛根（A*B）')],
     '表2 对糖尿病大鼠CHO、TG测定（x̄±s，n=11）/ 表3 主效应及交互效应分析 P值: 黄芪（A）0.030 0.004 / 葛根（B）0.009 0.003 / 黄芪×葛根（A*B）0.064 0.006',
     '표 2 당뇨 쥐 CHO, TG 측정 (x̄ ± s, n=11). / 표 3 주효과 및 interaction 효과 분석, P 값: 황기(A) 0.030 0.004, 갈근(B) 0.009 0.003, 황기×갈근(A*B) 0.064 0.006 (왼쪽 CHO, 오른쪽 TG).',
     '이 P 는 계산 확인에서 n=11 이 아니라 n=8 근처에서 가까워진다(왼쪽 아래 표).'),
    ('LY', '표 4 ADPN·GLUT4·INS·LEP: n=11 과 표 5 의 P', 24, (60, 66, 540, 618),
     [T('n=11', None, ctx='糖尿病大鼠肝脏'), R('黄芪×葛根（A*B）')],
     '表4 糖尿病大鼠肝脏ADPN、GLUT4、INS、LEP测定结果（x̄±s，n=11） / 表5 主效应及交互效应分析结果 P值 … 黄芪×葛根（A*B）0.514 0.681 0.624 0.000',
     '표 4 당뇨 쥐 간 ADPN, GLUT4, INS, LEP 측정 결과 (x̄ ± s, n=11). / 표 5 주효과 및 interaction 효과 분석 결과, P 값 … 황기×갈근(A*B) 0.514 0.681 0.624 0.000.',
     '표 4 의 INS 숫자는 刘倩 2017 표 6 의 Ins 와 같다. 그쪽 A×B P 는 0.642 로 인쇄되어 있다(0.624 와 숫자 순서가 다름).'),
    ('LY', '표 6 IL-12·IL-15: n=11 과 표 7 의 P', 25, (60, 66, 540, 560),
     [T('n=11', None, ctx='糖尿病模型大鼠肝脏'), R('黄芪×葛根（A*B）')],
     '表6 糖尿病模型大鼠肝脏IL-12、IL-15测定结果（x̄±s，n=11） / 表7 主效应及交互效应分析 P值 … 黄芪×葛根（A*B）0.022 0.001',
     '표 6 당뇨 모형 쥐 간 IL-12, IL-15 측정 결과 (x̄ ± s, n=11). / 표 7 주효과 및 interaction 효과 분석, P 값 … 황기×갈근(A*B) 0.022 0.001.',
     'IL-12 의 인쇄 P(A 0.001, B 0.147, A×B 0.022)는 어떤 같은 n 에서도 세 값이 함께 재현되지 않는다(왼쪽 아래 표).'),
    ('LY', '표 8 mRNA: n=3', 26, (60, 66, 540, 440),
     [T('n=3', None, ctx='mRNA表达的影响')],
     '表8 对糖尿病大鼠肝脏AdipoR2、PPARα mRNA表达的影响（x̄±s，n=3）',
     '표 8 당뇨 쥐 간 Adipo R2, PPARα mRNA 발현에 대한 영향 (x̄ ± s, n=3)',
     '남은 쥐 11마리 가운데 3개 값이다. 무엇의 3 인지(쥐 3마리인지, 한 쥐의 반복인지)는 방법 절(2.6.4–2.6.9)에 적혀 있지 않다. P 숫자는 없고 별표(▲, △)만 있다.'),
    ('LY', '표 9 단백: n=3', 27, (60, 66, 540, 420),
     [T('n=3', None, ctx='表9')],
     '表9 对糖尿病大鼠肝脏AdipoR2、PPARα蛋白表达的影响（x̄±s，n=3）',
     '표 9 당뇨 쥐 간 Adipo R2, PPARα 단백 발현에 대한 영향 (x̄ ± s, n=3)',
     '표 8 과 같은 n=3, P 숫자 없음. 별표 점검은 왼쪽 아래.'),
    ('LQ', '초록 “材料与方法”: group 배정', 4, (55, 210, 545, 288),
     [T('正常组11', 'N'), T('模型组15只', 'M'), T('阳性对照组15只', 'C'), T('黄芪组15只', 'A'), T('葛根组15', 'B', ctx='（5）'),
      T('黄芪葛根汤组15只', 'AB')],
     '将86只SPF级SD雄性大鼠，按照血糖因素随机分为（1）正常组11只、（2）模型组15只、（3）阳性对照组15只、（4）黄芪组15只、（5）葛根组15只、（6）黄芪葛根汤组15只。',
     'SPF 급 SD 수컷 쥐 86마리를 혈당 인자에 따라 (1) 정상 group 11마리, (2) 모형 group 15마리, (3) 양성 대조 group 15마리, (4) 황기 group 15마리, (5) 갈근 group 15마리, (6) 황기갈근탕 group 15마리로 무작위로 나누었다.',
     '刘烨 2014 와 같은 86 = 11 + 15 × 5.'),
    ('LQ', '1.1 실험 동물: 86마리의 구입', 13, (55, 140, 545, 232),
     [T('86只SPF级SD雄性大鼠', None)],
     '86只SPF级SD雄性大鼠，体重240±20g，购于辽宁长生生物技术有限公司，动物合格证号：SCXK2010-0001。',
     'SPF 급 SD 수컷 쥐 86마리, 체중 240 ± 20 g, 辽宁长生生物技术有限公司에서 구입, 동물 합격증 번호 SCXK2010-0001.',
     '구입 수 86 이 곧 배정 수 합이다. 배정 이전에 빠진 쥐는 적혀 있지 않다.'),
    ('LQ', '2.2 group 배정 (쪽이 나뉨: 쪽 끝)', 14, (55, 742, 545, 785),
     [T('86只SD雄性大鼠', None), T('正常组11只', 'N'), T('模型组', 'M')],
     '以血糖作为分层因素，将86只SD雄性大鼠随机分成6组：正常组11只、模型组',
     '혈당을 층화 인자로 하여 SD 수컷 쥐 86마리를 6개 group 으로 무작위로 나누었다: 정상 group 11마리, 모형 group',
     '다음 쪽 첫 줄로 이어진다.'),
    ('LQ', '2.2 group 배정 (이어짐)', 15, (55, 66, 545, 128),
     [T('15只、阳性对照（金芪降糖片）组15只', 'C'), T('黄芪组15只', 'A'), T('葛根组15只', 'B'), T('黄芪葛根汤组', 'AB', ctx='阳性对照（金芪降糖片）'), T('15只。造模前', 'AB')],
     '15只、阳性对照（金芪降糖片）组15只、黄芪组15只、葛根组15只、黄芪葛根汤组15只。造模前各组间大鼠血糖水平无统计学差异。除正常组外，其余各组大鼠均给予造模处理，连续观测30d。',
     '15마리, 양성 대조(金芪降糖片) group 15마리, 황기 group 15마리, 갈근 group 15마리, 황기갈근탕 group 15마리. 조모형 전 group 간 쥐의 혈당 수준에 통계적 차이가 없다. 정상 group 을 제외한 나머지 각 group 의 쥐에게는 모두 모형 처리를 하였고, 연속 30 d 관찰하였다.',
     ''),
    ('LQ', '2.3 모형 성공 기준', 15, (55, 205, 545, 235),
     [T('剔除未成模的样本', None)],
     '…大鼠血糖≥16.8 mmol·L-1为造模成果，剔除未成模的样本。',
     '… 쥐 혈당 ≥16.8 mmol·L-1 이면 모형 성공으로 하고, 모형이 되지 않은 표본을 제외한다.',
     '모형 성공 판정은 모형 처리 7 d 뒤 꼬리정맥 채혈(같은 절 앞 문장)이다. 제외 시점의 서술은 아래 2.5절과 다르다.'),
    ('LQ', '2.5 표본 수집: group 별 사망·모형 실패', 15, (55, 398, 545, 492),
     [T('剔除未成模、死亡及血糖未能', None), T('（1）模型组：死亡3只，未成模1只', 'M'), T('（2）阳性对照组：死亡1只，未成模', 'C'),
      T('3只；', 'C', ctx='（3）黄芪组'), T('（3）黄芪组：死亡3只，未成模1只', 'A'), T('（4）葛根组：死亡1只，未成模3只', 'B'),
      T('（5）黄芪葛根汤组：死亡1只，未成模3只', 'AB')],
     '造模（给药）第30 d，尾静脉取血测定大鼠血糖值。剔除未成模、死亡及血糖未能测出者：（1）模型组：死亡3只，未成模1只；（2）阳性对照组：死亡1只，未成模3只；（3）黄芪组：死亡3只，未成模1只；（4）葛根组：死亡1只，未成模3只；（5）黄芪葛根汤组：死亡1只，未成模3只。',
     '모형 처리(투여) 30 일째 꼬리정맥에서 채혈해 쥐의 혈당 값을 측정하였다. 모형이 되지 않은 쥐, 죽은 쥐, 혈당을 측정하지 못한 쥐를 제외하였다: (1) 모형 group: 사망 3마리, 모형 안 됨 1마리; (2) 양성 대조 group: 사망 1마리, 모형 안 됨 3마리; (3) 황기 group: 사망 3마리, 모형 안 됨 1마리; (4) 갈근 group: 사망 1마리, 모형 안 됨 3마리; (5) 황기갈근탕 group: 사망 1마리, 모형 안 됨 3마리.',
     '두 논문을 통틀어 마리 수가 적힌 유일한 곳이다. 5개 group 모두 사망 + 모형 안 됨 = 4 이다(우리가 더함). 정상 group 은 언급이 없다. 사망 시점과 이유, 모형 안 됨이 7 d 에 정해졌는지 30 d 에 정해졌는지는 적혀 있지 않다.'),
    ('LQ', '2.7 통계 방법', 18, (55, 452, 545, 568),
     [T('药物间的交互效应用分析采用析因设计方差分析', None)],
     '用SPSS 17.0统计软件分析实验数据，数据以均值±标准差(x̄±s)形式表示。各组数据通过方差齐性检验，组间比较采用单因素方差分析(One-Way ANOVA)加最小显著差数法(LSD法)；药物间的交互效应用分析采用析因设计方差分析(Factorial design ANOVA)，P＜0.05表示具有统计学意义差异。',
     'SPSS 17.0 통계 소프트웨어로 실험 데이터를 분석하고, 데이터는 mean ± SD 로 나타낸다. 각 group 의 데이터는 분산 동질성 검정을 거치고, group 간 비교는 일원 분산분석에 최소유의차법(LSD 법)을 쓰며, 약물 간 interaction 효과는 요인 설계 분산분석을 쓴다. P<0.05 를 통계적으로 유의하다고 한다.',
     ''),
    ('LQ', '표 4 혈당: 刘烨 표 1 과 같은 숫자', 19, (55, 230, 545, 470),
     [T('（n=11）', 'N', ctx='8.81±1.17'), T('（n=15）', 'M', ctx='8.35±1.08'), T('（n=15）', 'C', ctx='8.40±1.13'),
      T('（n=15）', 'A', ctx='8.46±1.01'), T('（n=15）', 'B', ctx='8.28±1.16'), T('（n=15）', 'AB', ctx='8.57±1.05'),
      T('（n=11）', 'N', ctx='6.14±0.60'), T('（n=11）', 'M', ctx='28.38±2.46'), T('（n=11）', 'C', ctx='26.49±4.29'),
      T('（n=11）', 'A', ctx='21.84±4.63'), T('（n=11）', 'B', ctx='16.97±7.04'), T('（n=11）', 'AB', ctx='16.16±4.25'),
      R('黄芪×葛根（P值）')],
     '表4 对糖尿病大鼠血糖的影响（x̄±s，mmol/L）: 造模前血糖 8.81±1.17（n=11）, 8.35±1.08（n=15）… / 治疗30d血糖 6.14±0.60（n=11）, 28.38±2.46#（n=11）… / 黄芪×葛根（P值）0.058',
     '표 4 당뇨 쥐 혈당에 대한 영향. 조모형 전 혈당 정상 group 11, 나머지 15; 치료 30 d 혈당은 모든 group 11. 황기×갈근(P 값) 0.058.',
     '인쇄 평균·SD·n 열두 칸이 刘烨 2014 표 1 과 같다(코드로 대조).'),
    ('LQ', '표 5 CHO·TG: n=11', 20, (55, 210, 545, 425),
     [T('n=11', None, ctx='表5'), R('黄芪×葛根（P值）')],
     '表5 对糖尿病大鼠血清CHO、TG的影响（x̄±s，n=11） … 黄芪×葛根（P值）0.064 0.006',
     '표 5 당뇨 쥐 혈청 CHO, TG 에 대한 영향 (x̄ ± s, n=11) … 황기×갈근(P 값) 0.064 0.006.',
     '刘烨 2014 표 2 와 같은 숫자와 같은 P.'),
    ('LQ', '표 6 Ins·InsR·TNF-α: n=11', 21, (55, 255, 545, 470),
     [T('n=11', None, ctx='表6'), R('黄芪×葛根（P值）')],
     '表6 对糖尿病大鼠肝脏Ins、InsR、TNF-α的影响（x̄±s，n=11） … 黄芪×葛根（P值）0.642 0.000 0.000',
     '표 6 당뇨 쥐 간 Ins, InsR, TNF-α 에 대한 영향 (x̄ ± s, n=11) … 황기×갈근(P 값) 0.642 0.000 0.000.',
     'Ins 열은 刘烨 2014 표 4 의 INS 와 같은 숫자(단위는 μg/L 대 mU/L 로 다르게 인쇄).'),
    ('LQ', '표 7 mRNA: n=11', 22, (55, 510, 545, 730),
     [T('n=11', None, ctx='表7'), R('黄芪×葛根（P值）')],
     '表7 对糖尿病大鼠肝脏AdipoR1、AMPK、GLUT-4 mRNA表达水平的影响（x̄±s，n=11） … 黄芪×葛根（P值）0.058 0.061 0.091',
     '표 7 당뇨 쥐 간 AdipoR1, AMPK, GLUT-4 mRNA 발현 수준에 대한 영향 (x̄ ± s, n=11) … 황기×갈근(P 값) 0.058 0.061 0.091.',
     '이 P 는 n=11 이 아니라 n=3 에서 재현된다(AdipoR1, GLUT-4). AMPK 는 같은 n 의 어느 값으로도 재현되지 않는다.'),
    ('LQ', '표 8 mRNA: n=11', 24, (55, 95, 545, 315),
     [T('n=11', None, ctx='表8'), R('黄芪×葛根（P值）')],
     '表8 对糖尿病大鼠肝脏p38 MAPK、PPARα mRNA表达水平的影响（x̄±s，n=11） … 黄芪×葛根（P值）0.178 0.007',
     '표 8 당뇨 쥐 간 p38 MAPK, PPARα mRNA 발현 수준에 대한 영향 (x̄ ± s, n=11) … 황기×갈근(P 값) 0.178 0.007.',
     '두 P 모두 n=3 에서 재현된다.'),
]
CIRC = '⓪①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳㉑㉒㉓㉔'

# group 정의
GROUPS = ['N', 'M', 'C', 'A', 'B', 'AB']
GNAME = {'N': '정상', 'M': '모형', 'C': '중약 대조(金芪降糖片)', 'A': '황기', 'B': '갈근', 'AB': '황기갈근탕'}
ROLE = {'M': '(0,0) 칸', 'A': '더하기 전 A', 'B': '더하기 전 B', 'AB': 'A+B', 'N': '정상 평균', 'C': '2×2 밖'}
ALLOC = dict(N=11, M=15, C=15, A=15, B=15, AB=15)
DEAD = dict(N=None, M=3, C=1, A=3, B=1, AB=1)
FAIL = dict(N=None, M=1, C=3, A=1, B=3, AB=3)


def cell(v, cls='', note=''):
    return f'<td class="{cls}">{v}{f"<div class=note>{note}</div>" if note else ""}</td>'


def sw(g):
    return f'<span class=sw style="background:rgb{GCOL[g]}"></span>'


def remaining():
    return {g: ALLOC[g] - (DEAD[g] or 0) - (FAIL[g] or 0) for g in GROUPS}


def table_html():
    rem = remaining()
    rows = ['<tr><th>group<div class=note>색 = 원문 상자 색</div></th>' + ''.join(
        f'<th>{sw(g)}<b>{GNAME[g]}</b>{f"<div class=role>{ROLE[g]}</div>" if g in ROLE else ""}</th>' for g in GROUPS) + '</tr>']
    rows.append('<tr><th>배정 <span class=src>⓪ ⑩ ⑫–⑬</span></th>' + ''.join(cell(ALLOC[g]) for g in GROUPS) + '</tr>')
    rows.append('<tr><th>사망 <span class=src>⑮</span><div class=note>刘倩 2.5절</div></th>'
                + ''.join(cell('원문에 없음' if DEAD[g] is None else f'−{DEAD[g]}') for g in GROUPS) + '</tr>')
    rows.append('<tr><th>모형 안 됨 <span class=src>⑮</span><div class=note>未成模</div></th>'
                + ''.join(cell('원문에 없음' if FAIL[g] is None else f'−{FAIL[g]}') for g in GROUPS) + '</tr>')
    rows.append('<tr><th>남은 수<div class=note>배정 − 사망 − 모형 안 됨 (우리가 뺌)</div></th>'
                + ''.join(cell(rem[g], 'calc') for g in GROUPS) + '</tr>')

    def nrow(label, src, vals, what, kind):
        out = []
        for g in GROUPS:
            n = vals[g]
            if kind == 'pre':
                cls = 'ok' if n == ALLOC[g] else 'bad'
            else:
                cls = 'ok' if n == rem[g] else ('part' if n < rem[g] else 'bad')
            note = '' if cls == 'ok' else (f'남은 수 {rem[g]} 보다 작음' if cls == 'part' else f'남은 수 {rem[g]} 보다 큼')
            out.append(cell(n, cls, note))
        return f'<tr><th>{label} <span class=src>{src}</span><div class=note>{what}</div></th>' + ''.join(out) + '</tr>'

    all_ = lambda n: {g: n for g in GROUPS}
    rows.append(nrow('刘烨 표 1 조모형 전', '④', ALLOC, '혈당', 'pre'))
    rows.append(nrow('刘烨 표 1 치료 30 d', '④', all_(11), '혈당 (= 刘倩 표 4)', 'n'))
    rows.append(nrow('刘烨 표 2', '⑤', all_(11), 'CHO·TG (= 刘倩 표 5)', 'n'))
    rows.append(nrow('刘烨 표 4', '⑥', all_(11), 'ADPN·GLUT4·INS·LEP', 'n'))
    rows.append(nrow('刘烨 표 6', '⑦', all_(11), 'IL-12·IL-15', 'n'))
    rows.append(nrow('刘烨 표 8', '⑧', all_(3), 'AdipoR2·PPARα mRNA', 'n'))
    rows.append(nrow('刘烨 표 9', '⑨', all_(3), 'AdipoR2·PPARα 단백', 'n'))
    rows.append(nrow('刘倩 표 6', '⑲', all_(11), 'Ins·InsR·TNF-α', 'n'))
    rows.append(nrow('刘倩 표 7', '⑳', all_(11), 'AdipoR1·AMPK·GLUT-4 mRNA', 'n'))
    rows.append(nrow('刘倩 표 8', '㉑', all_(11), 'p38 MAPK·PPARα mRNA', 'n'))
    return '<table class=grid>' + '\n'.join(rows) + '</table>'


def repro_html():
    """check_liu2014_2017_n_from_p.py 의 n_from_anova_p.csv 로 표마다 「인쇄 n / 원문 P 를 재현하는 n」 칸을 만든다."""
    src = OUT / 'n_from_anova_p.csv'
    assert src.exists(), '먼저 check_liu2014_2017_n_from_p.py 를 실행'
    rows = list(csv.DictReader(src.open(encoding='utf-8')))
    by = {}
    for r in rows:
        by.setdefault(r['table'], []).append(r)
    out = []
    for name, rs in by.items():
        n_print = int(rs[0]['n_printed'])
        printed = rs[0]['printed']
        ok = [int(r['n_tried']) for r in rs if float(r['share_reproducing_printed']) > 0]
        at = {int(r['n_tried']): r for r in rs}
        if ok == [n_print]:
            cls, txt = 'ok', f'{n_print} 에서만'
        elif n_print in ok and len(ok) <= 3:
            cls, txt = 'ok', f'{ok[0]}–{ok[-1]} (인쇄 n 포함, 구분 약함)'
        elif n_print in ok:
            cls, txt = 'part', f'{ok[0]}–{ok[-1]} 모두 (P 가 작아 n 을 구별 못함)'
        elif ok:
            cls, txt = 'bad', f'{", ".join(map(str, ok))} (인쇄 n {n_print} 아님)'
        else:
            cls, txt = 'bad', '같은 n 3–15 어느 것으로도 재현되지 않음'
        r11, r8 = at[11], at.get(8)
        out.append(f'<tr><td class=l>{name}</td><td>{n_print}</td><td class=l>{printed}</td>'
                   f'<td class=l>{r11["P_A"]} / {r11["P_B"]} / {r11["P_AxB"]}</td>{cell(txt, cls)}</tr>')
    star = ('<tr><td class=l>刘烨 표 8·9 (별표만)</td><td>3</td><td class=l>P 숫자 없음, ▲ △ 별표</td><td class=l>n=3 에서 LSD 별표 점검</td>'
            + cell('모순 없음 쪽, 경계 3칸과 n 무관 어긋남 1칸(아래 설명)', 'part') + '</tr>')
    return ('<table class="qt rp"><tr><th>표 · 지표</th><th>인쇄 n</th><th>인쇄 P</th><th>n=11 로 계산한 P<br>(A / B / A×B)</th>'
            '<th>원문 P 를 재현하는 같은 n (3–15)</th></tr>' + ''.join(out) + star + '</table>')


def shared_card(texts):
    """두 논문이 같은 동물 실험인지: 같은 문구와 같은 숫자 칸을 코드로 대조."""
    ly, lq = texts
    checks = [('SD 수컷 쥐 86마리', '86只'), ('STZ 46 mg·kg-1 1회 복강 주사', '46mg·kg-1'), ('모형 기준 혈당 ≥16.8', '16.8'),
              ('중약 대조 1.47 g·kg-1', '1.47'), ('황기 2.7 / 갈근 1.35 / 황기갈근탕 4.05 g·kg-1', '4.05'), ('30 d 투여', '30d'),
              ('혈당 28.38±2.46 (모형, 30 d)', '28.38±2.46'), ('혈당 16.97±7.04 (갈근, 30 d)', '16.97±7.04'),
              ('혈당 21.84±4.63 (황기, 30 d)', '21.84±4.63'), ('혈당 16.16±4.25 (황기갈근탕, 30 d)', '16.16±4.25'),
              ('혈당 26.49±4.29 (중약 대조, 30 d)', '26.49±4.29'), ('혈당 6.14±0.60 (정상, 30 d)', '6.14±0.60'),
              ('CHO 1.55±0.08 (모형)', '1.55±0.08'), ('TG 0.55±0.33 (황기갈근탕)', '0.55±0.33'), ('TG 0.59±0.36 (중약 대조)', '0.59±0.36'),
              ('INS 9.61±0.85 (황기갈근탕)', '9.61±0.85'), ('INS 7.37±1.02 (모형)', '7.37±1.02'), ('INS 7.93±0.84 (갈근)', '7.93±0.84')]
    rows = []
    for lab, tok in checks:
        a, b = tok in ly, tok in lq
        assert a and b, (lab, a, b)
        rows.append(f'<tr><td>{lab}</td><td class=ok>있음</td><td class=ok>있음</td></tr>')
    # 같은 이름·다른 숫자: PPARα mRNA
    assert '0.96±0.19' in ly and '1.013±0.191' in lq and '1.013±0.191' not in ly
    return f'''<div class=card id=x-shared><h3><span class=src>★</span>두 학위논문은 같은 동물 실험인가</h3><div class=tx>
<table class=qt><tr><th>확인한 문구·숫자 (원문 글자를 PDF 텍스트에서 찾음)</th><th>刘烨 2014</th><th>刘倩 2017</th></tr>{''.join(rows)}</table>
<ul class=chk>
<li><b>같은 실험으로 읽히는 근거(확인한 사실):</b> 동물 수 86 과 group 배정 11 + 15 × 5, 모형 제작과 기준, 용량 네 가지, 투여 기간이 같고, 혈당(표 1 = 표 4)·CHO·TG(표 2 = 표 5)·INS/Ins(표 4 = 표 6) 의 평균 ± SD 가 위 열거한 칸에서 글자까지 같다. 刘倩 2017 2.1절은 辽宁中医药大学 동물실험실 사육이라고 적는다(PDF 14쪽).</li>
<li><b>같은 실험이 아닌 부분:</b> 간 mRNA 는 두 논문의 표가 다른 숫자이다(예: PPARα mRNA 모형 0.56±0.06 대 0.210±0.105, 刘烨 표 8 대 刘倩 표 8). 측정 방법이 다르게 적혀 있다(刘烨 RT-PCR, 刘倩 실시간 형광 정량 PCR QPCR 의 2<sup>−ΔΔCt</sup>). 같은 쥐의 같은 간에서 다른 방법으로 다시 쟀는지, 별개 표본인지는 원문에 없다.</li>
<li><b>사망·모형 실패 마리 수는 刘倩 2017 에만 있다.</b> 刘烨 2014 는 “删除未成模的样本”(2.1절)만 적고 마리 수가 없으나 표 1 의 15 → 11 이 같은 감소를 보인다. 같은 실험이므로 刘倩 2.5절의 숫자를 刘烨 표에도 적용하는 것은 이 같은 실험이라는 읽기에 의존한다.</li>
<li><b>서로 다르게 적힌 곳:</b> 刘烨 영문 초록 “14 each group”(중문은 15). 刘倩 초록의 “空腹血糖”(공복혈당)와 2.3절의 “随机血糖”(임의 혈당), 刘烨 2.5.2 도 “随机检测血糖”. INS A×B P 는 0.624(刘烨 표 5) 대 0.642(刘倩 표 6). INS 단위는 μg/L(刘烨) 대 mU/L(刘倩).</li>
</ul></div></div>'''


CSS = """
:root{--bg:#ffffff;--ink:#1d1d1f;--ink2:#5a5a5f;--line:#d9d9de;--card:#f6f6f8;--ok:#e8f3ec;--part:#fdf3d8;--bad:#fbe6e4;--badline:#c8372d;--calc:#eef1f8;--accent:#25498A}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#17181b;--ink:#ececf0;--ink2:#a3a3ad;--line:#33343a;--card:#202126;--ok:#1d3326;--part:#3a3220;--bad:#3d1f1c;--badline:#ff7a6e;--calc:#1f2738;--accent:#8fb0ec}}
:root[data-theme="dark"]{--bg:#17181b;--ink:#ececf0;--ink2:#a3a3ad;--line:#33343a;--card:#202126;--ok:#1d3326;--part:#3a3220;--bad:#3d1f1c;--badline:#ff7a6e;--calc:#1f2738;--accent:#8fb0ec}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 -apple-system,"Apple SD Gothic Neo","Noto Sans KR",sans-serif}
header{padding:20px 16px 8px;max-width:1500px;margin:auto}h1{font-size:21px;margin:0 0 6px}header p{margin:4px 0;color:var(--ink2)}
.wrap{display:grid;grid-template-columns:minmax(0,560px) minmax(0,1fr);gap:24px;max-width:1500px;margin:auto;padding:8px 16px 40px}
@media (max-width:980px){.wrap{grid-template-columns:1fr}.left{position:static!important}}
.left{position:sticky;top:12px;align-self:start}
.flow{display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin:6px 0 14px;font-size:14px}
.flow .b{border:1px solid var(--line);background:var(--card);border-radius:6px;padding:4px 8px}.flow .ar{color:var(--ink2)}
table.grid{border-collapse:collapse;width:100%;font-size:14px}table.grid th,table.grid td{border:1px solid var(--line);padding:5px 4px;text-align:center;vertical-align:middle}
table.grid th:first-child{text-align:left;width:150px}table.grid td{font-weight:600;font-size:16px}
td.ok{background:var(--ok)}td.bad{background:var(--bad);outline:2px solid var(--badline);outline-offset:-2px}td.part{background:var(--part)}td.calc{background:var(--calc)}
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
table.qt.rp td{font-size:12.5px}table.qt td.l{text-align:left!important;font-weight:400!important;font-size:12.5px!important}table.qt.rp td.ok{background:var(--ok)}table.qt.rp td.part{background:var(--part)}table.qt.rp td.bad{background:var(--bad)}
"""


def flat(path):
    t = subprocess.run(['pdftotext', str(path), '-'], capture_output=True, text=True, check=True).stdout
    return ''.join(t.split())


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cards = []
    with tempfile.TemporaryDirectory() as tmp:
        imgs = {}
        for num, (doc, title, pg, crop, targets, zh, ko, memo) in enumerate(EX):
            if (doc, pg) not in imgs:
                imgs[(doc, pg)] = render(doc, pg, tmp)
            boxes = []
            for t in targets:
                col = GCOL[t['g']] if t['g'] else RED
                b = row_box(doc, pg, t['row']) if 'row' in t else find_box(doc, pg, t['n'], t['ctx'])
                boxes.append((b, col))
            for b, _ in boxes:
                assert crop[0] <= b[0] and b[2] <= crop[2] and crop[1] <= b[1] and b[3] <= crop[3], (num, title, b, crop)
            b64 = crop_with_boxes(imgs[(doc, pg)], crop, boxes)
            who = LYN if doc == 'LY' else LQN
            cards.append(f'<div class=card id=x{num}><h3><span class=src>{CIRC[num]}</span>{who} {title} '
                         f'<span class=pg>PDF {pg}쪽</span></h3><img alt="원문 {pg}쪽 발췌" src="data:image/png;base64,{b64}">'
                         f'<div class=tx><div class=zh>{zh}</div><div class=ko>{ko}</div>'
                         f'{f"<div class=memo>{memo}</div>" if memo else ""}</div></div>')
    texts = (flat(PDFS['LY']), flat(PDFS['LQ']))
    cards.insert(0, shared_card(texts))
    # 합 확인
    assert 11 + 15 * 5 == 86 and 11 + 14 * 5 == 81
    rem = remaining()
    assert all(rem[g] == 11 for g in GROUPS), rem
    assert all((DEAD[g] + FAIL[g]) == 4 for g in GROUPS if DEAD[g] is not None)
    html = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>황기 갈근 실험 쥐 수</title><style>{CSS}</style></head><body>
<header><h1>황기·갈근 실험(刘烨 2014, 刘倩 2017 학위논문): 쥐 수 흐름과 표마다 적힌 n</h1>
<p>Figure 6 패널 d 의 원문. 패널 d 의 분산비는 두 group 의 SD 만 쓴다. 그 SD 가 몇 마리(몇 개 값)에서 나왔는지를 원문의 쥐 수 흐름과, 원문이 인쇄한 요인 분산분석 P 를 다시 계산해 맞는 n 으로 확인한다.
“더했더니 흔들림이 줄었다” 를 동물 사이 변동으로 읽어도 되는지가 이 SD 의 단위에 달려 있기 때문이다. 아래 숫자는 원문 인쇄값과, 원문 인쇄값으로 우리가 계산한 값(파란 칸, 계산 표)을 구분해 적는다.
원문: <code>obsidian/99_Assets/papers/LiuYe2014_HuangqiGegen_thesis.pdf</code>, <code>LiuQian2017_HuangqiGegen_thesis.pdf</code>. 숫자 옆 붉은 번호(⓪–㉑)가 오른쪽 원문 발췌와 이어진다.</p></header>
<div class=wrap><div class=left>
<div class=flow><span class=b>SD 쥐 86 <span class=src>⑪</span></span><span class=ar>→</span><span class=b>정상 11</span><span class=ar>+</span>
<span class=b>STZ 처리 15 × 5 = 75 <span class=src>⓪ ⑩ ⑫⑬</span></span><span class=ar>→</span>
<span class=b>사망 + 모형 안 됨 = 4 (5개 group 각각) <span class=src>⑮</span></span><span class=ar>→</span><span class=b>group 마다 남은 11</span></div>
{table_html()}
<div class=legend><span style="background:var(--ok)">남은 수(또는 조모형 전 배정)와 같음</span><span style="background:var(--calc)">우리가 뺀 값</span><span style="background:var(--part)">남은 수보다 작음(일부 표본)</span><span style="background:var(--bad);outline:2px solid var(--badline)">남은 수보다 큼</span></div>
<div class=box><h2>표마다 인쇄된 n / 원문 P 를 재현하는 n</h2>
<p class=note style="font-size:13px">원문이 인쇄한 2×2 요인 분산분석 P(A = 황기, B = 갈근, A×B)를 네 group(황기갈근탕, 황기, 갈근, 모형)의 mean·SD 와 같은 n 으로 다시 계산해, 인쇄 P 를 소수 셋째 자리까지 맞히는 n(3–15)을 찾았다. mean·SD 는 인쇄 자리 반올림 안에서 4,000번 흔들었다. 인쇄 P 가 일부만 있는 표는 그것만 맞혔다. 코드 <code>check_liu2014_2017_n_from_p.py</code>, 표 <code>n_from_anova_p.csv</code>. 금작근 표 5·9 가 인쇄 n 에서만 재현되어 방법이 작동함은 이미 확인했다.</p>
{repro_html()}
<ul class=chk>
<li><b>인쇄 n 에서 재현:</b> 刘烨 표 1 혈당(A×B 0.058; n=11 에서만), 표 4 ADPN·GLUT4·INS(n=11 에서만), 표 6 IL-15(11, 12), 刘倩 표 6 Ins(10–12).</li>
<li><b>인쇄 n 과 다름:</b> 刘烨 표 2 CHO·TG 는 n=11 로 계산하면 A×B 0.026, 0.001 로 인쇄 0.064, 0.006 과 크게 다르고, n=8 근처에서 가까워진다(TG 는 n=8 에서 재현, CHO 는 n=8 에서 A 0.033, A×B 0.059 로 인쇄 0.030, 0.064 에 가까우나 일치하지 않음). 刘倩 표 7(AdipoR1, GLUT-4)·표 8(p38 MAPK, PPARα)은 n=3 에서만 인쇄 A×B 가 재현된다.</li>
<li><b>어느 같은 n 으로도 재현 안 됨:</b> 刘烨 표 6 IL-12, 刘倩 표 7 AMPK. 이 경우 n 이 아닌 다른 원인(SD 를 SEM 으로 인쇄했거나, 다른 표본의 P 를 실었거나, 오기)을 배제할 수 없다. 원문에 설명이 없다.</li>
<li><b>구별 못함:</b> LEP, InsR, TNF-α 는 인쇄 P 가 0.000 이라 n 6 이상이면 모두 같다.</li>
<li><b>刘烨 표 8·9(n=3, 별표만):</b> 6개 group mean·SD 로 LSD(풀링 분산) 별표 판정을 n=3 으로 다시 계산한 28개 비교 가운데 4개가 어긋난다. 3개는 문턱 근처(P 0.0103 인쇄 ▲▲, 0.0473 인쇄 별표 없음, 0.0102 인쇄 ▲▲)로 인쇄 자리 반올림 안에서 뒤집힐 수 있다. 1개는 그렇지 않다: 표 9 PPARα 에서 정상 대 모형(mean 차 0.17)이 ▲ 인데 갈근 대 모형(차 0.12)은 ▲▲ 이다. 같은 n 이면 LSD 분모가 모든 쌍에서 같아서 차이가 큰 쪽의 P 가 더 작아야 하므로, n 과 무관하게 맞지 않는 별표 배치이다(<code>star_check_n3.csv</code>). 원문의 같은 쪽 본문은 정상 대 모형을 P&lt;0.05 로 적는다.</li>
</ul></div>
<div class=box><h2>무엇이 맞고 무엇이 안 맞나</h2>
<ul>
<li><b>쥐 수 흐름은 닫힌다.</b> 5개 STZ group 은 15 − (사망 + 모형 안 됨 4) = 11 이고(刘倩 2.5절, PDF 15쪽), 정상 group 은 11 배정에 사망 서술이 없다. 刘烨 표 1 이 같은 15 → 11 을 보인다. 설명 없이 빠진 쥐는 두 논문을 합치면 없다.</li>
<li><b>n 이 남은 수를 넘는 표는 없다.</b> 가장 큰 인쇄 n 이 11 이다. 금작근에서 생긴 문제(표 7 n=10 이 생존 7–9 를 넘음)는 이 실험에 없다.</li>
<li><b>대신 다른 종류의 문제가 있다.</b> 표 제목의 n 이 분석에 들어간 값의 개수와 다를 수 있는 표가 있다: 刘烨 표 2(CHO·TG)와 刘倩 표 7–8 의 mRNA. 이 가운데 刘倩 표 7–8 은 인쇄 n=11 인데 P 는 n=3 에서만 재현된다. 확인한 사실은 여기까지이고, 3 이 qPCR 의 쥐 3마리인지 반복 3회인지는 원문에 없다(방법 절에 표본 수 문장이 없음).</li>
<li><b>모형 안 됨의 시점이 두 문장에서 다르다.</b> 刘倩 2.3절은 모형 처리 7 d 뒤 혈당으로 판정해 제외한다고 적고, 2.5절은 30 d 에 사망·모형 안 됨·혈당 측정 불가를 제외한다고 적는다. 사망 시점과 이유는 없다.</li>
<li><b>group 15 대 14:</b> 刘烨 영문 초록 “14 each group” 은 중문 초록·2.2절·刘倩의 15 와 다르다(14 × 5 + 11 = 81 ≠ 86).</li>
<li><b>그림에의 연결.</b> 분산비는 SD 만 쓰므로 n 표기가 바뀌어도 숫자는 변하지 않는다. 바뀌는 것은 읽기이다: SD 가 3개 값에서 나왔다면 정밀도가 낮고, 쥐 개체 변동이 아닌 반복 변동일 가능성이 열려 있다. 패널 d 의 현재 n 표기(“n = 11 rats/group; Tables 8–9 (Liu Ye): n = 3”)에서 刘倩 표 7–8 mRNA 와 刘烨 표 2 는 이 확인으로 11 이라고 단정할 근거가 약해진다. 표기를 어떻게 고칠지는 사용자 판단이다(이 작업에서 그림·data.py 는 고치지 않음).</li>
</ul></div>
</div><div class=right>
{''.join(cards)}
</div></div></body></html>"""
    path = OUT / 'liu2014_2017_animal_counts.html'
    path.write_text(html, encoding='utf-8')
    print(path, len(html) // 1024, 'KB')


if __name__ == '__main__':
    main()
