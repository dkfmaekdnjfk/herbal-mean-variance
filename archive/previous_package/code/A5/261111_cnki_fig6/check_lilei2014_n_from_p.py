"""李磊 Li Lei 2014 학위논문(栀子柏皮汤 拆方, 6장) 표 5-1·5-2·6-3·6-4 의 n 을 원문 인쇄 숫자에서 거꾸로 확인한다.

이 논문은 P 값 숫자를 인쇄하지 않고 별표(1)–4) 윗첨자)만 인쇄한다(통계 절 "t 检验", SPSS 19.0, PDF 62쪽).
그래서 금작근(check_nie_n_from_p.py)처럼 P 를 재현하는 n 을 찾을 수 없다. 대신 두 가지를 한다.
 (1) 별표 판정과 n: 원문 별표 기준은 모형군 대 정상군(1: P<0.05, 2: P<0.01), 나머지 군 대 모형군(3: P<0.05, 4: P<0.01),
     별표 없음은 P≥0.05 로 읽는다. 표마다 인쇄된 mean±SD 로 독립 두 표본 t 검사를 n=4–12 로 다시 하여, 별표 판정이 몇 개나
     어긋나는지 센다(mean·SD 를 인쇄 자리 반올림 폭 안에서 흔든 최소 어긋남도 함께). n 이 별표를 가르는지 보는 것이 목적이다.
 (2) 표 6-4 의 점수: 한 마리에 정수 점수 하나를 주고 mean±SD 를 냈다고 보면, mean×n 이 정수여야 하고 SD 가 맞는
     정수 점수 목록이 있어야 한다. 가능한 n 과 SD 분모(n 또는 n−1)를 센다.

새 설계(본체는 ANOVA 가 아닌 t 검사·정수 조합 확인). check_nie_n_from_p.py 에서 "인쇄 자리 반올림 폭 안에서 mean·SD 를 흔든다"는
방식과 CSV 저장 틀만 가져왔다.

실행: /tmp/cui_figure_overview_env/bin/python -I code/scripts/261111_cnki_fig6/check_lilei2014_n_from_p.py
"""
import csv
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/runs/2611/261111_cnki_fig6/n_check/lilei2014'

