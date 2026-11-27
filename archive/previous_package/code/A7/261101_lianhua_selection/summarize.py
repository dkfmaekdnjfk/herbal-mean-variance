"""Descriptive summaries of dependent split evaluations; no inferential intervals."""
import json
import numpy as np
import pandas as pd


def distribution(values):
    z = pd.Series(values).dropna().to_numpy(dtype=float)
    if not len(z):
        return dict(n=0, q025=None, median=None, q975=None)
    q = np.quantile(z, [.025, .5, .975])
    return dict(n=int(len(z)), q025=float(q[0]), median=float(q[1]), q975=float(q[2]))


def describe(q):
    selected = q[q.selected_pair_index >= 0]
    return dict(evaluations=len(q), no_candidate=int(len(q) - len(selected)),
                original_selected_count=int(q.selected_is_original.sum()),
                selected_negative_test_count=int((selected.selected_test_term < 0).sum()),
                fixed_negative_train_count=int((q.fixed_train_term < 0).sum()),
                fixed_negative_test_count=int((q.fixed_test_term < 0).sum()),
                all_pairs_negative_test_count=int((q.test_all_pair_sum < 0).sum()),
                prediction_better_than_mean_count=int((q.test_SSE < q.baseline_SSE).sum()),
                selected_train_term=distribution(selected.selected_train_term),
                selected_test_term=distribution(selected.selected_test_term),
                selected_test_pair_ratio=distribution(selected.selected_test_pair_ratio),
                selected_test_rank=distribution(selected.selected_test_rank),
                fixed_test_term=distribution(q.fixed_test_term),
                fixed_test_pair_ratio=distribution(q.fixed_test_pair_ratio),
                all_pair_sum=distribution(q.test_all_pair_sum),
                predicted_variance=distribution(q.test_predicted_variance),
                observed_variance=distribution(q.test_observed_variance),
                prediction_Q2_vs_mean=float(1 - q.test_SSE.sum() / q.baseline_SSE.sum()),
                prediction_RMSE=float(np.sqrt(q.test_SSE.sum() / q.n_test.sum())))


def build(output, features, pair_list):
    evaluations = pd.read_csv(output / 'split_evaluations.csv')
    candidates = []
    summaries = {}
    for scenario, q in evaluations.groupby('scenario', sort=False):
        summaries[scenario] = describe(q)
        summaries[scenario]['S40_strata'] = {
            str(bool(flag)): describe(g) for flag, g in
            q.groupby('S40_in_test_original_partition', sort=False)}
        for k, (i, j) in enumerate(pair_list):
            g = q[q.selected_pair_index == k]
            row = dict(scenario=scenario, pair_index=k, feature_i=features[i], feature_j=features[j],
                       selected_count=len(g), selected_fraction=len(g)/len(q),
                       negative_test_count=int((g.selected_test_term < 0).sum()),
                       negative_test_fraction=float((g.selected_test_term < 0).mean()) if len(g) else np.nan)
            row.update({'test_term_' + key: value for key, value in
                        distribution(g.selected_test_term).items() if key != 'n'})
            row.update({'test_pair_ratio_' + key: value for key, value in
                        distribution(g.selected_test_pair_ratio).items() if key != 'n'})
            candidates.append(row)
    full = evaluations[evaluations.scenario == 'all_40']
    removed = evaluations[evaluations.scenario == 'remove_S40_same_partitions']
    paired = full.merge(removed, on=['partition_id', 'orientation'], suffixes=('_full', '_removed'),
                        validate='one_to_one')
    summaries['paired_S40_change'] = dict(
        evaluations=len(paired),
        selected_pair_changed_count=int((paired.selected_pair_index_full != paired.selected_pair_index_removed).sum()),
        selected_term_difference=distribution(paired.selected_test_term_removed - paired.selected_test_term_full),
        fixed_term_difference=distribution(paired.fixed_test_term_removed - paired.fixed_test_term_full))
    (output / 'summary.json').write_text(json.dumps(summaries, ensure_ascii=False, indent=2) + '\n')
    pd.DataFrame(candidates).to_csv(output / 'candidate_summary.csv', index=False)
    return summaries
