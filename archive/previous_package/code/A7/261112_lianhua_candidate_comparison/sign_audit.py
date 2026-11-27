"""Explain test-term signs using the saved covariance and frozen coefficients."""
import json
import numpy as np
import pandas as pd
from compare import SOURCE, OUT, KEY


def main():
    focus=pd.read_csv(OUT/'focus_all_splits.csv')
    coefs=pd.read_csv(SOURCE/'coefficients.csv')
    coefs=coefs[coefs.scenario=='all_40'].pivot(index=KEY,columns='feature',values='beta')
    records=[]
    for k,g in focus.groupby('pair_index'):
        c=coefs.loc[pd.MultiIndex.from_frame(g[KEY])]
        prod=c[g.feature_i.iloc[0]].to_numpy()*c[g.feature_j.iloc[0]].to_numpy()
        np.testing.assert_allclose(2*prod*g.covariance_test,g.term_test,rtol=1e-9,atol=1e-8)
        records.append({'pair_index':int(k),'evaluations':len(g),
            'train_covariance_negative':int((g.covariance_train<0).sum()),
            'test_covariance_negative':int((g.covariance_test<0).sum()),
            'train_test_covariance_sign_changes':int((g.covariance_train*g.covariance_test<0).sum()),
            'coefficient_product_negative':int((prod<0).sum()),
            'train_term_negative':int((g.term_train<0).sum()),
            'train_and_test_term_negative':int(((g.term_train<0)&(g.term_test<0)).sum())})
    (OUT/'sign_audit.json').write_text(json.dumps(records,indent=2))
    print(json.dumps(records,indent=2))


if __name__=='__main__':
    main()
