"""Train-only pair selection, then frozen-coefficient held-out evaluation."""
from itertools import combinations
from pathlib import Path
import importlib.util
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
PAIRS = list(combinations(range(7), 2))


def import_file(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


AUDIT_PATH = ROOT / 'code/scripts/261006_candidate_verification/model_audit.py'
fit = import_file('lianhua_existing_ridge', AUDIT_PATH).fit


def partitions(n, count, seed):
    """Unique unordered equal halves; label-only draws independent of x and y."""
    assert n == 40
    rng = np.random.Generator(np.random.PCG64(seed))
    seen, result = set(), []
    while len(result) < count:
        order = rng.permutation(n)
        left, right = tuple(sorted(order[:20])), tuple(sorted(order[20:]))
        left, right = sorted((left, right))
        if left in seen:
            continue
        seen.add(left)
        result.append((left, right))
    return result


def train_select(x, y, alpha):
    model = fit(x, y, alpha=alpha)
    covariance = np.cov(x, rowvar=False, ddof=1)
    beta = model['beta']
    terms = np.array([2 * beta[i] * beta[j] * covariance[i, j] for i, j in PAIRS])
    # argmin returns the first entry on an exact tie in the fixed pair order.
    smallest = int(np.argmin(terms))
    selected = smallest if terms[smallest] < 0 else None
    return model, covariance, terms, selected


def assess_split(x_train, y_train, x_test, y_test, alpha, fixed_pair):
    model, train_cov, train_terms, selected = train_select(x_train, y_train, alpha)
    beta = model['beta']
    test_cov = np.cov(x_test, rowvar=False, ddof=1)
    test_terms = np.array([2 * beta[i] * beta[j] * test_cov[i, j] for i, j in PAIRS])
    prediction = model['cy'][0] + (x_test - model['cx'][0]) @ beta
    residual = y_test - prediction
    baseline = np.full(len(y_test), np.mean(y_train))
    diagonal = float(np.sum(beta ** 2 * np.diag(test_cov)))
    predicted_var = float(np.var(prediction, ddof=1))
    observed_var = float(np.var(y_test, ddof=1))
    residual_var = float(np.var(residual, ddof=1))
    residual_cross = float(2 * np.cov(prediction, residual, ddof=1)[0, 1])
    np.testing.assert_allclose(diagonal + test_terms.sum(), predicted_var, rtol=1e-10, atol=1e-7)
    np.testing.assert_allclose(predicted_var + residual_var + residual_cross,
                               observed_var, rtol=1e-10, atol=1e-7)
    fixed = PAIRS.index(tuple(fixed_pair))

    def pair_values(k, prefix):
        if k is None:
            return {prefix + key: np.nan for key in
                    ['train_term', 'test_term', 'test_pair_ratio', 'test_rank']}
        i, j = PAIRS[k]
        denom = beta[i] ** 2 * test_cov[i, i] + beta[j] ** 2 * test_cov[j, j]
        ratio = 1 + test_terms[k] / denom if denom > 0 else np.nan
        return {prefix + 'train_term': float(train_terms[k]),
                prefix + 'test_term': float(test_terms[k]),
                prefix + 'test_pair_ratio': float(ratio),
                prefix + 'test_rank': int(1 + np.sum(test_terms < test_terms[k]))}

    metrics = dict(n_train=len(y_train), n_test=len(y_test),
                   selected_pair_index=selected if selected is not None else -1,
                   test_all_pair_sum=float(test_terms.sum()), test_diagonal_sum=diagonal,
                   test_predicted_variance=predicted_var, test_observed_variance=observed_var,
                   test_residual_variance=residual_var, test_prediction_residual_cross=residual_cross,
                   test_SSE=float(np.sum((y_test - prediction) ** 2)),
                   baseline_SSE=float(np.sum((y_test - baseline) ** 2)),
                   selected_is_original=selected == fixed,
                   fixed_train_rank=int(1 + np.sum(train_terms < train_terms[fixed])))
    metrics.update(pair_values(selected, 'selected_'))
    metrics.update(pair_values(fixed, 'fixed_'))
    return metrics, model, train_cov, test_cov, train_terms, test_terms, prediction, baseline


def evaluate(data, plan, split_list):
    features, response = plan['features'], plan['response']
    x, y = data[features].to_numpy(), data[response].to_numpy()
    labels = data.index.to_numpy()
    evaluations, pairs, coefs, predictions, assignments = [], [], [], [], []
    for partition_id, halves in enumerate(split_list):
        for orientation in [0, 1]:
            train0, test0 = map(np.asarray, (halves[orientation], halves[1 - orientation]))
            assignments.append(dict(partition_id=partition_id, orientation=orientation,
                                    train=labels[train0].tolist(), test=labels[test0].tolist()))
            for scenario in plan['scenarios']:
                train, test = train0, test0
                if scenario == 'remove_S40_same_partitions':
                    train, test = train[labels[train] != 'S40'], test[labels[test] != 'S40']
                result = assess_split(x[train], y[train], x[test], y[test],
                                      plan['model']['alpha'], plan['existing_candidate'])
                metrics, model, cov_train, cov_test, term_train, term_test, pred, baseline = result
                identity = dict(scenario=scenario, partition_id=partition_id, orientation=orientation)
                k = metrics['selected_pair_index']
                metrics['selected_pair'] = (' + '.join(features[i] for i in PAIRS[k])
                                            if k >= 0 else 'none')
                metrics['S40_in_test_original_partition'] = bool('S40' in labels[test0])
                evaluations.append({**identity, **metrics})
                for pair_index, (i, j) in enumerate(PAIRS):
                    pairs.append(dict(**identity, pair_index=pair_index,
                                      covariance_train=cov_train[i, j], covariance_test=cov_test[i, j],
                                      term_train=term_train[pair_index], term_test=term_test[pair_index]))
                for i, feature in enumerate(features):
                    coefs.append(dict(**identity, feature=feature, beta=model['beta'][i],
                                      training_mean=model['cx'][0, i]))
                for row, observed, predicted, base in zip(labels[test], y[test], pred, baseline):
                    predictions.append(dict(**identity, batch=row, observed=observed,
                                            prediction=predicted, baseline=base))
    return evaluations, pairs, coefs, predictions, assignments
