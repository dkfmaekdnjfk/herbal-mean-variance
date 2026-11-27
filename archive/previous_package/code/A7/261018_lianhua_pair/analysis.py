"""Fixed-coefficient covariance splits, observed batch contrasts and validation."""
from itertools import combinations
import sys
import numpy as np
import pandas as pd
from sources import HERE, FEATURES, PAIR, RESPONSE, PREVIOUS

sys.path.insert(0, str(HERE.parent / '261006_candidate_verification'))
from model_audit import fit, decomposition


def covariance_split(x, beta):
    centered = x - x.mean(axis=0)
    total = centered.sum(axis=1)
    slope = total @ centered / (total @ total)
    related = np.outer(total, slope)
    remaining = centered - related
    i, j = PAIR
    rows = []
    for name, part in [('all_batch_differences', centered), ('related_to_sum_of_7_mg_per_g', related),
                       ('remaining_composition', remaining)]:
        cov = part.T @ part / (len(x)-1)
        a, b = part[:, i]*beta[i], part[:, j]*beta[j]
        rows.append(dict(component=name, covariance=cov[i,j], beta_i=beta[i], beta_j=beta[j],
                         pair_term=2*beta[i]*beta[j]*cov[i,j],
                         pair_diagonal_variance=np.var(a, ddof=1)+np.var(b, ddof=1),
                         pair_sum_variance=np.var(a+b, ddof=1),
                         full_prediction_variance=np.var(part@beta, ddof=1)))
    for key in ['covariance', 'pair_term', 'pair_diagonal_variance', 'pair_sum_variance',
                'full_prediction_variance']:
        assert np.isclose(rows[0][key], rows[1][key]+rows[2][key], atol=1e-8)
    assert np.max(abs(related.T @ remaining)) < 1e-8
    return pd.DataFrame(rows), slope


def scenario_models(data):
    all_rows, coefs = [], []
    for rule in ['published_PT', 'R_times_1000', 'exclude_S05_S27']:
        for reference in [True, False]:
            d = data.copy()
            if not reference:
                d = d.drop(index='S40')
            if rule == 'exclude_S05_S27':
                d = d.drop(index=['S05', 'S27'])
            x, y = d[FEATURES].to_numpy(), d[RESPONSE].to_numpy()
            if rule == 'R_times_1000':
                y = d.relative_potency_R_as_printed.fillna(1).to_numpy()*1000
            for alpha in [0, .01, .1, 1, 10, 100]:
                m = fit(x, y, alpha=alpha)
                pairs, summary = decomposition(m, y, FEATURES)
                selected = next(p for p in pairs if p['feature_i']==FEATURES[2] and p['feature_j']==FEATURES[5])
                summary.update(selected)
                summary.update(response_rule=rule, include_S40=reference, alpha=alpha)
                all_rows.append(summary)
                for feature, value in zip(FEATURES, m['beta']):
                    coefs.append(dict(response_rule=rule, include_S40=reference, alpha=alpha,
                                      feature=feature, coefficient=value))
    return pd.DataFrame(all_rows), pd.DataFrame(coefs)


def exclusions(data):
    rows = []
    for count in [1, 2]:
        for excluded in combinations(data.index, count):
            d = data.drop(index=list(excluded))
            x, y = d[FEATURES].to_numpy(), d[RESPONSE].to_numpy()
            m = fit(x, y, alpha=1)
            cov = np.cov(x.T, ddof=1)[PAIR]
            bi, bj = m['beta'][list(PAIR)]
            rows.append(dict(n_excluded=count, excluded=';'.join(excluded), covariance=cov,
                             beta_i=bi, beta_j=bj, pair_term=2*bi*bj*cov,
                             prediction_i=np.nan, prediction_j=np.nan))
            if count == 2:
                xt = data.loc[list(excluded), FEATURES].to_numpy()
                pr = m['cy'][0]+(xt-m['cx'][0])@m['beta']
                rows[-1].update(prediction_i=pr[0], prediction_j=pr[1])
    return pd.DataFrame(rows)


