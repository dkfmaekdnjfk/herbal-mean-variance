"""황기+갈근 실험(刘烨 2014·刘倩 2017 학위논문)의 표 n 을 원문이 인쇄한 요인 분산분석 P 에서 거꾸로 확인한다.

두 논문 모두 황기(A)·갈근(B) 2×2 요인 분산분석 P(주효과 A, B, 상호작용 A×B)를 소수 셋째 자리까지 싣는다.
네 군은 황기갈근탕(A1B1), 황기(A1B0), 갈근(A0B1), 모형(A0B0)이고(刘烨 2.7절, 「除正常组、阳性对照组外，其余各组按2×2析因设计」),
군별 mean±SD 와 군당 n 을 넣으면 같은 P 가 다시 계산된다. P 는 n 에 따라 달라지므로 「원문 P 를 재현하는 n」이 실제 분석의 군당 값 개수다.

가정: ± 뒤 값은 SD(통계 절 「x̄±s」), 네 군만으로 한 2×2 분산분석(셀 평균 대비, 불균형이면 Type III 와 같은 식).
반올림: 평균·SD 를 인쇄 자리의 ±반 단위 안에서 고르게 흔들어(4,000번) 원문 P 를 셋째 자리까지 맞히는 비율을 센다.
인쇄된 P 가 일부(예: A×B 만)면 그것만 맞힌다.
금작근 표 5(n 7 인쇄)·표 9(n=4 인쇄)는 인쇄된 n 에서만 재현되어 방법이 작동함을 보였다(check_nie_n_from_p.py).

표 8·9(刘烨, n=3)는 P 숫자가 없고 별표(▲ 모형 대비, △ 중약 대조 대비; LSD 법, 刘烨 2.7절)뿐이다. 별표 판정만 6개 군 평균·SD 에서
LSD 로 다시 계산해(풀링 MSE, df = 6(n−1)) n=3 과 모순이 없는지 본다.

실행: /tmp/cui_figure_overview_env/bin/python -I code/scripts/261111_cnki_fig6/check_liu2014_2017_n_from_p.py
"""
import csv
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/runs/2611/261111_cnki_fig6/n_check/liu2014_2017'

