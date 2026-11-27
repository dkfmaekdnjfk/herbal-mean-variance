"""Audit manuscript values using the existing Figure 6 model, without redrawing."""
from pathlib import Path
import csv
import hashlib
import importlib.util
import json
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/final/261030_figure6_manuscript'
SOURCE = ROOT / 'results/final/261030_theory_conditions/figure_connections.csv'
MODEL = ROOT / 'code/scripts/261028_three_herbal_models/model.py'
PROTECTED = [MODEL, SOURCE, ROOT / 'code/scripts/261029_case_figures/plot_figures.py']
PROTECTED += [ROOT / f'results/final/261029_case_figures/figure6.{e}'
              for e in ('png', 'pdf', 'svg')]


def fingerprints():
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in PROTECTED}


def load_model():
    name = 'figure6_manuscript_original_model'
    spec = importlib.util.spec_from_file_location(name, MODEL)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def audit():
    hashes = fingerprints()
    module = load_model()
    with SOURCE.open() as handle:
        existing = list(csv.DictReader(handle))
    assert len(existing) == 11
    expected = {(r['case'], r['response']): r for r in existing if r['figure'] == '6'}
    assert len(expected) == 4
    x, eta, weight = module.quadrature(96)
    rows, old_changes, convergence = [], {}, []
    for case, strength in ((module.CASES[0], .8), (module.CASES[2], 1.)):
        h0, b0 = module.components(case, 0, x, eta, strength=strength)
        h1, b1 = module.components(case, 1, x, eta, strength=strength)
        z0, z1 = h0 + b0, h1 + b1
        assert np.min(z0) > 0 and np.min(z1) > 0 and np.min(b1) > 0
        old_changes[case.key] = module.moments(h1, weight)[1] - module.moments(h0, weight)[1]
        if case.key == 'extraction':
            assert np.array_equal(h0, h1)
        else:
            assert np.allclose((h1 - 1) * 2.4, h0 - 1, atol=1e-14)
        for label in ('input', 'F'):
            f0, f1 = (z0, z1) if label == 'input' else (module.response(z0), module.response(z1))
            m0, v0 = module.moments(f0, weight)
            m1, v1 = module.moments(f1, weight)
            delta = f1 - f0
            dm, vd = module.moments(delta, weight)
            covariance = float(np.sum(weight * (f0 - m0) * (delta - dm)))
            values = dict(delta_mean=dm, v0=v0, v1=v1,
                          var_delta=vd, cov_base_delta=covariance)
            source = expected[(case.key, label)]
            for key, value in values.items():
                assert np.isclose(value, float(source[key]), rtol=0, atol=1e-12), key
            assert abs((v1 - v0) - (vd + 2 * covariance)) < 1e-12
            rows.append(dict(case=case.key, response=label, mean_before=m0,
                             mean_after=m1, variance_before=v0, variance_after=v1,
                             variance_ratio=v1/v0, **values))
        for b in (0, 1):
            e48 = module.evaluate(case, b, strength=strength, n=48)
            e96 = module.evaluate(case, b, strength=strength, n=96)
            convergence.extend(abs(e48[k] - e96[k]) for k in e48)
    assert max(convergence) < 1e-12
    assert old_changes['extraction'] == 0
    assert np.isclose(old_changes['modulation'], -.06886574074074074)
    # Panel d's central curves cross although the overall mean rises.
    crossing = .12 / (.5 - .5/2.4)
    h0, _ = module.components(module.CASES[2], 0, crossing, 0.)
    h1, b1 = module.components(module.CASES[2], 1, crossing, 0.)
    assert np.isclose(h0, h1 + b1)
    assert hashes == fingerprints()
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / 'moments.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    report = dict(passed=True, source_rows_read=len(existing), figure6_rows_checked=len(rows),
                  quadrature_n=96, max_48_vs_96_difference=max(convergence),
                  old_block_change_input=old_changes, eta0_modulation_crossing_x=crossing,
                  original_files_unchanged=True, original_sha256=hashes)
    (OUT / 'verification.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({k:v for k,v in report.items() if k != 'original_sha256'}, ensure_ascii=False))
    for row in rows:
        print(row['case'], row['response'], row['mean_before'], row['mean_after'], row['variance_ratio'])


if __name__ == '__main__':
    audit()
