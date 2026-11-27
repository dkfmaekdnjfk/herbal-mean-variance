"""Read all stored cases; derive display ranges using the original affine model."""
import csv
import hashlib
import importlib.util
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / 'results/final/261030_figure2_conditions/cases.csv'
OLD_MODEL = ROOT / 'code/scripts/261030_figure2_conditions/model.py'
OUT = ROOT / 'results/final/261112_figure2_three_panels'


def load():
    spec = importlib.util.spec_from_file_location('original_figure2_model', OLD_MODEL)
    original = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(original)
    with SOURCE.open() as stream:
        rows = list(csv.DictReader(stream))
    assert [r['case'] for r in rows] == ['A', 'low', 'high']
    cases = {}
    for row in rows:
        key = row['case']
        exact = original.moments(key)
        for name, value in row.items():
            if name != 'case':
                assert np.isclose(float(value), exact[name], atol=1e-14), (key, name)
        cases[key] = exact
    sd_input = np.sqrt(np.diag(original.SIGMA))
    xi1 = np.linspace(-np.sqrt(3)*sd_input[0], np.sqrt(3)*sd_input[0], 401)
    f0 = original.MEANS['A'] + original.GRADIENTS['A'][0]*xi1
    ranges = []
    components = []
    for key in ['low', 'high']:
        diff = original.GRADIENTS[key]-original.GRADIENTS['A']
        center = cases[key]['delta_mean'] + diff[0]*xi1
        half = abs(diff[1])*sd_input[1]*np.sqrt(3)
        ranges.extend(dict(case=key, f0=float(x), mean_delta=float(y),
                           lower=float(y-half), upper=float(y+half))
                      for x, y in zip(f0, center))
        c = cases[key]; base = cases['A']['variance']
        terms = [c['var_delta']/base, 2*c['cov_base_delta']/base,
                 (c['variance']-base)/base]
        assert np.isclose(terms[0]+terms[1], terms[2])
        components.append(dict(case=key, added_change_variance=terms[0],
                               covariance_term=terms[1], variance_change=terms[2]))
    return cases, ranges, components


def write_table(path, rows):
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)


def export(cases, ranges, components):
    OUT.mkdir(parents=True, exist_ok=True)
    write_table(OUT/'cases.csv', list(cases.values()))
    write_table(OUT/'conditional_ranges.csv', ranges)
    write_table(OUT/'variance_components.csv', components)
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in [SOURCE, OLD_MODEL]}
