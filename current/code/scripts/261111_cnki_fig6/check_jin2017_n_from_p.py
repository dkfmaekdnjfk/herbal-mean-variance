"""金毅 2017 학위논문 표 2-1-1(rats)·표 2-2-1(mice)의 인쇄된 n=8 이 별표 판정과 모순되는지 확인한다.

聂浩坤 2022 의 check_nie_n_from_p.py 는 원문이 P 를 숫자(소수 셋째 자리)로 인쇄해서 n 을 역산했다.
金毅 2017 은 P·F·t 를 숫자로 인쇄하지 않고 별표(* P<0.05, ** P<0.01; 모델군 대비, 모델군은 정상군 대비 Δ)만 인쇄하며,
통계 절(PDF 48쪽 2.4, 56쪽 2.4)은 「SPSS 16.0」만 쓰고 사후검정 이름이 없다. 그래서 n 을 역산할 수 없다.
대신 가장 느슨한(가장 별이 많이 나오는) 흔한 방법인 두 군 pooled-variance Student t(보정 없음)로
인쇄된 mean·SD 와 n 에서 별을 예측하고, 인쇄된 별이 그 n 에서 도달 불가능한지(인쇄된 별 수 > 예측)를 센다.
n 을 4–12 로 바꿔 세어, n=8 에서 불가능한 별이 없는지·n 이 작으면 불가능한 별이 생기는지를 본다.
인쇄된 별이 예측보다 적은 칸은 다중비교 보정(Dunnett 등)이나 다른 검정 때문일 수 있어 n 의 증거가 아니다.

입력: 별표·mean·SD 전사 results/runs/2611/261111_cnki_cui_like/credibility/sig_image/cnki_Jin2017_DangguiHonghua_thesis.csv
     (sig_image 열 = 쪽 이미지에서 다시 읽은 별표). 표 2-1-1 252칸, 표 2-2-1 201칸 중 정상·모델·투여 비교 칸.
출력: results/runs/2611/261111_cnki_fig6/n_check/jin2017/star_vs_n.csv

실행: /tmp/cui_figure_overview_env/bin/python -I code/scripts/261111_cnki_fig6/check_jin2017_n_from_p.py
(scipy 가 이 환경에 없어 t 분포 꼬리 확률은 math 로 계산한다.)
"""
import csv
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / 'results/runs/2611/261111_cnki_cui_like/credibility/sig_image/cnki_Jin2017_DangguiHonghua_thesis.csv'
OUT = ROOT / 'results/runs/2611/261111_cnki_fig6/n_check/jin2017/star_vs_n.csv'

TABLES = {'表2-1-1': 'rats (PDF 50쪽)', '表2-2-1': 'mice (PDF 58쪽)'}
PRINTED_N = 8                       # 두 표 제목의 n = 8 (PDF 50쪽, 58쪽)


def _betacf(a, b, x):
    """regularized incomplete beta 의 연분수 (Numerical Recipes 형)."""
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1 + aa * d; d = 1 / (d if abs(d) > tiny else tiny)
        c = 1 + aa / c; c = c if abs(c) > tiny else tiny
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1 + aa * d; d = 1 / (d if abs(d) > tiny else tiny)
        c = 1 + aa / c; c = c if abs(c) > tiny else tiny
        delta = d * c
        h *= delta
        if abs(delta - 1) < 1e-14:
            break
    return h


def betainc(a, b, x):
    if x <= 0 or x >= 1:
        return float(x >= 1)
    lbeta = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
    front = math.exp(lbeta + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return front * _betacf(a, b, x) / a
    return 1 - front * _betacf(b, a, 1 - x) / b


def p_two_sided(t, df):
    """두 군 t 검정의 양쪽 P = I_{df/(df+t²)}(df/2, 1/2)."""
    return betainc(df / 2, 0.5, df / (df + t * t))


def level(p):
    return 2 if p < 0.01 else 1 if p < 0.05 else 0


def load():
    """표마다 {endpoint: {group: (mean, sd, 인쇄된 별 수)}}. 정상군 대비 Δ 도 별 수로 센다(Δ = 1, ΔΔ = 2)."""
    out = {t: {} for t in TABLES}
    for r in csv.DictReader(open(SRC, encoding='utf-8')):
        if r['table'] in TABLES:
            out[r['table']].setdefault(r['endpoint'], {})[r['group']] = (float(r['mean']), float(r['disp']), len(r['sig_image']))
    return out


def main():
    data = load()
    # 쪽 이미지를 직접 읽은 값과 대조 (표 2-1-1 PDF 50쪽, 표 2-2-1 PDF 58쪽)
    assert data['表2-1-1']['WBV 200 s-1']['DG0.5'] == (4.94, 0.33, 1)
    assert data['表2-1-1']['WBV 200 s-1']['DG1'] == (4.67, 0.34, 2)
    assert data['表2-1-1']['WBV 200 s-1']['模型'] == (5.45, 0.33, 2)
    assert data['表2-1-1']['WBV 1 s-1']['GH 1:2 (8)'] == (15.48, 8.15, 0)
    assert data['表2-2-1']['WBC']['HH6'] == (4.18, 0.18, 1)
    assert data['表2-2-1']['WBC']['模型'] == (3.89, 0.23, 2)
    assert data['表2-2-1']['LC']['GH 4:1 (2)'] == (3.29, 0.28, 0)
    assert data['表2-2-1']['PC']['HH2'] == (482.43, 32.40, 2)
    assert data['表2-2-1']['HCT']['DG 6'] == (44.10, 1.10, 2)
    rows, unreachable = [], []
    for t, desc in TABLES.items():
        ngroups = {len(g) for g in data[t].values()}
        print(t, desc, '원문 행(group) 수', ngroups, '지표 수', len(data[t]))
        for n in range(4, 13):
            c = dict(eq=0, printed_more=0, printed_fewer=0)
            for e, g in data[t].items():
                for grp, (m, sd, printed) in g.items():
                    if grp == '正常':
                        continue
                    rm, rsd, _ = g['正常'] if grp == '模型' else g['模型']      # 모델군은 정상군 대비, 나머지는 모델군 대비
                    se = math.sqrt((sd ** 2 + rsd ** 2) / n)
                    pr = level(p_two_sided(abs(m - rm) / se, 2 * n - 2))
                    k = 'eq' if printed == pr else 'printed_more' if printed > pr else 'printed_fewer'
                    c[k] += 1
                    if k == 'printed_more' and n == PRINTED_N:
                        unreachable.append((t, e, grp))
            tot = sum(c.values())
            rows.append(dict(table=t, n_printed=PRINTED_N, n_tried=n, cells=tot, star_equal=c['eq'],
                             printed_more_than_predicted=c['printed_more'], printed_fewer_than_predicted=c['printed_fewer']))
            print(f"  n={n:2d}: 같음 {c['eq']:3d}  인쇄 별이 예측보다 많음 {c['printed_more']:3d}  적음 {c['printed_fewer']:3d}  (칸 {tot})")
    print('n=8 에서 인쇄 별이 예측보다 많은 칸:', unreachable)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(OUT)


if __name__ == '__main__':
    main()
