"""Validate proposed theory against derivatives, counterexamples and existing cases."""
from pathlib import Path
import csv
import hashlib
import importlib.util
import json
import sys
import numpy as np
from cascade import Cascade, finite_gradient

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/final/261030_theory_conditions'


def projection(dm, v0, v1, vd, cov):
    assert v0 > 0
    kappa = -cov / v0
    residual = vd - cov * cov / v0
    assert residual >= -1e-12
    assert np.isclose(v1 - v0, vd + 2 * cov, atol=1e-12)
    ratio = residual / v0
    budget = kappa * (2 - kappa)
    assert np.isclose(v1 / v0, (1 - kappa)**2 + ratio, atol=1e-12)
    return dict(delta_mean=float(dm), v0=float(v0), v1=float(v1),
                var_delta=float(vd), cov_base_delta=float(cov),
                margin=float(v0 - v1), kappa=float(kappa),
                residual_ratio=float(ratio), budget=float(budget),
                mean_maintained=int(dm >= 0), variance_reduced=int(v1 < v0))


def from_arrays(before, after, weight):
    before, after, weight = np.broadcast_arrays(before, after, weight)
    weight = weight / weight.sum()
    mean = lambda a: float(np.sum(weight * a))
    var = lambda a: mean((a - mean(a))**2)
    delta = after - before
    cov = mean((before - mean(before)) * (delta - mean(delta)))
    return projection(mean(delta), var(before), var(after), var(delta), cov)


def load_original(path, name):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def figure_one():
    rows = []
    for label, dm, rho in [('mean_up_var_down', .7, -.875),
                           ('mean_down_var_down', -.8, -.875),
                           ('mean_up_var_up', .7, .5)]:
        rows.append(dict(figure='1', case=label, response='F',
                         **projection(dm, 1., 2 + 2 * rho, 1., rho)))
    assert rows[0]['v1'] == .25 and rows[1]['mean_maintained'] == 0
    assert rows[2]['v1'] == 3.
    return rows


def figure_six():
    module = load_original('code/scripts/261028_three_herbal_models/model.py',
                           'figure2_original_three_models')
    x, eta, weight = module.quadrature(96)
    rows = []
    for case, strength in [(module.CASES[0], .8), (module.CASES[2], 1.)]:
        a0, b0 = module.components(case, 0, x, eta, strength=strength)
        a1, b1 = module.components(case, 1, x, eta, strength=strength)
        for response in ['input', 'F']:
            f0, f1 = a0 + b0, a1 + b1
            if response == 'F':
                f0, f1 = module.response(f0), module.response(f1)
            rows.append(dict(figure='6', case=case.key, response=response,
                             **from_arrays(f0, f1, weight)))
    extraction = rows[0]
    assert np.isclose(extraction['v1'] / extraction['v0'], 13 / 45,
                      atol=1e-12)
    return rows


def figure_seven():
    source = ROOT / 'results/final/261029_multilayer_candidates/q_curves.csv'
    rows = []
    with source.open() as handle:
        for row in csv.DictReader(handle):
            if (row['seed'] != '261029' or row['candidate'] != 'regulator'
                    or row['response'] not in ['input', 'K3']
                    or float(row['q']) not in [.05, .28]):
                continue
            values = [float(row[k]) for k in
                      ['delta_mean', 'var_a', 'var', 'var_delta', 'cov_a_delta']]
            rows.append(dict(figure='7', case='regulator_q_' + row['q'],
                             response=row['response'], **projection(*values)))
    assert len(rows) == 4
    assert sum(r['variance_reduced'] for r in rows) == 1
    return rows


