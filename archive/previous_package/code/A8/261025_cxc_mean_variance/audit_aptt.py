"""Audit printed APTT means; keep all published inputs and main results intact."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from source import DEFAULT_OUT, DOCX, XML, ORDER, SAMPLES, load, old_parser, sha
from analysis import moments_table, all_envelopes


def main():
    out = DEFAULT_OUT / 'aptt_audit'
    out.mkdir(exist_ok=True)
    data, _, metadata = load()
    means = data.query('outcome == "APTT" and sample in @SAMPLES').set_index('sample')['mean'].loc[SAMPLES]
    rows = old_parser().xml_table(XML, 'pone-0112675-t004')[2:]
    printed = pd.Series([float(r[1 + ORDER.index('APTT')]) for r in rows], index=SAMPLES)
    other = means.index != 'S7'
    # Rounding bounds are assumptions about the printed precision, not CIs.
    d_low = float(((means[other] - .005) / (printed[other] + .00005)).max())
    d_high = float(((means[other] + .005) / (printed[other] - .00005)).min())
    assert d_low <= d_high
    original_d_low, original_d_high = float(means.mean() - .005), float(means.mean() + .005)
    assert original_d_high < d_low
    # Exact inversion if the other eight displayed means and S7 ratio are fixed.
    implied = float(printed.S7 * means[other].sum() / (9 - printed.S7))
    audit = pd.DataFrame({'sample': SAMPLES, 'printed_mean_S1': means.values,
                          'printed_Table4': printed.values,
                          'from_S1': (means / means.mean()).values,
                          'implied_denominator': (means / printed).values})
    audit.to_csv(out / 'normalization.csv', index=False)
    choices, counts = [], []
    for name, value in [('published_S1', 13.45), ('S7_mean_14.01_assumed', 14.01),
                        ('S7_mean_14.02_assumed', 14.02), ('S7_mean_inverse_assumed', implied)]:
        conditional = data.copy()
        mask = (conditional['sample'] == 'S7') & (conditional.outcome == 'APTT')
        conditional.loc[mask, 'mean'] = value
        # SD=1.37 and all other cells stay fixed: this is an assumption only.
        moments = moments_table(conditional, metadata)
        intervals, _ = all_envelopes(moments)
        selected = intervals.query('outcome == "APTT"').copy()
        selected.insert(0, 'scenario', name)
        selected.insert(1, 'S7_mean_assumed', value)
        choices.append(selected)
        for rule in ('directional', 'normal_closeness'):
            n = intervals.query('rule == @rule and not point_only').groupby('outcome')['sample'].nunique()
            counts.append({'scenario': name, 'rule': rule, 'changed_endpoints': int((n > 1).sum()), 'total': len(n)})
        # Independent grid verification of the APTT envelope in each scenario.
        g = moments.query('outcome == "APTT"').set_index('sample').loc[SAMPLES]
        for rule, column in [('directional', 'benefit'), ('normal_closeness', 'closeness')]:
            env = selected.query('rule == @rule')
            for lam in np.r_[0., np.logspace(-5, 5, 301), env.lambda_low]:
                utility = g[column] - lam * g.variance
                eligible = env[(env.lambda_low <= lam + 1e-10) & (env.lambda_high >= lam - 1e-10)]
                assert any(np.isclose(utility[s], utility.max()) for s in eligible['sample'])
    pd.concat(choices).to_csv(out / 'conditional_choices.csv', index=False)
    pd.DataFrame(counts).to_csv(out / 'conditional_counts.csv', index=False)
    result = dict(
        source_docx_sha256=sha(DOCX), source_xml_sha256=sha(XML), script_sha256=sha(Path(__file__)),
        published_S7_mean=13.45, published_S7_sd=1.37, published_Table4_S7=1.0469,
        S1_denominator=float(means.mean()), S1_normalized_S7=float(means.S7 / means.mean()),
        denominator_bounds_from_S1_rounding=[original_d_low, original_d_high],
        denominator_bounds_from_other_8_rows=[d_low, d_high],
        necessary_S7_range=[float((printed.S7-.00005)*d_low), float((printed.S7+.00005)*d_high)],
        inverse_S7_with_other_displayed_means_fixed=implied,
        rounding_assumption='nearest .01 s for means, .0001 for normalized values; bounds are not confidence intervals',
        conditional_assumption='only S7 APTT mean varies; S7 SD=1.37 and all other cells fixed; no corrected observation is claimed',
        checks_passed=True,
    )
    (out / 'audit.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print(pd.concat(choices).to_string(index=False))
    print(pd.DataFrame(counts).to_string(index=False))


if __name__ == '__main__':
    main()