GROUPS = ['정상', '모형', '양성약', '전방', '치자+황백', '치자+감초', '황백+감초', '치자', '황백', '감초']
# 표마다 지표별 (mean 문자열, SD 문자열, 윗첨자). 윗첨자 0 은 없음. 원문 PDF 63(표5-1, 5-2 앞쪽), 64(표5-2 끝, 표6-3), 65(표6-4)쪽을 쪽 이미지와 대조.
T = {
    ('표5-1', 'ALT'): [('47.37', '5.53', 0), ('157.10', '15.87', 2), ('109.55', '10.41', 3), ('85.21', '8.77', 4), ('87.33', '12.41', 4),
                       ('76.95', '10.10', 4), ('123.05', '19.74', 0), ('104.66', '8.07', 3), ('144.30', '13.91', 0), ('168.22', '13.55', 0)],
    ('표5-1', 'AST'): [('114.87', '15.21', 0), ('589.75', '73.69', 2), ('404.11', '65.09', 3), ('300.82', '45.60', 4), ('285.46', '40.30', 4),
                       ('277.62', '49.45', 4), ('506.61', '95.49', 0), ('425.33', '87.62', 3), ('529.17', '103.50', 0), ('569.55', '88.99', 0)],
    ('표5-1', 'TBIL'): [('3.44', '0.64', 0), ('6.21', '0.81', 2), ('3.93', '0.51', 4), ('4.49', '0.70', 3), ('4.93', '0.37', 3),
                        ('5.57', '0.73', 0), ('6.03', '0.80', 0), ('5.89', '0.75', 0), ('5.99', '0.69', 0), ('6.03', '0.90', 0)],
    ('표5-2', 'TBA'): [('15.15', '3.41', 0), ('206.87', '9.05', 2), ('143.52', '8.50', 3), ('153.44', '8.70', 3), ('127.52', '9.04', 4),
                       ('119.75', '10.08', 4), ('195.03', '6.40', 0), ('107.51', '9.71', 4), ('187.02', '8.73', 0), ('218.25', '5.28', 0)],
    ('표5-2', 'C3'): [('0.44', '0.02', 0), ('0.63', '0.04', 2), ('0.48', '0.02', 4), ('0.55', '0.02', 3), ('0.57', '0.01', 3),
                      ('0.53', '0.01', 4), ('0.56', '0.02', 3), ('0.54', '0.02', 3), ('0.62', '0.01', 0), ('0.65', '0.01', 0)],
    ('표5-2', 'C4'): [('0.018', '0.001', 0), ('0.036', '0.001', 1), ('0.023', '0.001', 4), ('0.025', '0.001', 4), ('0.020', '0.001', 4),
                      ('0.027', '0.001', 4), ('0.027', '0.001', 4), ('0.027', '0.001', 4), ('0.035', '0.001', 0), ('0.037', '0.001', 0)],
    ('표6-3', 'MDA'): [('3.74', '0.78', 0), ('5.76', '1.20', 2), ('6.02', '1.08', 0), ('6.24', '1.24', 0), ('6.23', '1.59', 0),
                       ('4.83', '1.50', 3), ('6.34', '1.66', 0), ('6.61', '1.69', 0), ('6.73', '1.54', 0), ('7.12', '1.94', 0)],
    ('표6-3', 'SOD'): [('72.58', '8.55', 0), ('57.91', '8.64', 2), ('68.40', '10.29', 3), ('82.36', '9.01', 4), ('67.22', '8.61', 3),
                       ('66.13', '9.26', 3), ('73.46', '11.80', 4), ('77.29', '12.95', 4), ('79.46', '9.04', 4), ('76.17', '8.33', 4)],
    ('표6-4', '점수'): [('0.38', '0.48', 0), ('5.88', '2.52', 2), ('2.50', '1.66', 4), ('2.75', '1.85', 4), ('3.38', '1.73', 4),
                       ('3.63', '2.18', 4), ('4.88', '2.09', 3), ('4.63', '2.06', 3), ('5.63', '2.00', 0), ('5.50', '1.80', 0)],
}
# 표 6-4 의 등급 개수 열(-, +, ++, +++), 군 순서 위와 같다
GRADES = [(7, 1, 0, 0), (0, 1, 2, 5), (3, 2, 3, 0), (4, 1, 3, 0), (2, 3, 2, 1), (2, 2, 3, 1), (0, 2, 3, 3), (0, 3, 2, 3), (0, 2, 3, 3), (0, 2, 2, 4)]
LEVEL = {0: 0, 1: 1, 2: 2, 3: 1, 4: 2}  # 0 = P≥0.05, 1 = 0.01≤P<0.05, 2 = P<0.01


def dec(s):
    return len(s.split('.')[1]) if '.' in s else 0


def level(p):
    return 2 if p < 0.01 else 1 if p < 0.05 else 0


def tp(m1, s1, m2, s2, n, welch=False):
    r = stats.ttest_ind_from_stats(m1, s1, n, m2, s2, n, equal_var=not welch)
    return r.pvalue


def mismatches(rows, n, rng=None, welch=False):
    """rows: (mean, sd, sup) 10개. 모형 대 정상(별표 1·2), 나머지 대 모형(별표 3·4)과 어긋나는 수."""
    m = np.array([float(r[0]) for r in rows])
    s = np.array([float(r[1]) for r in rows])
    if rng is not None:
        hm = np.array([0.5 * 10 ** -dec(r[0]) for r in rows])
        hs = np.array([0.5 * 10 ** -dec(r[1]) for r in rows])
        m = m + rng.uniform(-hm, hm)
        s = np.maximum(s + rng.uniform(-hs, hs), 1e-9)
    bad = 0
    for i in range(1, 10):
        ref = 0 if i == 1 else 1
        bad += level(tp(m[i], s[i], m[ref], s[ref], n, welch)) != LEVEL[rows[i][2]]
    return bad


def scores_feasible(mean_s, sd_s, n, ddof, vmax=12):
    """정수 점수 n 개(0..vmax)가 있어 mean·SD 가 인쇄 자리로 맞는지."""
    mean = float(mean_s)
    S = round(mean * n)
    if abs(S / n - mean) > 0.5 * 10 ** -dec(mean_s) + 1e-9:
        return None
    sd = float(sd_s)
    tol = 0.5 * 10 ** -dec(sd_s) + 1e-9
    reach = {(0, 0)}
    for _ in range(n):
        reach = {(a + v, b + v * v) for a, b in reach for v in range(vmax + 1) if a + v <= S}
    ok = [(a, b) for a, b in reach if a == S and n - ddof > 0 and abs(np.sqrt(max(b - S * S / n, 0) / (n - ddof)) - sd) <= tol]
    return bool(ok)