# 군 순서 A1B1(황기갈근탕) A1B0(황기) A0B1(갈근) A0B0(모형). 값은 원문 표(mean, SD 인쇄 문자열), P 는 바로 뒤 P 표 또는 표 아래 문장.
# 출처 열: LY = 刘烨 2014 (PDF 쪽), LQ = 刘倩 2017 (PDF 쪽). n_print 는 표 제목이 인쇄한 n.
TABLES = {
    'LY 표1 혈당 30d (P: LY 19쪽 본문, LQ 표4)': ([('16.16', '4.25'), ('21.84', '4.63'), ('16.97', '7.04'), ('28.38', '2.46')], {'AB': 0.058}, 11),
    'LY 표2 CHO (P: 표3)': ([('1.19', '0.21'), ('1.25', '0.26'), ('1.21', '0.21'), ('1.55', '0.08')], {'A': 0.030, 'B': 0.009, 'AB': 0.064}, 11),
    'LY 표2 TG (P: 표3)': ([('0.55', '0.33'), ('0.58', '0.21'), ('0.57', '0.23'), ('1.09', '0.14')], {'A': 0.004, 'B': 0.003, 'AB': 0.006}, 11),
    'LY 표4 ADPN (P: 표5)': ([('8.19', '2.22'), ('8.30', '2.24'), ('7.82', '1.79'), ('7.11', '1.92')], {'A': 0.217, 'B': 0.631, 'AB': 0.514}, 11),
    'LY 표4 GLUT4 (P: 표5)': ([('9.05', '0.51'), ('8.82', '0.33'), ('6.29', '0.24'), ('6.14', '0.22')], {'A': 0.000, 'B': 0.082, 'AB': 0.681}, 11),
    'LY 표4 INS (P: 표5; LQ 표6 은 AB 0.642)': ([('9.61', '0.85'), ('9.30', '0.81'), ('7.93', '0.84'), ('7.37', '1.02')], {'A': 0.000, 'B': 0.112, 'AB': 0.624}, 11),
    'LY 표4 LEP (P: 표5)': ([('8.74', '0.14'), ('8.50', '0.10'), ('7.13', '0.18'), ('6.41', '0.08')], {'A': 0.000, 'B': 0.000, 'AB': 0.000}, 11),
    'LY 표6 IL-12 (P: 표7)': ([('6.67', '0.79'), ('6.42', '0.93'), ('7.26', '1.23'), ('8.71', '1.79')], {'A': 0.001, 'B': 0.147, 'AB': 0.022}, 11),
    'LY 표6 IL-15 (P: 표7)': ([('11.83', '0.57'), ('12.13', '0.94'), ('13.39', '0.74'), ('15.14', '0.36')], {'A': 0.000, 'B': 0.000, 'AB': 0.001}, 11),
    'LQ 표6 InsR': ([('32.10', '2.83'), ('33.85', '1.56'), ('25.47', '1.45'), ('20.65', '1.04')], {'AB': 0.000}, 11),
    'LQ 표6 TNF-α': ([('48.31', '3.19'), ('43.97', '1.76'), ('50.92', '1.77'), ('73.70', '2.14')], {'AB': 0.000}, 11),
    'LQ 표6 Ins (AB 0.642)': ([('9.61', '0.85'), ('9.30', '0.81'), ('7.93', '0.84'), ('7.37', '1.02')], {'AB': 0.642}, 11),
    'LQ 표7 AdipoR1': ([('0.597', '0.076'), ('0.540', '0.095'), ('0.490', '0.161'), ('0.147', '0.098')], {'AB': 0.058}, 11),
    'LQ 표7 AMPK': ([('0.647', '0.100'), ('0.670', '0.160'), ('0.573', '0.168'), ('0.340', '0.120')], {'AB': 0.061}, 11),
    'LQ 표7 GLUT-4': ([('0.737', '0.025'), ('0.570', '0.060'), ('0.660', '0.138'), ('0.267', '0.134')], {'AB': 0.091}, 11),
    'LQ 표8 p38 MAPK': ([('1.783', '0.195'), ('1.856', '0.191'), ('2.766', '0.037'), ('3.133', '0.205')], {'AB': 0.178}, 11),
    'LQ 표8 PPARα': ([('0.760', '0.209'), ('0.927', '0.118'), ('0.620', '0.096'), ('0.210', '0.105')], {'AB': 0.007}, 11),
}
CON = {'A': np.array([1, 1, -1, -1.]), 'B': np.array([1, -1, 1, -1.]), 'AB': np.array([1, -1, -1, 1.])}


def pvals(m, s, ns):
    df = ns.sum() - 4
    mse = ((ns - 1) * s ** 2).sum() / df
    return {k: stats.f.sf((c @ m) ** 2 / (c ** 2 / ns).sum() / mse, 1, df) for k, c in CON.items()}


def decimals(t):
    return len(t.split('.')[1]) if '.' in t else 0


def main():
    rng = np.random.default_rng(0)
    rows = []
    for name, (cells, printed, n_print) in TABLES.items():
        m0 = np.array([float(c[0]) for c in cells])
        s0 = np.array([float(c[1]) for c in cells])
        hm = np.array([0.5 * 10 ** -decimals(c[0]) for c in cells])
        hs = np.array([0.5 * 10 ** -decimals(c[1]) for c in cells])
        for n in range(3, 16):
            ns = np.full(4, float(n))
            exact = pvals(m0, s0, ns)
            hit = 0
            for _ in range(4000):
                p = pvals(m0 + rng.uniform(-hm, hm, 4), s0 + rng.uniform(-hs, hs, 4), ns)
                hit += all(round(p[k], 3) == v for k, v in printed.items())
            rows.append(dict(table=name, n_printed=n_print, n_tried=n, P_A=f"{exact['A']:.3f}", P_B=f"{exact['B']:.3f}",
                             P_AxB=f"{exact['AB']:.3f}", printed=' '.join(f'{k} {v:.3f}' for k, v in printed.items()),
                             share_reproducing_printed=f'{hit / 4000:.4f}'))
        ok = [r['n_tried'] for r in rows if r['table'] == name and float(r['share_reproducing_printed']) > 0]
        print(f'{name:46s} printed n {n_print:2d} → n reproducing printed P: {ok}')
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / 'n_from_anova_p.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    star_check()
    print(OUT)


