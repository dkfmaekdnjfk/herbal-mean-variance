"""금작근 실험(聂浩坤 2022 학위논문) 표의 n 을 요인 분산분석 P 값에서 거꾸로 확인한다.

원문 표 6·8·10·12 는 2×2 요인 분산분석(A = 금작근, B = 금작근 뺀 신소통락방; 군 A1B1, A1B0, A0B1, A0B0)의
P 값을 소수 셋째 자리까지 싣는다. 군별 평균·SD(표 5·7·9·11)와 군당 n 을 넣으면 같은 P 가 다시 계산되고,
P 는 n 에 따라 달라진다. 그래서 「원문 P 를 재현하는 n」이 실제 분석에 들어간 군당 값 개수다.

가정: ± 뒤 값은 SD(통계 절 「x̄±s」), 네 군만으로 한 2×2 분산분석(셀 평균 대비, 불균형이면 Type III 와 같은 식).
반올림: 평균·SD 를 인쇄 자리의 ±반 단위 안에서 고르게 흔들어(4,000번) 원문 P 를 셋째 자리까지 맞히는 비율을 센다.
검증: 표 5(n 7 인쇄)·표 9(n=4 인쇄)는 인쇄된 n 에서만 재현된다 → 방법이 맞게 작동한다.

실행: /tmp/cui_figure_overview_env/bin/python code/scripts/261111_cnki_fig6/check_nie_n_from_p.py
"""
import csv
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/runs/2611/261111_cnki_fig6/nie_n_explained/n_from_anova_p.csv'

# 군 순서 A1B1, A1B0, A0B1, A0B0. 값은 원문 표(PDF 38–41쪽), P 는 바로 뒤 main effect·interaction 표
TABLES = {
    'T5 Scr (P: T6)': ([(30.93, '3.2'), (38.47, '2.93'), (33.06, '3.65'), (38.58, '2.41')], 2, {'A': 0.345, 'B': 0.000, 'AB': 0.393}, 7),
    'T5 BUN (P: T6)': ([(14.24, '4.72'), (20.81, '3.28'), (18.19, '3.58'), (23.43, '6.23')], 2, {'A': 0.071, 'B': 0.002, 'AB': 0.704}, 7),
    'T7 CD68 (P: T8)': ([(0.091, '0.012'), (0.125, '0.013'), (0.111, '0.015'), (0.157, '0.029')], 3, {'A': 0.000, 'B': 0.000, 'AB': 0.321}, 10),
    'T7 iNOS (P: T8)': ([(0.125, '0.011'), (0.175, '0.017'), (0.164, '0.014'), (0.207, '0.029')], 3, {'A': 0.000, 'B': 0.000, 'AB': 0.563}, 10),
    'T9 p-p38/p38 (P: T10)': ([(0.499, '0.020'), (0.706, '0.081'), (0.661, '0.038'), (0.757, '0.044')], 3, {'A': 0.001, 'B': 0.000, 'AB': 0.051}, 4),
    'T9 TGF-b1 (P: T10)': ([(0.613, '0.062'), (0.827, '0.051'), (0.726, '0.032'), (0.920, '0.037')], 3, {'A': 0.001, 'B': 0.000, 'AB': 0.679}, 4),
    'T9 OPN (P: T10)': ([(0.483, '0.033'), (0.651, '0.017'), (0.612, '0.032'), (0.722, '0.062')], 3, {'A': 0.000, 'B': 0.000, 'AB': 0.170}, 4),
    'T11 OPN mRNA (P: T12)': ([(1.27, '0.16'), (1.58, '0.19'), (1.48, '0.14'), (2.25, '0.21')], 2, {'A': 0.000, 'B': 0.000, 'AB': 0.002}, 8),
    'T11 TGF-b1 mRNA (P: T12)': ([(1.45, '0.27'), (2.03, '0.27'), (1.86, '0.20'), (2.20, '0.23')], 2, {'A': 0.004, 'B': 0.000, 'AB': 0.224}, 8),
}
CON = {'A': np.array([1, 1, -1, -1.]), 'B': np.array([1, -1, 1, -1.]), 'AB': np.array([1, -1, -1, 1.])}


def pvals(m, s, ns):
    df = ns.sum() - 4
    mse = ((ns - 1) * s ** 2).sum() / df
    return {k: stats.f.sf((c @ m) ** 2 / (c ** 2 / ns).sum() / mse, 1, df) for k, c in CON.items()}


def main():
    rng = np.random.default_rng(0)
    rows = []
    for name, (cells, mdec, printed, n_print) in TABLES.items():
        m0 = np.array([c[0] for c in cells])
        s0 = np.array([float(c[1]) for c in cells])
        hm = 0.5 * 10 ** -mdec
        hs = np.array([0.5 * 10 ** -len(c[1].split('.')[1]) for c in cells])
        for n in range(3, 13):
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
        print(f'{name:26s} printed n {n_print:2d} → n reproducing printed P: {ok}')
    # 모델군만 다른 n 이었다면(12 − 3 = 9) 표 5 Scr 의 P 가 달라지는지
    m0 = np.array([30.93, 38.47, 33.06, 38.58]); s0 = np.array([3.2, 2.93, 3.65, 2.41])
    for ns in ([7, 7, 7, 7], [7, 7, 7, 9]):
        p = pvals(m0, s0, np.array(ns, float))
        print('T5 Scr cell n', ns, {k: round(v, 3) for k, v in p.items()}, '(printed A 0.345, AxB 0.393)')
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(OUT)


if __name__ == '__main__':
    main()
