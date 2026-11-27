"""Compare saved pair contributions on identical splits; never refit a model."""
from pathlib import Path
from itertools import combinations
import hashlib
import importlib.util
import json
from datetime import datetime
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
SOURCE = ROOT / 'results/final/261101_lianhua_selection'
OUT = ROOT / 'results/final/261112_lianhua_candidate_comparison'
KEY = ['partition_id', 'orientation']
ALL_KEY = ['scenario', *KEY]
FOCUS = (13, 7, 10)

spec = importlib.util.spec_from_file_location(
    'saved_lianhua_summary', ROOT / 'code/scripts/261101_lianhua_selection/summarize.py')
original = importlib.util.module_from_spec(spec)
spec.loader.exec_module(original)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def summarize(group):
    train = group.term_train.to_numpy()
    test = group.term_test.to_numpy()
    row = {'evaluations': len(group), 'train_negative': int((train < 0).sum()),
           'test_negative': int((test < 0).sum()), 'test_zero': int((test == 0).sum()),
           'test_positive': int((test > 0).sum()),
           'train_negative_test_negative': int(((train < 0) & (test < 0)).sum()),
           'train_negative_test_nonnegative': int(((train < 0) & (test >= 0)).sum()),
           'test_negative_fraction': float((test < 0).mean())}
    for col in ['term_train', 'term_test', 'normalized_test_term']:
        row.update({f'{col}_{k}': v for k, v in original.distribution(group[col]).items()
                    if k != 'n'})
    return row


