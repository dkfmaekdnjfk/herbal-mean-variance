"""Independent finite-distribution checks and full-table summary reconciliation."""
from itertools import product
from dataclasses import replace
import hashlib
import json
import numpy as np
import pandas as pd
from run_analysis import OUT, ROOT, BASE, model, original, settings


def main():
    raw=pd.read_csv(OUT/'moments.csv')
    saved=pd.read_csv(OUT/'existing_baseline.csv')
    summary=pd.read_csv(OUT/'summary.csv')
    allrows=pd.concat([raw,saved],ignore_index=True)
    for _,r in summary.iterrows():
        g=allrows[(allrows.variant==r.variant)&(allrows.alpha==r.alpha)&
                  (allrows.beta_max==r.beta_max)&(allrows.response==r.response)]
        assert len(g)==r.settings==57
        assert int(((g.mean_maintained==1)&(g.variance_reduced==1)).sum())==r.joint_count
    st=json.loads((OUT/'settings.json').read_text())
    for path,expected in st['source_hashes'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==expected,path
    finite=[]
    for name,values,prob in [
            ('two_point',[-1.,1.],[.5,.5]),
            ('three_point',[-np.sqrt(3),0.,np.sqrt(3)],[1/6,2/3,1/6])]:
        indices=np.array(list(product(range(len(values)),repeat=8))).T
        x=np.asarray(values)[indices]
        weights=np.asarray(prob)[indices].prod(axis=0)
        np.testing.assert_allclose(weights.sum(),1,atol=1e-14)
        baseline=model.evaluate(x,BASE,'A')['signal']
        for (alpha,beta,q),g in raw[raw.variant==name].groupby(['alpha','beta_max','q']):
            cfg=settings(name,alpha,q,beta)
            candidate=model.evaluate(x,cfg,'regulator')['signal']
            for response,k in [('input',None),('K3',3.),('K05',.5)]:
                a,b=baseline,candidate
                if k is not None:
                    a,b=a/(k+a),b/(k+b)
                ma,va=original.moments(a,weights)
                mb,vb=original.moments(b,weights)
                row=g[g.response==response].iloc[0]
                finite.append({'variant':name,'alpha':alpha,'beta_max':beta,'q':q,
                    'response':response,'exact_ratio':vb/va,'qmc_ratio':row.ratio,
                    'variance_flag_changed':int((vb<va-1e-7)!=bool(row.variance_reduced)),
                    'mean_flag_changed':int((mb-ma>=-1e-7)!=bool(row.mean_maintained))})
    f=pd.DataFrame(finite)
    f.to_csv(OUT/'finite_distribution_checks.csv',index=False)
    boundary=pd.read_csv(OUT/'function_noise_boundary.csv')
    boundary_errors=[]
    for sigma,variant in [(.12,'existing_baseline'),(.24,'function_noise_024')]:
        ref=allrows[(allrows.variant==variant)&(allrows.response=='input')]
        merged=boundary.merge(ref,on=['alpha','beta_max','q'],validate='one_to_one')
        predicted=merged.delta_var_C+sigma*sigma*merged.delta_second_moment_C
        boundary_errors.extend((predicted-merged.delta_var).abs().tolist())
    result={'summary_groups_checked':len(summary),
            'finite_distribution_rows_checked':len(f),
            'exact_distribution_variance_flag_changes':int(f.variance_flag_changed.sum()),
            'exact_distribution_mean_flag_changes':int(f.mean_flag_changed.sum()),
            'max_exact_distribution_ratio_difference':float((f.exact_ratio-f.qmc_ratio).abs().max()),
            'max_function_noise_identity_integration_difference':float(max(boundary_errors)),
            'original_inputs_unchanged':True}
    assert result['exact_distribution_variance_flag_changes']==0
    assert result['exact_distribution_mean_flag_changes']==0
    assert result['max_function_noise_identity_integration_difference']<1e-5
    (OUT/'independent_checks.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
