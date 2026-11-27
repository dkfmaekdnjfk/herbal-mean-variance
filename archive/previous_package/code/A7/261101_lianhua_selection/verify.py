"""Audit all saved split results without refitting the research analysis."""
import argparse
from datetime import datetime
from zoneinfo import ZoneInfo
import json
from pathlib import Path
import numpy as np
import pandas as pd
from selection import PAIRS, ROOT
from run_analysis import DEFAULT, sha

KEYS = ['scenario', 'partition_id', 'orientation']


def verify(output):
    plan = json.loads((output / 'analysis_plan.json').read_text())
    meta = json.loads((output / 'analysis_metadata.json').read_text())
    assert sha(output / 'analysis_plan.json') == meta['plan_sha256']
    assert sha(ROOT / plan['input']) == plan['input_sha256']
    for item in meta['output_files']:
        assert sha(output / item['path']) == item['sha256'], item['path']
    data = pd.read_csv(output / 'published_measurements.csv').set_index('sample_id')
    assignments = json.loads((output / 'partitions.json').read_text())
    splits = {(a['partition_id'], a['orientation']): a for a in assignments}
    ev = pd.read_csv(output / 'split_evaluations.csv')
    pairs = {k: g.sort_values('pair_index') for k, g in
             pd.read_csv(output / 'pair_terms.csv').groupby(KEYS, sort=False)}
    coefs = {k: g.set_index('feature').loc[plan['features']] for k, g in
             pd.read_csv(output / 'coefficients.csv').groupby(KEYS, sort=False)}
    predictions = {k: g.set_index('batch') for k, g in
                   pd.read_csv(output / 'predictions.csv').groupby(KEYS, sort=False)}
    counts = {role: {b: 0 for b in data.index} for role in ['train', 'test']}
    seen = set()
    for a in assignments:
        assert set(a['train']).isdisjoint(a['test'])
        assert set(a['train']) | set(a['test']) == set(data.index)
        assert len(a['train']) == len(a['test']) == 20
        if a['orientation'] == 0:
            canonical = tuple(sorted(a['train']))
            assert canonical not in seen
            seen.add(canonical)
        for role in counts:
            for b in a[role]:
                counts[role][b] += 1
    assert all(v == 1000 for d in counts.values() for v in d.values())
    max_error, independent_fits = 0., 0

    def close(a, b):
        nonlocal max_error
        np.testing.assert_allclose(a, b, rtol=2e-10, atol=1e-7, equal_nan=True)
        delta = np.asarray(a) - np.asarray(b)
        if np.isfinite(delta).any():
            max_error = max(max_error, float(np.nanmax(abs(delta))))

    for row in ev.to_dict('records'):
        key = tuple(row[k] for k in KEYS)
        a = splits[(row['partition_id'], row['orientation'])]
        train, test = list(a['train']), list(a['test'])
        if row['scenario'] == 'remove_S40_same_partitions':
            train, test = [b for b in train if b != 'S40'], [b for b in test if b != 'S40']
        xt, xv = (data.loc[ids, plan['features']].to_numpy() for ids in [train, test])
        yt, yv = (data.loc[ids, plan['response']].to_numpy() for ids in [train, test])
        beta = coefs[key].beta.to_numpy()
        cx = coefs[key].training_mean.to_numpy()
        close(cx, xt.mean(axis=0))
        cov_train, cov_test = np.cov(xt, rowvar=False, ddof=1), np.cov(xv, rowvar=False, ddof=1)
        train_terms = np.array([2*beta[i]*beta[j]*cov_train[i, j] for i, j in PAIRS])
        test_terms = np.array([2*beta[i]*beta[j]*cov_test[i, j] for i, j in PAIRS])
        close(pairs[key].term_train, train_terms)
        close(pairs[key].term_test, test_terms)
        close(pairs[key].covariance_train, [cov_train[i, j] for i, j in PAIRS])
        close(pairs[key].covariance_test, [cov_test[i, j] for i, j in PAIRS])
        selected = int(np.argmin(train_terms))
        selected = selected if train_terms[selected] < 0 else -1
        assert row['selected_pair_index'] == selected
        fixed = PAIRS.index(tuple(plan['existing_candidate']))
        for prefix, k in [('selected_', selected), ('fixed_', fixed)]:
            if k < 0:
                assert np.isnan(row[prefix+'test_term'])
                continue
            i, j = PAIRS[k]
            diag = beta[i]**2*cov_test[i, i] + beta[j]**2*cov_test[j, j]
            close(row[prefix+'test_term'], test_terms[k])
            close(row[prefix+'train_term'], train_terms[k])
            ratio = 1 + test_terms[k]/diag if diag > 0 else np.nan
            close(row[prefix+'test_pair_ratio'], ratio)
            if np.isfinite(ratio):
                assert -1e-10 <= ratio <= 2+1e-10
        pred = yt.mean() + (xv - cx) @ beta
        resid = yv - pred
        diagonal = float(np.sum(beta**2*np.diag(cov_test)))
        for col, value in [('test_diagonal_sum', diagonal), ('test_all_pair_sum', test_terms.sum()),
                           ('test_predicted_variance', np.var(pred, ddof=1)),
                           ('test_observed_variance', np.var(yv, ddof=1)),
                           ('test_residual_variance', np.var(resid, ddof=1)),
                           ('test_prediction_residual_cross', 2*np.cov(pred, resid, ddof=1)[0,1]),
                           ('test_SSE', np.sum((yv-pred)**2)),
                           ('baseline_SSE', np.sum((yv-yt.mean())**2))]:
            close(row[col], value)
        close(diagonal+test_terms.sum(), np.var(pred, ddof=1))
        close(predictions[key].loc[test, 'prediction'], pred)
        close(predictions[key].loc[test, 'observed'], yv)
        close(predictions[key].loc[test, 'baseline'], np.full(len(test), yt.mean()))
        assert row['n_train'] == len(train) and row['n_test'] == len(test)
        # Four predetermined implementation checks, not a rerun of all model fits.
        if (row['partition_id'], row['orientation']) in [(0, 0), (999, 1)]:
            z = (xt-xt.mean(0))/xt.std(0, ddof=1)
            direct = np.linalg.solve(z.T@z+np.eye(7), z.T@(yt-yt.mean()))/xt.std(0, ddof=1)
            close(beta, direct)
            independent_fits += 1
    result = dict(checked_at=datetime.now(ZoneInfo('Asia/Seoul')).isoformat(timespec='seconds'),
                   split_evaluations=len(ev), pair_rows=sum(len(g) for g in pairs.values()),
                   prediction_rows=sum(len(g) for g in predictions.values()),
                   unique_partitions=len(seen), balanced_appearances=1000,
                   independent_solver_checks=independent_fits, max_absolute_difference=max_error,
                   all_checks_passed=True, research_pipeline_rerun=False,
                   scope='saved values, all split selections/predictions/decompositions; four coefficient solver checks')
    (output / 'verification.json').write_text(json.dumps(result, ensure_ascii=False, indent=2))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=DEFAULT)
    print(json.dumps(verify(parser.parse_args().output.resolve()), ensure_ascii=False, indent=2))