def cascade_check():
    rng = np.random.default_rng(20261030)
    cascade = Cascade(rng.normal(size=(2, 3)), rng.normal(size=(3, 2)),
                      rng.normal(size=2))
    h = np.array([.7, -.4])
    zeros = np.zeros(cascade.noise_size)
    q, g, stack, injection, df = cascade.derivatives(h)
    qfd = finite_gradient(lambda e: cascade.forward(h, e), zeros)
    gfd = finite_gradient(lambda a: cascade.forward(a, zeros), h)
    assert np.max(np.abs(q - qfd)) < 1e-8
    assert np.max(np.abs(g - gfd)) < 1e-8
    assert np.allclose(q, df * injection[-1], atol=1e-14)
    assert np.allclose(stack.T @ q, 3 * g, atol=1e-14)
    factor = rng.normal(size=(len(q), len(q)))
    covariance = .01 * factor @ factor.T
    propagated = injection @ covariance @ injection.T
    forward = float(q @ covariance @ q)
    assert np.isclose(forward, df**2 * propagated[-1, -1], atol=1e-14)
    failed_reduction = float(g @ stack.T @ covariance @ stack @ g)
    assert not np.isclose(forward, failed_reduction, rtol=.01, atol=0)
    return dict(noise_gradient_max_error=float(np.max(abs(q - qfd))),
                dose_gradient_max_error=float(np.max(abs(g - gfd))),
                noise_dimension=len(q), dose_dimension=len(g),
                forward_variance=forward, draft_transpose_value=failed_reduction,
                preactivation_covariance_forward_agrees=True,
                stacked_total_noise_gradients_count_dose_path_three_times=True)


def counterexamples():
    # Mean maintained and variance reduced with nonzero sensitivity/new noise,
    # no nonlinear saturation, and the full output support inside [0,1].
    v0, delta, kappa, tau = .01, .20, .5, .05
    bounded = projection(delta, v0, (1 - kappa)**2 * v0 + tau**2,
                         kappa**2 * v0 + tau**2, -kappa * v0)
    assert np.isclose(bounded['v1'] / v0, .5)
    support0 = [.4 - .1 * np.sqrt(3), .4 + .1 * np.sqrt(3)]
    support1 = [.60 - .1 * np.sqrt(3), .60 + .1 * np.sqrt(3)]
    assert min(support0 + support1) > 0 and max(support0 + support1) < 1
    b_limit = 2 * kappa * v0 / (kappa**2 * v0 + tau**2)
    assert np.isclose(b_limit, 2.)
    assert delta - .1 * np.sqrt(3) > 0  # Added response is nonnegative everywhere.
    assert .4 + delta * b_limit + .1 * np.sqrt(3) < 1
    # Existing-block change can reduce variance even with no negative cross term.
    changed = dict(old_block_change=.4**2 - 1., new_variance=.1**2, cross=0.)
    changed['delta_variance'] = sum(changed.values())
    assert np.isclose(changed['delta_variance'], -.83)
    # State dependence does not forbid the frozen special case: affine A+B.
    frozen = dict(old_block_change=0., new_variance=1., cross=-1.75)
    frozen['delta_variance'] = sum(frozen.values())
    assert frozen['delta_variance'] == -.75
    # J.T J=I is not sufficient to preserve every output/noise direction.
    j = np.array([[1.], [0.]])
    q = np.array([1., 1.])
    g = j.T @ q
    assert np.array_equal(j.T @ j, np.eye(1))
    true = float(q @ q)
    transpose = float(g @ j.T @ j @ g)
    assert true == 2. and transpose == 1.
    # Zero dose gradient cannot represent a downstream output variance by any
    # finite dose covariance: F=.5+epsilon_f, epsilon_f uniform [-.1,.1].
    return dict(bounded_non_saturating=bounded, bounded_support_before=support0,
                bounded_support_after=support1, add_on_interval_upper=b_limit,
                added_response_support_min=float(delta - .1 * np.sqrt(3)),
                existing_block_change=changed,
                frozen_case_is_possible=frozen,
                isometric_columns_do_not_suffice=dict(true=true, reduced=transpose),
                zero_dose_gradient_positive_variance=1 / 300)


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = figure_one() + figure_six() + figure_seven()
    with (OUT / 'figure_connections.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    sources = [*Path(__file__).parent.glob('*.py'),
               ROOT / 'code/scripts/261028_three_herbal_models/model.py',
               ROOT / 'code/scripts/261030_figure1_bothmarkers/define.md',
               ROOT / 'results/final/261029_multilayer_candidates/q_curves.csv',
               ROOT / 'code/scripts/260910c_pullback_audit/run_pullback_audit.py']
    result = dict(cascade=cascade_check(), counterexamples=counterexamples(),
                  figure_rows=len(rows), all_exact_variance_identities_checked=True,
                  figure6_original_functions_quadrature_order=96,
                  source_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                                 for p in sources})
    (OUT / 'verification.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k:result[k] for k in ['cascade', 'figure_rows']}, indent=2))


if __name__ == '__main__':
    run()