def categories(rows, n):
    """n 에서 별표와 t 검사가 어긋나는 비교를 셋으로 가른다. 별표 있는데 비유의(P≥0.05) / 별표 없는데 유의 / 수준만 다름(1↔2, 3↔4)."""
    star_ns, unstarred, lvl, detail = 0, 0, 0, []
    for i in range(1, 10):
        ref = 0 if i == 1 else 1
        p = tp(float(rows[i][0]), float(rows[i][1]), float(rows[ref][0]), float(rows[ref][1]), n)
        l, e = level(p), LEVEL[rows[i][2]]
        if e > 0 and l == 0:
            star_ns += 1
            detail.append((GROUPS[i], GROUPS[ref], rows[i][2], p))
        elif e == 0 and l > 0:
            unstarred += 1
        elif l != e:
            lvl += 1
    return star_ns, unstarred, lvl, detail


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(0)
    rows_out, details = [], []
    print('== (1) 별표 판정이 n 에 따라 몇 개 어긋나나 (Student t; 괄호는 mean·SD 를 반올림 폭 안에서 3000번 흔든 최소) ==')
    print(f'{"table":14s}' + ''.join(f' n={n:<9d}' for n in range(4, 13)))
    for key, rows in T.items():
        line = f'{key[0]+" "+key[1]:14s}'
        for n in range(4, 13):
            nom = mismatches(rows, n)
            mn = min(mismatches(rows, n, rng) for _ in range(3000))
            wn = mismatches(rows, n, welch=True)
            a, b, c, det = categories(rows, n)
            rows_out.append(dict(table=key[0], endpoint=key[1], n_tried=n, mismatch_student=nom, mismatch_min_rounding=mn, mismatch_welch=wn,
                                 comparisons=9, starred_but_P_ge_0_05=a, unstarred_but_P_lt_0_05=b, level_only_differs=c))
            if n == 8:
                details += [dict(table=key[0], endpoint=key[1], group=g, versus=r, printed_sup=sp, P_student_n8=f'{pp:.4f}') for g, r, sp, pp in det]
            line += f' {nom:2d}({mn:2d})    '
        print(line)
    tot = {n: sum(r['mismatch_student'] for r in rows_out if r['n_tried'] == n) for n in range(4, 13)}
    totmin = {n: sum(r['mismatch_min_rounding'] for r in rows_out if r['n_tried'] == n) for n in range(4, 13)}
    print('합계(81 비교):', tot)
    print('합계 최소(반올림 폭 안):', totmin)
    with (OUT / 'star_vs_n.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows_out[0]))
        w.writeheader()
        w.writerows(rows_out)
    with (OUT / 'starred_but_nonsignificant_n8.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(details[0]))
        w.writeheader()
        w.writerows(details)
    for n in range(4, 13):
        print(f'n={n}: 별표 있는데 P≥0.05 {sum(r["starred_but_P_ge_0_05"] for r in rows_out if r["n_tried"] == n)}, '
              f'별표 없는데 P<0.05 {sum(r["unstarred_but_P_lt_0_05"] for r in rows_out if r["n_tried"] == n)}, '
              f'수준만 다름 {sum(r["level_only_differs"] for r in rows_out if r["n_tried"] == n)}')
    print('\n== (2) 표 6-4 점수: 정수 점수 n 개가 인쇄 mean±SD 를 만드는 n ==')
    sc = T[('표6-4', '점수')]
    res = []
    for gi, (m, s, _) in enumerate(sc):
        feas = {}
        for ddof in (0, 1):
            feas[ddof] = [n for n in range(4, 17) if scores_feasible(m, s, n, ddof)]
        print(f'{GROUPS[gi]:8s} {m}±{s} 등급합 {sum(GRADES[gi])}  가능한 n (SD 분모 n): {feas[0]}  (분모 n−1): {feas[1]}')
        res.append(dict(group=GROUPS[gi], mean=m, sd=s, grade_counts=sum(GRADES[gi]), n_ok_ddof0=' '.join(map(str, feas[0])),
                        n_ok_ddof1=' '.join(map(str, feas[1]))))
    with (OUT / 'score_integer_check.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(res[0]))
        w.writeheader()
        w.writerows(res)
    print(OUT)


if __name__ == '__main__':
    main()
