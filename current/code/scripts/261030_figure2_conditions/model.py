"""Exact moments of the bounded example and the general output boundary."""
from pathlib import Path
import csv
import hashlib
import json
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/final/261030_figure2_conditions'
SOURCE = ROOT / 'results/final/261030_theory_conditions/figure_connections.csv'
SIGMA = np.diag([.01, .0025])
GRADIENTS = {'A': np.array([1., 0.]), 'low': np.array([.5, 1.]),
             'high': np.array([.5, 2.])}
MEANS = {'A': .4, 'low': .6, 'high': .6}


def boundary(kappa):
    return kappa * (2 - kappa)


def moments(key):
    g0, g = GRADIENTS['A'], GRADIENTS[key]
    d = g - g0
    v0 = float(g0 @ SIGMA @ g0)
    v1 = float(g @ SIGMA @ g)
    vd = float(d @ SIGMA @ d)
    cov = float(g0 @ SIGMA @ d)
    kappa = -cov / v0
    r = vd / v0 - kappa**2
    half_support = np.sqrt(3) * (abs(g[0]) * .1 + abs(g[1]) * .05)
    return dict(case=key, mean=MEANS[key], variance=v1,
                delta_mean=MEANS[key] - MEANS['A'], var_delta=vd,
                cov_base_delta=cov, kappa=kappa, residual_ratio=r,
                boundary=float(boundary(kappa)), variance_ratio=v1/v0,
                support_min=MEANS[key]-half_support,
                support_max=MEANS[key]+half_support,
                normalized_sd=np.sqrt(v1/v0), g1=g[0], g2=g[1])


def read_original():
    with SOURCE.open() as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        v0, v1, vd, cov, k, r = [float(row[x]) for x in
            ['v0', 'v1', 'var_delta', 'cov_base_delta', 'kappa', 'residual_ratio']]
        assert np.isclose(v1 - v0, vd + 2*cov, atol=1e-12)
        assert np.isclose(v1/v0, (1-k)**2+r, atol=1e-12)
    assert len(rows) == 11
    loss = next(row for row in rows if row['figure'] == '1'
                and row['case'] == 'mean_down_var_down')
    return rows, loss


def write_csv(name, rows):
    with (OUT/name).open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def prepare():
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT/'verification').mkdir(exist_ok=True)
    rows, loss = read_original()
    cases = [moments(key) for key in GRADIENTS]
    write_csv('cases.csv', cases)
    kappa = np.linspace(-.1, 2.1, 881)
    write_csv('boundary.csv', [dict(kappa=k, residual_boundary=boundary(k)) for k in kappa])
    angle = np.linspace(0, 2*np.pi, 721)
    contour = np.column_stack([.1*np.cos(angle), .05*np.sin(angle)])
    write_csv('covariance_contour.csv', [dict(xi1=x, xi2=y) for x,y in contour])
    return cases, loss, kappa, contour


def record_settings(style):
    sources = [SOURCE, ROOT/'obsidian/01_Paper/Theory_MeanVariance.md',
               ROOT/'code/scripts/_figstyle.py', *Path(__file__).parent.glob('*.py')]
    result = dict(hypothetical=True, covariance=SIGMA.tolist(), style=style,
                  width_mm=183, height_mm=145,
                  contour='xi.T @ inv(Sigma) @ xi = 1; not support, CI or fitted data ellipse',
                  arrows='output sensitivity wrt xi, common display multiplier .07',
                  intervals='centered response / SD0; plus/minus one SD, not CI',
                  original_source_rows=11,
                  hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in sources})
    (OUT/'settings.json').write_text(json.dumps(result, indent=2)+'\n')
