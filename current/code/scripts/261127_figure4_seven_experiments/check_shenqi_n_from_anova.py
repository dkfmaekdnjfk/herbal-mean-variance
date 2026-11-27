"""Shenqi thesis (Li Shengzhi 2004): do the group sizes printed in Table 1 agree with the SAS output printed for
the 2x2 factorial analysis of femur BMD? (261127)

New file. The approach of 261111_cnki_fig6/check_nie_n_from_p.py is reused (printed means and SDs are moved
uniformly within half a unit of the last printed digit; the share of draws that reproduces the printed statistics is
counted for each candidate n). The statistics differ: the Nie thesis prints P values, this thesis prints the SAS
analysis of variance table (ft/cnki_LiShengzhi2004_Shenqiwan_thesis.txt:1805-1880, page images p-48, p-49).

Printed by SAS: observations 38; DF model 3, error 34, total 37; SS model 0.01970868, error 0.01894269,
total 0.03865137; X mean 0.234737; Root MSE 0.023604; A (Liuwei) SS 0.01458654, B (Guizhi-Fuzi) SS 0.00269334,
A*B SS 0.00242880.
Table 1 (p-43): model 0.210 +/- 0.021 (n 10), Liuwei 0.247 +/- 0.021 (10), Guizhi-Fuzi 0.216 +/- 0.024 (9),
Shenqi 0.267 +/- 0.029 (9). The four groups of the factorial are model, Liuwei, Guizhi-Fuzi and Shenqi.

Checked: (1) which allocations of 38 animals to the four groups reproduce the printed X mean, error SS and model
SS; (2) whether the printed A, B and A*B sums of squares follow from the Table 1 means.

Run: python3 code/scripts/261127_figure4_seven_experiments/check_shenqi_n_from_anova.py
"""
import csv
import itertools
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent / 'tables' / 'shenqi_n_from_anova.csv'
GROUPS = ['model', 'Liuwei', 'Guizhi-Fuzi', 'Shenqi']
MEAN = np.array([0.210, 0.247, 0.216, 0.267])
SD = np.array([0.021, 0.021, 0.024, 0.029])
N_PRINTED = (10, 10, 9, 9)
HALF = 0.0005
SAS = dict(n_total=38, grand_mean=0.234737, ss_error=0.01894269, ss_model=0.01970868,
           ss_A=0.01458654, ss_B=0.00269334, ss_AB=0.00242880)
A = np.array([0, 1, 0, 1])      # Liuwei given
B = np.array([0, 0, 1, 1])      # Guizhi-Fuzi given
DRAWS = 20000


def stats(m, s, n):
    grand = (n * m).sum() / n.sum()
    ss_error = ((n - 1) * s ** 2).sum()
    ss_model = (n * (m - grand) ** 2).sum()
    out = dict(grand_mean=grand, ss_error=ss_error, ss_model=ss_model)
    for name, f in (('A', A), ('B', B)):       # PROC ANOVA: sums of squares from the marginal means
        out['ss_' + name] = sum(n[f == v].sum() * ((n[f == v] * m[f == v]).sum() / n[f == v].sum() - grand) ** 2
                                for v in (0, 1))
    out['ss_AB'] = ss_model - out['ss_A'] - out['ss_B']
    c = {'A': 2 * A - 1, 'B': 2 * B - 1, 'AB': (2 * A - 1) * (2 * B - 1)}   # contrast (Type III) sums of squares
    for name, v in c.items():
        out['ss_' + name + '_contrast'] = (v @ m) ** 2 / (v ** 2 / n).sum()
    return out


def main():
    rng = np.random.default_rng(0)
    dm = rng.uniform(-HALF, HALF, (DRAWS, 4))
    ds = rng.uniform(-HALF, HALF, (DRAWS, 4))
    rows = []
    for n in itertools.product(range(7, 13), repeat=4):
        if sum(n) != SAS['n_total']:
            continue
        nn = np.array(n, float)
        hit = dict(mean=0, error=0, model=0, all3=0, A=0, B=0, AB=0)
        span = {k: [np.inf, -np.inf] for k in ('ss_A', 'ss_B', 'ss_AB', 'ss_A_contrast', 'ss_B_contrast', 'ss_AB_contrast')}
        for i in range(DRAWS):
            st = stats(MEAN + dm[i], SD + ds[i], nn)
            ok_mean = abs(st['grand_mean'] - SAS['grand_mean']) < 5e-7
            ok_error = abs(st['ss_error'] - SAS['ss_error']) < 5e-9
            ok_model = abs(st['ss_model'] - SAS['ss_model']) < 5e-9
            hit['mean'] += ok_mean; hit['error'] += ok_error; hit['model'] += ok_model
            for k, v in span.items():
                v[0], v[1] = min(v[0], st[k]), max(v[1], st[k])
        exact = stats(MEAN, SD, nn)
        row = dict(n_model=n[0], n_Liuwei=n[1], n_GuizhiFuzi=n[2], n_Shenqi=n[3], printed_n=int(n == N_PRINTED),
                   grand_mean=f"{exact['grand_mean']:.6f}", ss_error=f"{exact['ss_error']:.8f}", ss_model=f"{exact['ss_model']:.8f}")
        # reachability within rounding: is the printed value inside the range spanned by the draws?
        lo = stats(MEAN, SD - HALF, nn)['ss_error']; hi = stats(MEAN, SD + HALF, nn)['ss_error']
        row['error_ss_range'] = f'{lo:.6f}-{hi:.6f}'
        row['error_ss_printed_in_range'] = int(lo <= SAS['ss_error'] <= hi)
        gm = [(nn * (MEAN + d)).sum() / nn.sum() for d in (-HALF, HALF)]
        row['grand_mean_printed_in_range'] = int(gm[0] <= SAS['grand_mean'] <= gm[1])
        ms = [stats(MEAN + dm[i], SD, nn)['ss_model'] for i in range(2000)]
        row['model_ss_range_sampled'] = f'{min(ms):.6f}-{max(ms):.6f}'
        row['model_ss_printed_in_range'] = int(min(ms) <= SAS['ss_model'] <= max(ms))
        for k, v in span.items():
            row[k + '_range'] = f'{v[0]:.6f}-{v[1]:.6f}'
        rows.append(row)
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    ok = [r for r in rows if r['error_ss_printed_in_range'] and r['grand_mean_printed_in_range'] and r['model_ss_printed_in_range']]
    print(len(rows), 'allocations of 38;', len(ok), 'reach the printed X mean, error SS and model SS within rounding:')
    for r in ok:
        print('  ', (r['n_model'], r['n_Liuwei'], r['n_GuizhiFuzi'], r['n_Shenqi']), 'printed' if r['printed_n'] else '',
              'error SS', r['error_ss_range'], 'model SS', r['model_ss_range_sampled'])
    p = next(r for r in rows if r['printed_n'])
    print('printed n', N_PRINTED, {k: p[k] for k in p if k.endswith('_range') or k.endswith('in_range')})
    print('SAS printed A, B, A*B:', SAS['ss_A'], SAS['ss_B'], SAS['ss_AB'])
    print(OUT)


if __name__ == '__main__':
    main()
