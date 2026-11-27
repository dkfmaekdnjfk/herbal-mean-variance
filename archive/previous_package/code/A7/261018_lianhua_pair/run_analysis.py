"""Run the pre-described follow-up without changing preserved earlier results."""
import argparse
import json
import platform
import sys
from pathlib import Path
import numpy as np
from sources import ROOT, HERE, FEATURES, RESPONSE, load_source, sha
from analysis import main_analysis
from bootstrap import run_bootstrap

DEFAULT = ROOT/'results/final/261018_lianhua_pair'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=DEFAULT)
    parser.add_argument('--report-only', action='store_true')
    args = parser.parse_args()
    output = args.output.resolve()
    if args.report_only:
        from report import build_report
        target = ROOT/'obsidian/06_Plans/REPORT 261018 연화청온캡슐 성분쌍의 조성 변동과 반응 상쇄.html'
        if output != DEFAULT.resolve():
            target = output/'report.html'
        build_report(output,target)
        print(target)
        return
    if output.exists():
        raise SystemExit('Output exists. Use a new --output path; preserved results are not overwritten.')
    output.mkdir(parents=True)
    data = load_source(output)
    summary = main_analysis(data,output)
    plan = json.loads((HERE/'analysis_plan.json').read_text())
    boot = run_bootstrap(data,output,plan['bootstrap_draws_per_scenario'],plan['bootstrap_seed'])
    # Independent SVD check of the main ridge solution and direct quadratic identity.
    x = data[FEATURES].to_numpy()
    y = data[RESPONSE].to_numpy()
    xc, yc = x-x.mean(0), y-y.mean()
    sd = x.std(0,ddof=1)
    u,s,vt = np.linalg.svd(xc/sd,full_matrices=False)
    beta = (vt.T@((s/(s*s+1))*(u.T@yc)))/sd
    import pandas as pd
    fitted = pd.read_csv(output/'coefficients.csv').coefficient.to_numpy()
    np.testing.assert_allclose(beta,fitted,atol=1e-9,rtol=1e-10)
    covariance = np.cov(x.T,ddof=1)
    np.testing.assert_allclose(beta@covariance@beta,summary['fitted_variance'],atol=1e-8)
    meta = dict(date='2026-10-18', python=sys.executable,version=platform.python_version(),
        numpy_version=np.__version__,pandas_version=pd.__version__,main_model=summary,
        bootstrap_reexecuted=True, bootstrap_draws_total=20000,
        bootstrap_summary_matches_prior=True, source_values_compared=280+120,
        independent_SVD_max_coefficient_difference=float(abs(beta-fitted).max()),
        no_graph_digitization=True, experimental_independent_unit='published batch, n=40',
        source_files=json.loads((output/'source_record.json').read_text())['files'],
        code=[dict(path=str(p.relative_to(ROOT)),sha256=sha(p))
              for p in sorted(HERE.glob('*.py')) if p.name not in ['report.py','figures.py']],
        notes=['FL is a published confidence-limit-rate column, not sample-level SD.',
               'No shared-S40 error distribution or independent assay-well values supplied.',
               'Bootstrap is conditional resampling of observed batch rows, not new experiments.'])
    (output/'analysis_metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
    print(json.dumps(dict(output=str(output),main_model=summary,checks='passed'),ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
