"""Numerical replay using the original model functions; outputs go to reproduced/."""
from pathlib import Path
import importlib.util
import json
import runpy
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'code/scripts'
OUT = ROOT / 'reproduced'
OUT.mkdir(exist_ok=True)


def module(folder, file, name):
    path = SCRIPTS/folder/file
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def compare(frame, path):
    """Compare every row and column with saved numeric outputs (CSV rounding allowed)."""
    saved = pd.read_csv(path)
    frame = frame[saved.columns]
    assert frame.shape == saved.shape, (path.name, frame.shape, saved.shape)
    for col in saved.columns:
        if pd.api.types.is_numeric_dtype(saved[col]):
            np.testing.assert_allclose(frame[col].astype(float), saved[col].astype(float),
                                       rtol=1e-9, atol=1e-11, equal_nan=True, err_msg=str(path)+':'+col)
        else:
            assert frame[col].fillna('').astype(str).tolist() == saved[col].fillna('').astype(str).tolist(), (path, col)
    print('MATCH', path.name, len(frame), 'rows', flush=True)


def theory():
    m = module('261030_figure2_conditions', 'model.py', 'affine_model')
    rows = pd.read_csv(ROOT/'results/final/261030_figure2_conditions/cases.csv')
    for r in rows.to_dict('records'):
        result = m.moments(r['case'])
        for key, val in r.items():
            if key != 'case':
                np.testing.assert_allclose(val, result[key], atol=1e-13)
    print('MATCH Figure 2 affine cases:', len(rows))
    # The existing checker verifies the original input grid and 96-point quadrature.
    sys.path.insert(0, str(SCRIPTS/'261028_three_herbal_models'))
    runpy.run_path(str(SCRIPTS/'261029_case_figures/verify.py'), run_name='__main__')


def beta():
    m = module('261031_beta_ablation', 'run_beta_ablation.py', 'beta_runner')
    products = m.run_grid(m.SEED, m.POWER, m.Q, save_layers=True)
    names = ('moments', 'beta_contrasts', 'choice_intervals', 'choice_changes', 'layer_moments')
    for name, rows in zip(names, products):
        frame = pd.DataFrame(rows)
        compare(frame, ROOT/f'results/final/261031_beta_ablation/{name}.csv')
        frame.to_csv(OUT/f'beta_{name}.csv', index=False)


def sensitivity():
    m = module('261112_model_assumptions', 'run_analysis.py', 'assumptions_runner')
    rows = []
    for name in m.VARIANTS:
        x = m.points(name)
        base = m.model.evaluate(x, m.settings(name, .25, .05, 0), 'A')
        betas = (m.VARIANTS[name]['beta_max'],) if name.startswith('beta_') else m.BETAS
        for alpha in m.ALPHAS:
            for beta in betas:
                for q in m.Q:
                    cfg = m.settings(name, alpha, float(q), beta)
                    for result in m.calculate(x, cfg, base):
                        rows.append({'variant': name, 'alpha': alpha, 'q': q, 'beta_max': cfg.beta_max, **result})
        print('Computed', name, flush=True)
    frame = pd.DataFrame(rows)
    compare(frame, ROOT/'results/final/261112_model_assumptions/moments.csv')
    assert frame[['variant','alpha','q','beta_max']].drop_duplicates().shape[0] == 3762
    frame.to_csv(OUT/'sensitivity_moments.csv', index=False)


if __name__ == '__main__':
    {'theory': theory, 'beta': beta, 'sensitivity': sensitivity}[sys.argv[1]]()