# 표 8·9(n=3): 6개 군 순서 정상, 모형, 중약 대조, 황기, 갈근, 황기갈근탕. 별표 ▲(모형 대비) △(중약 대조 대비)의 개수(0, 1, 2)
STAR = {
    '표8 AdipoR2 mRNA': ([('0.98', '0.14'), ('0.50', '0.08'), ('0.48', '0.15'), ('0.55', '0.19'), ('0.73', '0.10'), ('0.84', '0.11')],
                          {0: (2, None), 3: (0, 0), 4: (0, 1), 5: (2, 2)}),
    '표8 PPARα mRNA': ([('0.96', '0.19'), ('0.56', '0.06'), ('0.72', '0.17'), ('0.95', '0.19'), ('0.94', '0.15'), ('0.95', '0.17')],
                        {0: (2, None), 3: (1, 0), 4: (1, 0), 5: (1, 0)}),
    '표9 AdipoR2 단백': ([('0.77', '0.04'), ('0.58', '0.04'), ('0.59', '0.06'), ('0.67', '0.05'), ('0.78', '0.04'), ('0.72', '0.03')],
                          {0: (2, None), 3: (1, 0), 4: (2, 1), 5: (2, 1)}),
    '표9 PPARα 단백': ([('0.89', '0.05'), ('0.72', '0.04'), ('0.78', '0.05'), ('0.83', '0.04'), ('0.84', '0.03'), ('0.85', '0.07')],
                        {0: (1, None), 3: (1, 0), 4: (2, 0), 5: (2, 0)}),
}
IDX = {0: '정상', 3: '황기', 4: '갈근', 5: '황기갈근탕'}


def star_check():
    """LSD(풀링 MSE, df 6(n−1))로 군 대 모형·중약 대조 P 를 구해 별표(▲ P<0.05, ▲▲ P<0.01)와 맞는지 센다."""
    rows = []
    for name, (cells, stars) in STAR.items():
        m = np.array([float(c[0]) for c in cells])
        s = np.array([float(c[1]) for c in cells])
        for n in (3, 4, 6, 11):
            df = 6 * (n - 1)
            mse = (s ** 2).mean()

            def p(i, j):
                return 2 * stats.t.sf(abs(m[i] - m[j]) / np.sqrt(mse * 2 / n), df)

            bad = []
            for g, (vm, vc) in stars.items():
                for ref, want in ((1, vm), (2, vc)):
                    if want is None:
                        continue
                    pv = p(g, ref)
                    got = 2 if pv < 0.01 else 1 if pv < 0.05 else 0
                    if name.startswith('표9') and ref == 2:
                        got = min(got, 1)  # 표 9 주석은 △(P<0.05) 한 단계만 정의
                    if got != want:
                        bad.append(f'{IDX[g]} 대 {"모형" if ref == 1 else "중약 대조"}: 인쇄 {want}개, 계산 P {pv:.4f}')
            rows.append((name, n, 'all match' if not bad else '; '.join(bad)))
            print(f'{name:18s} n={n:2d}: {rows[-1][2]}')
    # n 과 무관한 점검: 같은 n 이면 LSD 의 분모가 모든 쌍에서 같아서, 모형과의 차이가 클수록 P 가 작거나 같아야 한다.
    cells, stars = STAR['표9 PPARα 단백']
    d = {IDX[g]: round(float(cells[g][0]) - float(cells[1][0]), 2) for g in stars}
    print('표9 PPARα 모형 대비 차이(mean)와 인쇄 별표:', {IDX[g]: (d[IDX[g]], '▲' * stars[g][0]) for g in stars})
    with (OUT / 'star_check_n3.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['table', 'n_per_group', 'star_vs_lsd'])
        w.writerows(rows)


if __name__ == '__main__':
    main()
