"""Check symbolic input-variance ratios against the existing Figure 3 grid."""
import json
import hashlib
import numpy as np
import pandas as pd
from run_analysis import ROOT, OUT


def main():
    path=ROOT/'results/final/261028_three_herbal_models/compensation_noise_grid.csv'
    frame=pd.read_csv(path)
    rows=[]
    for case in ['extraction','modulation']:
        g=frame[frame['case']==case].copy()
        if case=='extraction':
            ratio=((.45-.30*g.strength)**2+g.q**2)/.45**2
            nonnegative=.60-.30*g.strength-g.q>=-1e-12
        else:
            ratio=1/(1+1.4*g.strength)**2+4*g.q**2
            nonnegative=.12-g.q>=-1e-12
        error=np.abs(ratio-g.linear_variance_ratio)
        np.testing.assert_allclose(ratio,g.linear_variance_ratio,rtol=1e-11,atol=1e-11)
        g['analytic_input_variance_ratio']=ratio
        g['candidate_contribution_nonnegative_entire_support']=nonnegative
        g.to_csv(OUT/f'existing_{case}_grid_with_conditions.csv',index=False)
        rows.append({'case':case,'rows':len(g),'max_difference':float(error.max()),
                     'nonnegative_candidate_rows':int(nonnegative.sum()),
                     'input_variance_reduction_rows':int((ratio<1-1e-10).sum()),
                     'nonnegative_and_input_reduction_rows':int((nonnegative&(ratio<1-1e-10)).sum())})
    report={'source':str(path.relative_to(ROOT)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
            'all_saved_rows_read':len(frame),'comparisons':rows,'new_integrations':0}
    (OUT/'simple_relations_checks.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
