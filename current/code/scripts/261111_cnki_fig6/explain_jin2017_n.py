"""金毅 2017 학위논문 두 실험(rats 표 2-1-1, mice 표 2-2-1)의 동물 수 흐름과 표마다 적힌 n 을 한 HTML 로 보인다.

왼쪽: group별 동물 수가 배정 → 사망·제외 → 표의 n 으로 어떻게 이어지는지(원문 숫자만, 우리가 계산한 값은 표시).
오른쪽: 각 숫자가 나온 원문 쪽을 잘라 상자로 짚고, 원문과 직역을 붙인다.

explain_nie_n.py 를 cp 한 뒤 바꿨다. 쪽 렌더링·상자 그리기·단언 방식을 이어받았다.
다른 점: 이 PDF 는 스캔본이라 글자 층이 OCR 이고 한자·숫자가 깨져 있어 find_box 의 글자 단위 찾기를 쓸 수 없다.
그래서 상자는 쪽 좌표(pt)로 직접 지정하고, OCR 이 숫자·글자를 제대로 가진 자리(8, 只, 每组, 표 제목의 n=8)는
같은 좌표 안에 OCR 낱말이 있는지 단언한다. 나머지는 렌더한 쪽 이미지에서 사람이 확인했다(보고서의 확인 방법 참조).
표 행 라벨 상자는 OCR 라벨 낱말의 y 좌표 간격(약 16.6 pt)에서 계산했다.

실행: /tmp/cui_figure_overview_env/bin/python -I code/scripts/261111_cnki_fig6/explain_jin2017_n.py
(먼저 check_jin2017_n_from_p.py 를 실행해 star_vs_n.csv 를 만든다.)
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
PDF = ROOT / 'obsidian/99_Assets/papers/Jin2017_DangguiHonghua_thesis.pdf'
OUT = ROOT / 'results/runs/2611/261111_cnki_fig6/n_check/jin2017'
DPI = 200
S = DPI / 72


def render(pg, tmp):
    stem = Path(tmp) / f'p{pg}'
    subprocess.run(['pdftoppm', '-f', str(pg), '-l', str(pg), '-r', str(DPI), '-png', '-singlefile', str(PDF), str(stem)],
                   check=True)
    return Image.open(f'{stem}.png').convert('RGB')


RED = (214, 39, 40)
GRAY = (110, 110, 118)
# 그림에 쓴 group 별 상자 색 (A = 단일 본초 단독, A+B = 당귀+홍화 배합)
PAL = [(31, 100, 200), (230, 120, 0), (40, 150, 60), (140, 80, 190), (23, 160, 180), (190, 60, 120), (120, 85, 60)]


def crop_with_boxes(img, crop_pt, boxes_pt, pad=2.5, name=None):
    im = img.copy()
    d = ImageDraw.Draw(im)
    for b, col in boxes_pt:
        d.rectangle([(b[0] - pad) * S, (b[1] - pad) * S, (b[2] + pad) * S, (b[3] + pad) * S], outline=col, width=5)
    c = im.crop([int(v * S) for v in crop_pt])
    if name:
        (OUT / 'crops').mkdir(parents=True, exist_ok=True)
        c.save(OUT / 'crops' / f'{name}.png')
    buf = io.BytesIO()
    c.save(buf, 'PNG', optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


def ocr_words(pg):
    x = subprocess.run(['pdftotext', '-f', str(pg), '-l', str(pg), '-bbox', str(PDF), '-'], capture_output=True, text=True,
                       check=True).stdout
    x = re.sub(r'<!DOCTYPE[^>]*>', '', x).replace('xmlns="http://www.w3.org/1999/xhtml"', '')
    return [(w.text or '', *[float(w.get(k)) for k in ('xMin', 'yMin', 'xMax', 'yMax')]) for w in ET.fromstring(x).iter('word')]


def ocr_in(pg, rect):
    """상자 안(낱말 중심 기준)에 있는 OCR 낱말을 이어 붙인 글자."""
    return ''.join(w[0] for w in ocr_words(pg) if rect[0] <= (w[1] + w[3]) / 2 <= rect[2] and rect[1] <= (w[2] + w[4]) / 2 <= rect[3])


def row_rect(i, y0, pitch, x0, x1, h=7.6):
    c = y0 + pitch * i
    return (x0, c - h, x1, c + h)


RAT_ROWS = ['正常', '模型'] + [f'DG {x}' for x in ('0.5', '1', '2', '4', '6', '10')] + [f'HH {x}' for x in ('0.5', '1', '2', '4', '6', '10')] + [
    'GH 4:1 (6)', 'GH 4:1 (3)', 'GH 1:1 (6)', 'GH 1:1 (2)', 'GH 2:3 (7)', 'GH 2:3 (3)', 'GH 1:4 (8)', 'GH 1:4 (4)',
    'GH 1:2 (8)', 'GH 1:2 (4)', 'GH 2:1 (7)', 'GH 2:1 (3)', 'GH 3:2 (7)', 'GH 3:2 (3)']
MOUSE_ROWS = ['正常', '模型'] + [f'DG {x}' for x in ('0.5', '1', '2', '4', '6')] + [f'HH {x}' for x in ('0.5', '1', '2', '4', '6')] + [
    'GH 1:4 (6)', 'GH 1:4 (2)', 'GH 1:2 (5)', 'GH 1:2 (2)', 'GH 2:3 (5)', 'GH 2:3 (2)', 'GH 1:1 (4)', 'GH 1:1 (2)',
    'GH 3:2 (5)', 'GH 3:2 (2)', 'GH 2:1 (5)', 'GH 2:1 (2)', 'GH 4:1 (4)', 'GH 4:1 (2)']
assert len(RAT_ROWS) == 28 and len(MOUSE_ROWS) == 26
# 그림에 쓴 group (data.py 의 spec: rat A = DG 2·DG 4·HH6·HH10, mice A = DG1·DG2) 과 더한 배합 (effects.csv 의 group_AB)
RAT_USED = ['正常', '模型', 'DG 2', 'DG 4', 'HH 6', 'HH 10', 'GH 1:2 (4)', 'GH 1:2 (8)', 'GH 1:4 (4)']
MOUSE_USED = ['正常', '模型', 'DG 1', 'DG 2', 'GH 1:2 (2)', 'GH 2:1 (2)']
RAT_PAIRS = [('DG 2', 'GH 1:2 (4)'), ('DG 4', 'GH 1:2 (8)'), ('HH 10', 'GH 1:2 (8)'), ('HH 6', 'GH 1:4 (4)')]
MOUSE_PAIRS = [('DG 1', 'GH 1:2 (2)'), ('DG 2', 'GH 2:1 (2)')]
# rats 와 mice 는 서로 다른 표라 색을 따로 쓴다 (같은 이름 DG 2 는 두 표에서 같은 색)
UCOL = {'DG 2': PAL[0], 'DG 4': PAL[1], 'HH 6': PAL[2], 'HH 10': PAL[3], 'GH 1:2 (4)': PAL[4], 'GH 1:2 (8)': PAL[5], 'GH 1:4 (4)': PAL[6],
        'DG 1': PAL[1], 'GH 1:2 (2)': PAL[3], 'GH 2:1 (2)': PAL[2]}
UCOL['正常'] = UCOL['模型'] = GRAY


def used_boxes(rows, used, y0, pitch, x0, x1):
    return [(row_rect(rows.index(g), y0, pitch, x0, x1), UCOL[g]) for g in used]


# 원문 발췌 카드: dict(id, title, pg, crop, boxes[(rect, color, OCR 에 있어야 할 글자 또는 None)], zh, ko, memo)
def X(id, title, pg, crop, boxes, zh, ko, memo=''):
    return dict(id=id, title=title, pg=pg, crop=crop, boxes=boxes, zh=zh, ko=ko, memo=memo)


RAT_CARDS = [
    X('R1', '1.1 동물: 마리 수가 적혀 있지 않다', 47, (55, 438, 545, 526),
      [((58, 461, 537, 521), RED, None)],
      '清洁级SD大鼠，♀，质量200±20 g左右，由上海杰思捷实验动物有限公司提供，许可证号SCXK（沪）：2013-0006。所有动物实验均按照南京中医药大学动物饲养和使用指南进行，并经南京中医药大学实验动物伦理委员会批准。',
      '청결급 SD 쥐, 암컷, 체중 200±20 g 가량, 상하이 지에쓰제 실험동물 유한회사가 공급, 허가증 번호 SCXK(호) 2013-0006. 모든 동물 실험은 난징중의약대학 동물 사육·사용 지침에 따라 하였고 난징중의약대학 실험동물 윤리위원회의 승인을 받았다.',
      '구입한 마리 수가 이 절에 없다(PDF 47쪽, 인쇄 쪽 34).'),
    X('R2', '2.2 분조: 28개 group, group마다 8마리', 48, (58, 366, 545, 464),
      [((82, 384, 307, 399), RED, ['８', '每组', '只']), ((308, 384, 537, 399), (31, 100, 200), None), ((58, 404, 537, 438), (31, 100, 200), None), ((58, 444, 250, 459), (31, 100, 200), None)],
      '实验动物按体重随机分为28组，每组8只，分别为正常组、模型组、当归单味药和红花单味药组（均设6个不同剂量，分别是0.5、1、2、4、6、10倍临床等效量，参考药典用量，分别取当归生药量10 g、红花生药量8 g为临床1倍量）、当归-红花药对组（7个不同配比，每个配比设高、低剂量）。',
      '실험 동물을 체중에 따라 무작위로 28개 군으로 나누었고 군마다 8마리이며, 각각 정상군, 모형군, 당귀 단미약·홍화 단미약군(모두 6가지 용량, 각각 임상 등가량의 0.5·1·2·4·6·10배, 약전 용량 참고, 당귀 생약량 10 g·홍화 생약량 8 g을 임상 1배로 함), 당귀-홍화 약대군(7가지 배합비, 배합비마다 높은 용량과 낮은 용량을 둠)이다.',
      '빨간 상자: 28개 군, 군마다 8마리. 파란 상자: 군의 구성 2 + 6 + 6 + 14(7 배합비 × 높은·낮은 용량) = 28 (이 합은 우리가 함). 28 × 8 = 224 는 원문에 적혀 있지 않다(우리가 곱함). 이어지는 문장에 투여 7일(第7次给药后30 min 채혈)이 적혀 있고 사망·제외는 적혀 있지 않다.'),
    X('R3', '2.2 계속: 7일 투여, 마지막 투여 30분 뒤 한 번 채혈', 48, (58, 478, 545, 582),
      [((300, 503, 537, 519), RED, None), ((58, 523, 537, 539), RED, None), ((58, 543, 537, 559), RED, None)],
      '括号内为临床等效量倍数（参考桃红四物汤的临床用量，临床1倍量总量设为15 g）。灌胃每次1 mL/100 g（体重），每日早晚各1次，共7次，第5次给药后各组大鼠按照相应的造模方法复制急性血瘀模型，第7次给药后30 min后颈总动脉取血，测定各项指标。正常组和模型组大鼠灌胃等体积生理盐水。',
      '괄호 안은 임상 등가량의 배수이다(도인홍화사물탕의 임상 용량을 참고하여 임상 1배 총량을 15 g 으로 정함). 1회 위에 1 mL/100 g(체중)을 투여하고, 매일 아침·저녁 각 1회, 모두 7회이며, 5회째 투여 후 각 군 쥐에 해당하는 모형 제작 방법으로 급성 혈어 모형을 만들고, 7회째 투여 30분 뒤 총경동맥에서 채혈하여 각 지표를 측정하였다. 정상군과 모형군은 같은 부피의 생리식염수를 위에 투여하였다.',
      '채혈이 한 번이고 그 한 번의 혈액으로 WBV·PV·ESR·HCT 등 모든 지표를 잰다(2.3절, PDF 48쪽). 그래서 표 한 칸의 n 은 동물 수로 읽힌다(원문이 「한 마리당 한 값」이라고 적은 것은 아니다). 모형 제작은 5회째 투여 뒤에 한다.'),
    X('R4', '2.4 통계: SPSS 16.0 만, 사후검정 이름 없음', 48, (58, 660, 545, 725),
      [((82, 684, 312, 699), RED, None)],
      '实验数据采用SPSS 16.0软件进行统计分析。依据多指标综合指数法，实验过程中收集的数据结果将被整合和标化，依据以下公式计算…',
      '실험 자료는 SPSS 16.0 소프트웨어로 통계 분석하였다. 다지표 종합지수법에 따라 실험 과정에서 수집한 자료를 통합·표준화하며, 다음 식으로 계산하였다…',
      '이 절은 PDF 49쪽 첫 줄(「加和值」)에서 끝난다. 분산분석·사후검정 이름도, P 를 숫자로 인쇄한다는 말도 없다. 그래서 n 을 P 에서 거꾸로 셀 수 없다.'),
    X('R5', '3.2 결과: 모형 성공 판정', 49, (60, 205, 545, 262),
      [((188, 243, 262, 258), RED, None)],
      '与正常组相比，模型组的WBV、ESR、HCT、WBRVL均有明显升高，差异具有显著性（P<0.05，P<0.01），证明造模成功。',
      '정상군과 비교하여 모형군의 WBV, ESR, HCT, WBRVL 이 모두 뚜렷이 높아졌고 차이가 유의하였으며(P<0.05, P<0.01), 모형 제작이 성공했음을 증명한다.',
      '모형군 전체에 대한 판정 한 문장이다. 성공·실패 마리 수, 사망, 제외는 3.1–3.3절(PDF 49–51쪽)에 없다.'),
    X('R6', '표 2-1-1 제목: n = 8', 50, (50, 58, 545, 102),
      [((452, 66, 527, 86), RED, ['８']), ((364, 88, 430, 100), RED, None)],
      '表2-1-1 当归-红花不同比例和浓度对急性血瘀大鼠血液流变学的影响（x̄±s，n=8）\nTable 2-1-1 The effect of GH on rats（x̄±s，n=8）',
      '표 2-1-1 당귀-홍화의 서로 다른 비율과 농도가 급성 혈어 쥐의 혈액 유변학에 미치는 영향 (x̄±s, n=8)',
      '표 안에 group마다 n 을 따로 적지 않고 제목에 n 하나만 적었다. 별표는 각주(「与正常对照组比较 ΔP<0.05, ΔΔP<0.01; 与血瘀模型组比较 *P<0.05, **P<0.01」)뿐이고 P·F·t 숫자는 표에 없다.'),
    X('R7', '표 2-1-1 행: group 28개 (그림에 쓴 group 에 상자)', 50, (14, 100, 560, 626),
      [(b, c, None) for b, c in used_boxes(RAT_ROWS, RAT_USED, 144.3, 16.6, 22, 68)],
      '正常, 模型, DG 0.5–10 (6), HH 0.5–10 (6), GH 4:1 (6) … GH 3:2 (3) (14)',
      '정상, 모형, 당귀(DG) 6가지 용량, 홍화(HH) 6가지 용량, 당귀-홍화(GH) 14가지(7 배합비 × 2 용량) = 표 28행',
      '행 수 28 이 2.2절의 「28组」과 같다(세어서 확인). 상자 색은 왼쪽 표의 group 색과 같다. 정상·모형(회색)은 그림의 가로축 기준이다.'),
]
MOUSE_CARDS = [
    X('M1', '1.1 동물: 마리 수가 적혀 있지 않다', 55, (58, 366, 545, 446),
      [((58, 387, 525, 442), RED, None)],
      '清洁级ICR小鼠，♀，质量20±2 g，由上海杰思捷实验动物有限公司提供，许可证号SCXK（沪）：2013-0006。所有动物实验均按照南京中医药大学动物饲养和使用指南进行，并经南京中医药大学实验动物伦理委员会批准。',
      '청결급 ICR 생쥐, 암컷, 체중 20±2 g, 상하이 지에쓰제 실험동물 유한회사가 공급, 허가증 번호 SCXK(호) 2013-0006. 모든 동물 실험은 난징중의약대학 동물 사육·사용 지침에 따라 하였고 난징중의약대학 실험동물 윤리위원회의 승인을 받았다.',
      '구입한 마리 수가 없다(PDF 55쪽, 인쇄 쪽 42). 1.2 약재는 「第一节」을 참조하라고만 적혀 있다.'),
    X('M2', '2.2 분조: 208마리, 26개 group, group마다 8마리', 55, (60, 682, 545, 740),
      [((86, 707, 123, 723), RED, ['８', '只']), ((230, 707, 312, 723), RED, ['８', '只'])],
      '208只实验小鼠被随机分为26组，每组8只，包括正常组，模型组，当归单味药组（DG），红花单味药组（HH），当归-红花药对组（GH）。',
      '실험 생쥐 208마리를 무작위로 26개 군으로 나누었고 군마다 8마리이며, 정상군, 모형군, 당귀 단미약군(DG), 홍화 단미약군(HH), 당귀-홍화 약대군(GH)을 포함한다.',
      '208 = 26 × 8 (우리가 곱해 확인). 이 문장이 총 마리 수를 직접 적은 유일한 곳이다. 쥐 실험(R2)에는 총 마리 수가 없다.'),
    X('M3', '2.2 계속과 2.4 통계: 사망·제외 없음, SPSS 16.0 만', 56, (55, 160, 545, 222),
      [((57, 185, 525, 199), RED, None), ((57, 205, 203, 219), RED, None)],
      '…每天1次，连续7 d，第7天给药后30 min眼眶取血，解剖取脏器，随后测定血常规和脏器指数等各项指标。',
      '…매일 1회, 연속 7일, 7일째 투여 30분 뒤 안와에서 채혈하고 장기를 해부하여 꺼낸 뒤 혈액 일반검사와 장기 지수 등 각 지표를 측정하였다.',
      '투여 기간과 채혈 시점만 적혀 있고 사망·제외는 없다.'),
    X('M4', '2.4 데이터 분석: SPSS 16.0 만, 사후검정 이름 없음', 56, (50, 340, 545, 400),
      [((80, 365, 312, 379), RED, None)],
      '实验数据采用SPSS 16.0软件进行统计分析。依据多指标综合指数法，实验过程中收集的数据结果将被整合和标化…',
      '실험 자료는 SPSS 16.0 소프트웨어로 통계 분석하였다. 다지표 종합지수법에 따라 실험 과정에서 수집한 자료를 통합·표준화하며…',
      '검정 이름도 P 를 숫자로 인쇄한다는 말도 없다.'),
    X('M5', '3.2 결과: 모형 성공 판정', 57, (58, 78, 545, 126),
      [((58, 82, 535, 98), RED, None), ((58, 102, 535, 119), RED, None)],
      '与正常组小鼠相比，模型组的各项指标（WBC、RBC、HGB、HCT、LY、PLT、TI和SI）差异均有统计学意义（P<0.01，P<0.05），说明血虚模型小鼠造模成功，见表2-2-1。',
      '정상군 생쥐와 비교하여 모형군의 각 지표(WBC, RBC, HGB, HCT, LY, PLT, TI, SI)의 차이가 모두 통계적으로 유의하였고(P<0.01, P<0.05), 혈허 모형 생쥐의 모형 제작이 성공했음을 보인다. 표 2-2-1 참조.',
      '성공·실패 마리 수나 사망·제외는 3.1–3.3절(PDF 56–59쪽)에 없다.'),
    X('M6', '표 2-2-1 제목: n = 8', 58, (50, 60, 545, 102),
      [((400, 66, 490, 83), RED, ['８']), ((340, 88, 490, 100), RED, ['８'])],
      '表2-2-1 当归-红花对血虚小鼠各指标的影响（x̄±s，n=8）\nTable 2-2-1 The peripheral blood indexes and organ indexes of GH（x̄±s，n=8）',
      '표 2-2-1 당귀-홍화가 혈허 생쥐의 각 지표에 미치는 영향 (x̄±s, n=8)',
      '쥐 실험과 같이 제목에 n 하나만 있다. 별표는 각주(「与正常组比较 ΔP<0.05, ΔΔP<0.01; 与血虚模型组比较 *P<0.05, **P<0.01」)뿐이다.'),
    X('M7', '표 2-2-1 행: group 26개 (그림에 쓴 group 에 상자)', 58, (14, 100, 560, 560),
      [(b, c, None) for b, c in used_boxes(MOUSE_ROWS, MOUSE_USED, 127.6, 16.7, 29, 74)],
      '正常, 模型, DG 0.5–6 (5), HH 0.5–6 (5), GH 1:4 (6) … GH 4:1 (2) (14)',
      '정상, 모형, 당귀(DG) 5가지 용량, 홍화(HH) 5가지 용량, 당귀-홍화(GH) 14가지(7 배합비 × 2 용량) = 표 26행',
      '행 수 26 이 2.2절의 「26组」과 같다(세어서 확인). 상자 색은 왼쪽 표의 group 색과 같다.'),
]
# 쪽·표 위치 요약 (왼쪽 표에서 쓴다)
EXPS = [
    dict(key='rat', head='실험 1: rats, 당귀 + 홍화 (Figure 6 패널 f, 표 2-1-1)', table='表2-1-1', pdfp='PDF 50쪽', used=RAT_USED, pairs=RAT_PAIRS,
         cards=RAT_CARDS, assign=8, ngroups=28, total='28 × 8 = 224 (원문에 총수 없음, 우리가 곱함)', ref_alloc='R2', ref_n='R6',
         flow=[('SD 암컷 쥐 (구입 수 없음)', 'R1'), ('28개 group × 8마리', 'R2'), ('7일 투여 후 채혈', 'R3'), ('표 2-1-1 n = 8', 'R6')]),
    dict(key='mouse', head='실험 2: mice, 당귀 + 홍화 (Figure 6 패널 g, 표 2-2-1)', table='表2-2-1', pdfp='PDF 58쪽', used=MOUSE_USED, pairs=MOUSE_PAIRS,
         cards=MOUSE_CARDS, assign=8, ngroups=26, total='208 (원문 직접), 26 × 8 = 208', ref_alloc='M2', ref_n='M6',
         flow=[('ICR 암컷 생쥐 (구입 수 없음)', 'M1'), ('208마리 → 26개 group × 8마리', 'M2'), ('7일 투여 후 채혈', 'M3'), ('표 2-2-1 n = 8', 'M6')]),
]


def cell(v, cls='', note=''):
    return f'<td class="{cls}">{v}{f"<div class=note>{note}</div>" if note else ""}</td>'


def sw(g):
    return f'<span class=sw style="background:rgb{UCOL[g]}"></span>'


def star_rows():
    import csv
    rows = list(csv.DictReader(open(OUT / 'star_vs_n.csv', encoding='utf-8')))
    return {(r['table'], int(r['n_tried'])): r for r in rows}


def left_html(e, stars):
    used, t = e['used'], e['table']
    role = {}
    for a, ab in e['pairs']:
        role[a] = role.get(a, '') + 'A '
        role[ab] = role.get(ab, '') + 'A+B '
    head = '<tr><th>group<div class=note>색 = 오른쪽 상자 색</div></th>' + ''.join(
        f'<th>{sw(g)}<b>{g}</b>' + (f'<div class=role>{role[g].strip()}</div>' if g in role else '<div class=role>가로축 기준</div>') + '</th>' for g in used) + '</tr>'
    rows = [head,
            f'<tr><th>배정 <span class=src>{e["ref_alloc"]}</span></th>' + ''.join(cell(e['assign']) for g in used) + '</tr>',
            '<tr><th>사망·제외<div class=note>원문 문장</div></th>' + ''.join(cell('없음', 'none') for g in used) + '</tr>',
            f'<tr><th>끝까지 산 동물<div class=note>배정 − 0 (우리가 둠)</div></th>' + ''.join(cell(e['assign'], 'calc') for g in used) + '</tr>',
            f'<tr><th>{t.replace("表", "표 ")} n <span class=src>{e["ref_n"]}</span><div class=note>제목에 하나</div></th>' + ''.join(
                cell(8, 'ok') for g in used) + '</tr>']
    flow = '<div class=flow>' + '<span class=ar>→</span>'.join(f'<span class=b>{a} <span class=src>{r}</span></span>' for a, r in e['flow']) + '</div>'
    s = {n: stars[(t, n)] for n in (4, 5, 6, 7, 8)}
    cells = int(s[8]['cells'])
    star = (f'<table class=qt><tr><th>표</th><th>제목의 n (인쇄)</th><th>원문이 인쇄한 검정 통계량</th><th>원문 P 를 재현하는 n (역산)</th><th>별표 점검: 인쇄된 별이 n 에서 도달 불가한 칸 / 비교 {cells}칸</th></tr>'
            f'<tr><td>{t.replace("表", "표 ")}<br><span class=note>{e["pdfp"]}</span></td><td class=num>8</td><td>별표(*, **, Δ, ΔΔ)뿐. P·F·t 숫자 없음</td>'
            f'<td class=num>역산 불가</td><td>n=8: <b>{s[8]["printed_more_than_predicted"]}</b>, n=7: {s[7]["printed_more_than_predicted"]}, n=6: {s[6]["printed_more_than_predicted"]}, '
            f'n=5: {s[5]["printed_more_than_predicted"]}, n=4: {s[4]["printed_more_than_predicted"]}</td></tr></table>')
    return f'{flow}<table class=grid>{"".join(rows)}</table>{star}'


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
    stars = star_rows()
    sections = []
    with tempfile.TemporaryDirectory() as tmp:
        imgs = {}
        for e in EXPS:
            cards = []
            for c in e['cards']:
                pg = c['pg']
                if pg not in imgs:
                    imgs[pg] = render(pg, tmp)
                boxes = []
                for rect, col, expect in c['boxes']:
                    cr = c['crop']
                    assert cr[0] <= rect[0] and rect[2] <= cr[2] and cr[1] <= rect[1] and rect[3] <= cr[3], (c['id'], rect, cr)
                    if expect:
                        got = ocr_in(pg, rect)
                        for ch in expect:
                            assert ch in got, (c['id'], rect, expect, got)
                    boxes.append((rect, col))
                b64 = crop_with_boxes(imgs[pg], c['crop'], boxes, name=c['id'])
                memo = f'<div class=memo>{c["memo"]}</div>' if c['memo'] else ''
                cards.append(f'<div class=card id=x{c["id"]}><h3><span class=src>{c["id"]}</span>{c["title"]} <span class=pg>PDF {pg}쪽</span></h3>'
                             f'<img alt="원문 {pg}쪽 발췌" src="data:image/png;base64,{b64}"><div class=tx>'
                             f'<div class=zh>{c["zh"].replace(chr(10), "<br>")}</div><div class=ko>{c["ko"]}</div>'
                             f'{memo}</div></div>')
            sections.append(f'<h2 class=sec>{e["head"]}</h2><div class=wrap><div class=left>{left_html(e, stars)}</div><div class=right>{"".join(cards)}</div></div>')
    rs, ms = stars[('表2-1-1', 8)], stars[('表2-2-1', 8)]
    summary = f"""<div class=box><h2>판정</h2><ul>
