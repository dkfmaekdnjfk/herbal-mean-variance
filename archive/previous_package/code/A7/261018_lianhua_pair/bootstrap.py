"""Recreate the recorded row bootstrap and retain joint signs and row composition."""
import json
import numpy as np
import pandas as pd
from analysis import fit
from sources import CORE, FEATURES, RESPONSE


def run_bootstrap(data, output, draws=10000, seed=20261002):
    rng = np.random.default_rng(seed)
    summaries, composition, all_indices = [], [], {}
    expected = json.loads((CORE/'Lianhua_bootstrap_independent_checks.json').read_text())
    for exclude in [False, True]:
        d = data.drop(index='S40') if exclude else data
        x, y = d[FEATURES].to_numpy(), d[RESPONSE].to_numpy()
        records, indices = [], []
        for draw in range(draws):
            ix = rng.integers(0, len(d), len(d))
            xx, yy = x[ix], y[ix]
            m = fit(xx, yy, alpha=1)
            cov = np.cov(xx.T, ddof=1)[2,5]
            a, b = m['beta'][[2,5]]
            covariance = np.cov(xx.T, ddof=1)
            diagonal = np.sum(m['beta']**2*np.diag(covariance))
            records.append(dict(draw=draw, covariance=cov, beta_A=a, beta_B=b,
                                pair_term=2*a*b*cov, all_pair_sum=m['beta']@covariance@m['beta']-diagonal,
                                unique_batches=len(np.unique(ix))))
            indices.append(ix)
        values = pd.DataFrame(records)
        negative = values.pair_term<0
        covneg = values.covariance<0
        productpos = values.beta_A*values.beta_B>0
        label = 'without_S40' if exclude else 'with_S40'
        values['sign_combination'] = np.select(
            [covneg & productpos, ~covneg & productpos, covneg & ~productpos, ~covneg & ~productpos],
            ['cov_negative__beta_product_positive', 'cov_positive__beta_product_positive',
             'cov_negative__beta_product_negative', 'cov_positive__beta_product_negative'], default='zero')
        values.to_csv(output/f'bootstrap_{label}.csv',index=False)
        indices = np.asarray(indices, dtype=np.uint8)
        all_indices[label] = indices
        counts = np.stack([np.bincount(ix,minlength=len(d)) for ix in indices])
        for b, batch in enumerate(d.index):
            composition.append(dict(scenario=label, batch=batch,
                mean_multiplicity_negative_pair=counts[negative,b].mean(),
                mean_multiplicity_nonnegative_pair=counts[~negative,b].mean(),
                difference_nonnegative_minus_negative=counts[~negative,b].mean()-counts[negative,b].mean()))
        q = values.pair_term.quantile([.025,.5,.975]).to_numpy()
        result = dict(exclude_S40=exclude, n_rows=len(d), draws=draws,
            fraction_pair_negative=float(negative.mean()),
            fraction_covariance_negative=float(covneg.mean()),
            fraction_both_beta_positive=float(((values.beta_A>0)&(values.beta_B>0)).mean()),
            pair_q025=q[0], pair_median=q[1], pair_q975=q[2],
            sign_counts={k:int(v) for k,v in values.sign_combination.value_counts().items()},
            fraction_all_pairs_sum_negative=float((values.all_pair_sum<0).mean()))
        old = expected['bootstrap_checks'][int(exclude)]
        compare = ['fraction_pair_negative','fraction_covariance_negative','fraction_both_beta_positive',
                   'pair_q025','pair_median','pair_q975']
        difference = np.array([result[k]-old[k] for k in compare])
        np.testing.assert_allclose([result[k] for k in compare],[old[k] for k in compare],
                                    rtol=1e-9,atol=1e-8)
        result['max_difference_from_saved_summary'] = float(abs(difference).max())
        summaries.append(result)
        print(f'bootstrap {label}: {negative.sum()}/{draws} pair<0',flush=True)
    np.savez_compressed(output/'bootstrap_draw_indices.npz', **all_indices)
    pd.DataFrame(composition).to_csv(output/'bootstrap_batch_composition.csv',index=False)
    (output/'bootstrap_summary.json').write_text(json.dumps(summaries,indent=2))
    return summaries