def observed_contrasts(data, beta, excluded):
    x = data[FEATURES].to_numpy()
    z = (x-x.mean(0))/x.std(0, ddof=1)
    other = [0, 1, 3, 4, 6]
    held = excluded[excluded.n_excluded==2].set_index('excluded')
    rows = []
    for a, b in combinations(range(len(data)), 2):
        delta = x[b]-x[a]
        dz = z[b]-z[a]
        ca, cb = beta[2]*delta[2], beta[5]*delta[5]
        denom = abs(ca)+abs(cb)
        h = held.loc[data.index[a]+';'+data.index[b]]
        row = dict(batch_i=data.index[a], batch_j=data.index[b],
                   other5_standardized_RMS=float(np.sqrt(np.mean(dz[other]**2))),
                   delta_A=delta[2], delta_B=delta[5], delta_A_SD=dz[2], delta_B_SD=dz[5],
                   opposite_content_change=bool(delta[2]*delta[5]<0),
                   candidate_each_change_at_least_half_SD=bool(min(abs(dz[2]),abs(dz[5]))>=.5),
                   contribution_A=ca, contribution_B=cb, pair_prediction_change=ca+cb,
                   cancellation_fraction=1-abs(ca+cb)/denom if denom else np.nan,
                   other5_prediction_change=delta[other]@beta[other],
                   full_prediction_change=delta@beta,
                   observed_potency_i=data.iloc[a][RESPONSE], observed_potency_j=data.iloc[b][RESPONSE],
                   observed_potency_change=data.iloc[b][RESPONSE]-data.iloc[a][RESPONSE],
                   held_pair_prediction_change=h.prediction_j-h.prediction_i)
        rows.append(row)
    result = pd.DataFrame(rows)
    result['observed_minus_full_prediction_change'] = result.observed_potency_change-result.full_prediction_change
    result['absolute_observed_change'] = result.observed_potency_change.abs()
    result['absolute_pair_prediction_change'] = result.pair_prediction_change.abs()
    summaries = []
    for cutoff in [.25, .5, .75, 1.0]:
        close = result.other5_standardized_RMS<=cutoff
        for scope, mask in [('all_close', close), ('opposite_and_each_half_SD',
                close & result.opposite_content_change & result.candidate_each_change_at_least_half_SD)]:
            d = result[mask]
            summaries.append(dict(other5_distance_cutoff=cutoff, scope=scope, batch_pairs=len(d),
                distinct_batches=len(set(d.batch_i)|set(d.batch_j)),
                median_cancellation_fraction=d.cancellation_fraction.median(),
                median_absolute_observed_change=d.absolute_observed_change.median(),
                median_absolute_pair_prediction_change=d.absolute_pair_prediction_change.median(),
                minimum_absolute_observed_change=d.absolute_observed_change.min(),
                maximum_absolute_observed_change=d.absolute_observed_change.max()))
    return result, pd.DataFrame(summaries)


def cross_validation(data):
    x, y = data[FEATURES].to_numpy(), data[RESPONSE].to_numpy()
    subsets = dict(other5=[0,1,3,4,6], other5_plus_A=[0,1,2,3,4,6],
                   other5_plus_B=[0,1,3,4,5,6], all7=list(range(7)))
    records = []
    for alpha in [0, .01, .1, 1, 10, 100]:
        for name, cols in subsets.items():
            for b, label in enumerate(data.index):
                train = np.arange(len(data))!=b
                xx = x[:, cols]
                m = fit(xx[train], y[train], alpha=alpha)
                pred = m['cy'][0] + (xx[b]-m['cx'][0])@m['beta']
                records.append(dict(alpha=alpha, model=name, batch=label, observed=y[b],
                                    prediction=pred, baseline=y[train].mean(),
                                    squared_error=(y[b]-pred)**2))
    preds = pd.DataFrame(records)
    summaries = []
    for (alpha, name), d in preds.groupby(['alpha','model']):
        sse = d.squared_error.sum()
        baseline_sse = np.sum((d.observed-d.baseline)**2)
        other_sse = preds[(preds.alpha==alpha)&(preds.model=='other5')].squared_error.sum()
        summaries.append(dict(alpha=alpha, model=name, n=40, RMSE=np.sqrt(sse/40),
                              Q2_vs_mean=1-sse/baseline_sse,
                              Q2_vs_other5=1-sse/other_sse, SSE=sse))
    return preds, pd.DataFrame(summaries)


def main_analysis(data, output):
    x, y = data[FEATURES].to_numpy(), data[RESPONSE].to_numpy()
    m = fit(x, y, alpha=1)
    pairs, summary = decomposition(m, y, FEATURES)
    previous = pd.read_csv(PREVIOUS/'lq_model_summary.csv')
    old = previous[(previous.exposure=='published_PT') & previous.include_reference &
                   (previous.adjustment=='none') & (previous.alpha==1)].iloc[0]
    for key in ['fitted_variance','all_pair_sum','diagonal_sum','residual_variance']:
        assert np.isclose(summary[key],old[key],atol=1e-8)
    pd.DataFrame(pairs).to_csv(output/'all_21_pair_terms.csv', index=False)
    split, slope = covariance_split(x, m['beta'])
    split.to_csv(output/'fixed_coefficients_covariance_split.csv', index=False)
    pd.DataFrame(dict(feature=FEATURES, coefficient=m['beta'], slope_on_7marker_sum=slope,
                      mean_mg_per_g=x.mean(0), SD_mg_per_g=x.std(0,ddof=1))).to_csv(output/'coefficients.csv',index=False)
    scenarios, coefs = scenario_models(data)
    scenarios.to_csv(output/'sensitivity_models.csv', index=False)
    coefs.to_csv(output/'sensitivity_coefficients.csv', index=False)
    leave = exclusions(data)
    leave.to_csv(output/'leave_one_or_two_batches_out.csv', index=False)
    contrasts, contrast_summary = observed_contrasts(data, m['beta'], leave)
    contrasts.to_csv(output/'all_780_observed_batch_contrasts.csv', index=False)
    contrast_summary.to_csv(output/'observed_batch_contrast_summary.csv', index=False)
    pred, validation = cross_validation(data)
    pred.to_csv(output/'cross_validation_predictions.csv', index=False)
    validation.to_csv(output/'cross_validation_summary.csv', index=False)
    pd.DataFrame(dict(batch=data.index, observed=y, prediction=m['prediction'],
                      contribution_A=(x[:,2]-x[:,2].mean())*m['beta'][2],
                      contribution_B=(x[:,5]-x[:,5].mean())*m['beta'][5],
                      marker7_sum_mg_per_g=x.sum(1))).to_csv(output/'main_batch_predictions.csv',index=False)
    return summary