<li><b>동물 수 흐름은 두 실험 모두 배정 8마리 = 표 n 8 로 이어진다.</b> rats: 28개 group × 8마리(R2), mice: 208마리 = 26개 group × 8마리(M2). 구입 수, 모형 성공·실패 수, 사망, 제외를 적은 문장은 두 실험의 재료·방법·결과·토론(PDF 47–53쪽과 55–61쪽을 쪽 이미지로 읽음)에 없다.</li>
<li><b>n 이 생존 수를 넘는 표는 없다.</b> 사망·제외 문장이 없으므로 생존 수를 배정과 같은 8로 읽는다(우리가 둔 값). 금작근의 표 7(n=10 이 생존 수 7–9 를 넘음)과 같은 종류의 어긋남은 이 두 표에서 나타나지 않는다.</li>
<li><b>역산 n 은 없다.</b> 원문은 P·F·t 를 숫자로 인쇄하지 않고 별표만 쓰며 통계 절은 「SPSS 16.0」뿐이다(R4, M4). 별표 점검: 두 군 Student t(보정 없음)로 예측한 별보다 인쇄된 별이 많은 칸이 n=8 에서 rats {rs["printed_more_than_predicted"]}/{rs["cells"]}, mice {ms["printed_more_than_predicted"]}/{ms["cells"]}이고 n=7 에서도 0이다. n≤6 에서는 mice 18칸(n=6), rats 1칸(n=6)·6칸(n=5)이 생겨 모순이 된다. 따라서 별은 n≥7 과 모순이 없고 n≤6 과는 모순이다. n=7 과 8, 또는 그 이상을 가르지는 못한다. n 이 커질수록 예측 별이 줄어 인쇄된 별이 예측보다 많은 칸은 더 생기지 않기 때문이다.</li>
<li><b>설명 없는 제외:</b> 원문이 사망·제외를 적지 않아 「제외가 없었다」와 「적지 않았다」를 구별할 수 없다. 확인된 사실은 배정 수와 표 n 이 같다는 것까지다.</li>
<li><b>연구상 의미:</b> n 이 배정 수와 같고 채혈이 동물당 한 번(R3, M3)이므로, 표의 ± 가 SD 라면 그 SD 는 동물 8마리 사이의 흔들림(개체 간 차이를 포함한 X)으로 읽을 수 있다. 금작근 표 7 처럼 동물보다 많은 값(시야·사진)이 섞였을 가능성은 이 두 표에서 지지되지 않는다. 다만 ± 가 SD 라는 것은 원문이 통계 절에 적은 「x̄±s」 표기에 의존한 읽기이고, 원문이 동물당 값 하나라고 직접 쓴 것은 아니다.</li>
</ul></div>"""
    html = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>당귀 홍화 동물 수</title><style>{CSS}h2.sec{{max-width:1500px;margin:18px auto 0;padding:0 16px;font-size:18px}}.wrap+h2.sec{{margin-top:28px}}td.none{{color:var(--ink2);font-weight:400;font-size:13px}}.right{{min-width:0}}</style></head><body>
<header><h1>金毅 2017 학위논문 두 실험: 동물 수는 어떻게 이어지고, 표마다 n 은 얼마로 적혔나</h1>
<p>Figure 6 패널 f(rats, 표 2-1-1)와 g(mice, 표 2-2-1)의 원문. 왼쪽 표의 붉은 번호가 오른쪽 원문 발췌와 이어진다. 원문 파일: <code>obsidian/99_Assets/papers/Jin2017_DangguiHonghua_thesis.pdf</code>. 별표 점검 계산: <code>code/scripts/261111_cnki_fig6/check_jin2017_n_from_p.py</code></p>
{summary}</header>
{''.join(sections)}
</body></html>"""
    path = OUT / 'jin2017_animal_counts.html'
    path.write_text(html, encoding='utf-8')
    print(path, len(html) // 1024, 'KB')


if __name__ == '__main__':
    main()
