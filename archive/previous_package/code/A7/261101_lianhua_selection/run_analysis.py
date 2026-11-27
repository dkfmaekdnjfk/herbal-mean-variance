"""Run only the new selection/evaluation analysis; preserve prior computations."""
import argparse
from datetime import datetime
from zoneinfo import ZoneInfo
import hashlib
import json
import platform
import shutil
import sys
import numpy as np
import pandas as pd
import lxml
from selection import ROOT, HERE, PAIRS, AUDIT_PATH, import_file, partitions, evaluate
from summarize import build

DEFAULT = ROOT / 'results/final/261101_lianhua_selection'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=__import__('pathlib').Path, default=DEFAULT)
    args = parser.parse_args()
    output = args.output.resolve()
    output.relative_to(ROOT)
    if output.exists():
        raise FileExistsError('Output exists; do not rerun or overwrite saved analysis.')
    plan_file = HERE / 'analysis_plan.json'
    expected = (HERE / 'analysis_plan.sha256').read_text().strip()
    assert sha(plan_file) == expected, 'Locked plan changed.'
    plan = json.loads(plan_file.read_text())
    input_path = ROOT / plan['input']
    assert sha(input_path) == plan['input_sha256']
    started = datetime.now(ZoneInfo('Asia/Seoul')).isoformat(timespec='seconds')
    output.mkdir(parents=True)
    shutil.copyfile(plan_file, output / 'analysis_plan.json')
    source = import_file('lianhua_original_table_reader',
                         ROOT / 'code/scripts/261018_lianhua_pair/sources.py')
    # Parsing the original tables is an input audit, not the previous fitting pipeline.
    data = source.load_source(output)
    saved = pd.read_csv(input_path).set_index('sample_id')
    pd.testing.assert_frame_equal(data[saved.columns], saved.loc[data.index], check_dtype=False)
    assert data.index.tolist() == [f'S{i:02}' for i in range(1, 41)]
    assert len(plan['features']) == 7 and data[plan['features'] + [plan['response']]].notna().all().all()
    source_audit = dict(input=str(input_path.relative_to(ROOT)), sha256=sha(input_path),
                        batch_count=40, content_cells=280, potency_cells=40,
                        identical_to_saved_input=True, original_table_audit='source_record.json',
                        same_batch_link='S01..S40', assay_triplicates_not_independent_batches=True)
    (output / 'input_source_audit.json').write_text(json.dumps(source_audit, ensure_ascii=False, indent=2))
    splits = partitions(40, plan['splits']['unique_unordered_partitions'], plan['splits']['seed'])
    ev, terms, coefs, preds, assignments = evaluate(data, plan, splits)
    for name, rows in [('split_evaluations', ev), ('pair_terms', terms),
                       ('coefficients', coefs), ('predictions', preds)]:
        pd.DataFrame(rows).to_csv(output / f'{name}.csv', index=False)
    (output / 'partitions.json').write_text(json.dumps(assignments, ensure_ascii=False, indent=2))
    pd.DataFrame([dict(pair_index=k, feature_i=plan['features'][i], feature_j=plan['features'][j])
                  for k, (i, j) in enumerate(PAIRS)]).to_csv(output / 'pair_definitions.csv', index=False)
    summary = build(output, plan['features'], PAIRS)
    sources = list(HERE.glob('*.py')) + [plan_file, AUDIT_PATH,
               ROOT / 'code/scripts/261018_lianhua_pair/sources.py']
    metadata = dict(started_at=started,
                    completed_at=datetime.now(ZoneInfo('Asia/Seoul')).isoformat(timespec='seconds'),
                    plan_locked_at=plan['locked_at'], plan_sha256=expected,
                    command=' '.join(sys.argv), python=platform.python_version(),
                    versions=dict(numpy=np.__version__, pandas=pd.__version__, lxml=lxml.__version__),
                    new_model_fits=len(ev), previous_model_fits_rerun=0,
                    source_code=[dict(path=str(p.relative_to(ROOT)), sha256=sha(p)) for p in sources],
                    output_files=[dict(path=p.name, sha256=sha(p)) for p in sorted(output.iterdir()) if p.is_file()])
    (output / 'analysis_metadata.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2))
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