def main():
    if OUT.exists():
        raise FileExistsError(f'Preserve existing output: {OUT}')
    paths = [SOURCE / name for name in [
        'pair_terms.csv', 'split_evaluations.csv', 'pair_definitions.csv',
        'candidate_summary.csv', 'analysis_plan.json', 'analysis_metadata.json',
        'partitions.json', 'verification.json', 'source_record.json', 'summary.json']]
    provenance = json.loads((SOURCE / 'source_record.json').read_text())
    primary = [ROOT / r['path'] for r in provenance['files'][:2]]
    for p, r in zip(primary, provenance['files'][:2]):
        assert sha(p) == r['sha256'], f'Primary source changed: {p}'
    paths += primary + [HERE / 'compare.py', HERE / 'DESIGN.md']
    before = {str(p.relative_to(ROOT)): sha(p) for p in paths}
    terms = pd.read_csv(SOURCE / 'pair_terms.csv')
    ev = pd.read_csv(SOURCE / 'split_evaluations.csv')
    definitions = pd.read_csv(SOURCE / 'pair_definitions.csv')
    old = pd.read_csv(SOURCE / 'candidate_summary.csv')
    assert len(terms) == 84000 and len(ev) == 4000 and len(definitions) == 21
    assert not terms.duplicated(ALL_KEY + ['pair_index']).any()
    assert not ev.duplicated(ALL_KEY).any()
    assert (terms.groupby(ALL_KEY).pair_index.nunique() == 21).all()
    sums = terms.groupby(ALL_KEY).term_test.sum()
    np.testing.assert_allclose(sums, ev.set_index(ALL_KEY).loc[sums.index, 'test_all_pair_sum'],
                               atol=1e-7, rtol=1e-10)
    fixed = terms[terms.pair_index == 13].merge(ev, on=ALL_KEY, validate='one_to_one')
    np.testing.assert_allclose(fixed.term_test, fixed.fixed_test_term, atol=1e-8)
    assert json.loads((SOURCE / 'verification.json').read_text())['all_checks_passed']
    group = terms[terms.scenario == 'all_40'].merge(
        ev[ev.scenario == 'all_40'][ALL_KEY + ['test_diagonal_sum', 'selected_pair_index',
                                             'S40_in_test_original_partition']],
        on=ALL_KEY, validate='many_to_one').merge(definitions, on='pair_index', validate='many_to_one')
    assert len(group) == 42000 and (group.test_diagonal_sum > 0).all()
    group['normalized_test_term'] = group.term_test / group.test_diagonal_sum
    rows = []
    for k, g in group.groupby('pair_index', sort=True):
        selected = g[g.selected_pair_index == k]
        reference = old[(old.scenario == 'all_40') & (old.pair_index == k)].iloc[0]
        assert len(selected) == reference.selected_count
        assert int((selected.term_test < 0).sum()) == reference.negative_test_count
        rows.append({'pair_index': k, 'feature_i': g.feature_i.iloc[0],
                     'feature_j': g.feature_j.iloc[0], **summarize(g),
                     'selected_count': len(selected),
                     'selected_negative_test_count': int((selected.term_test < 0).sum())})
    stratified = []
    for (k, flag), g in group[group.pair_index.isin(FOCUS)].groupby(
            ['pair_index', 'S40_in_test_original_partition']):
        assert len(g) == 1000
        stratified.append({'pair_index': k, 'S40_in_test': bool(flag), **summarize(g)})
    paired, detail = [], []
    for a, b in combinations(FOCUS, 2):
        merged = group[group.pair_index == a].merge(group[group.pair_index == b], on=KEY,
                                                   suffixes=('_a', '_b'), validate='one_to_one')
        assert len(merged) == 2000
        np.testing.assert_array_equal(merged.test_diagonal_sum_a, merged.test_diagonal_sum_b)
        diff = merged.term_test_a - merged.term_test_b
        row = {'pair_a': a, 'pair_b': b, 'evaluations': len(diff),
               'a_lower_count': int((diff < 0).sum()), 'equal_count': int((diff == 0).sum()),
               'b_lower_count': int((diff > 0).sum()),
               'both_negative': int(((merged.term_test_a < 0) & (merged.term_test_b < 0)).sum()),
               'a_only_negative': int(((merged.term_test_a < 0) & (merged.term_test_b >= 0)).sum()),
               'b_only_negative': int(((merged.term_test_a >= 0) & (merged.term_test_b < 0)).sum()),
               'neither_negative': int(((merged.term_test_a >= 0) & (merged.term_test_b >= 0)).sum())}
        row.update({'difference_' + k: v for k, v in original.distribution(diff).items() if k != 'n'})
        paired.append(row)
        for i, d in enumerate(diff):
            detail.append({'pair_a': a, 'pair_b': b,
                           'partition_id': int(merged.partition_id.iloc[i]),
                           'orientation': int(merged.orientation.iloc[i]),
                           'test_term_difference_a_minus_b': float(d)})
    assert before == {str(p.relative_to(ROOT)): sha(p) for p in paths}
    OUT.mkdir(parents=True)
    for name, records in [('all_pair_summary', rows), ('focus_S40_strata', stratified),
                          ('paired_candidate_summary', paired), ('paired_differences', detail)]:
        pd.DataFrame(records).to_csv(OUT / f'{name}.csv', index=False)
    group[group.pair_index.isin(FOCUS)].to_csv(OUT / 'focus_all_splits.csv', index=False)
    metadata = {'checked_at': datetime.now(ZoneInfo('Asia/Seoul')).isoformat(),
                'source_hashes': before, 'source_pair_rows_checked': len(terms),
                'primary_evaluations': 2000, 'all_pair_summary_rows': len(rows),
                'new_model_fits': 0, 'new_splits': 0, 'existing_inputs_unchanged': True,
                'all_checks_passed': True, 'paired_comparison_evaluations': 6000,
                'quantiles': 'Descriptive across dependent splits, not confidence intervals'}
    (OUT / 'verification.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2))
    print(pd.DataFrame(rows).set_index('pair_index').loc[list(FOCUS), [
        'feature_i', 'feature_j', 'test_negative', 'term_test_median',
        'normalized_test_term_median', 'selected_count']].to_string())
    print(pd.DataFrame(paired).to_string(index=False))


if __name__ == '__main__':
    main()
