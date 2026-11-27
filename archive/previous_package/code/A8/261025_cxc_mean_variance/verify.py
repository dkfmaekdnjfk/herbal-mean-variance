"""Independent numerical checks and local report-link audit."""
import json
from urllib.parse import unquote, urlsplit
import numpy as np
import pandas as pd
from scipy.stats import t, chi2
from lxml import html
from source import DEFAULT_OUT, ROOT, REPORT, ORDER, SAMPLES, load, old_parser, XML

def main():
    data,herbs,meta=load()
    m=pd.read_csv(DEFAULT_OUT/'moments.csv')
    e=pd.read_csv(DEFAULT_OUT/'selection_intervals.csv')
    f=pd.read_csv(DEFAULT_OUT/'selection_uncertainty.csv')
    assert len(m)==99 and len(m.groupby(['sample','outcome']))==99
    np.testing.assert_allclose(m.variance,m.sd**2,rtol=1e-10)
    np.testing.assert_allclose(m.mean_low,m['mean']-t.ppf(.975,9)*m.sd/np.sqrt(10),rtol=1e-10)
    np.testing.assert_allclose(m.variance_high,9*m.sd**2/chi2.ppf(.025,9),rtol=1e-10)
    checks=0
    for metric in ORDER:
        g=m.query('outcome==@metric').set_index('sample').loc[SAMPLES]
        for rule,col in [('directional','benefit'),('normal_closeness','closeness')]:
            en=e.query('outcome==@metric and rule==@rule and not point_only').sort_values('lambda_low')
            assert abs(en.iloc[0].lambda_low)<1e-12 and np.isinf(en.iloc[-1].lambda_high)
            for i in range(len(en)-1):
                assert np.isclose(en.iloc[i].lambda_high,en.iloc[i+1].lambda_low)
            for lam in np.r_[0.,np.logspace(-7,7,1501),en.lambda_low.to_numpy()]:
                u=g[col]-lam*g.variance
                candidates=en[(en.lambda_low<=lam+1e-8)&(en.lambda_high>=lam-1e-8)]['sample']
                assert len(candidates)>0
                assert any(np.isclose(u[s],u.max(),atol=2e-8,rtol=1e-9) for s in candidates)
                checks+=1
    sums=f.groupby(['outcome','rule','lambda_value']).selection_frequency.sum()
    np.testing.assert_allclose(sums,1,atol=1e-10)
    assert len(f)==9*len(sums)
    # Original transformed means are audited, never substituted for Table S1.
    rows=old_parser().xml_table(XML,'pone-0112675-t004')[2:]
    t4=pd.DataFrame([r[1:] for r in rows],index=SAMPLES,columns=ORDER).astype(float)
    audits=[]
    for metric in ORDER:
        g=m.query('outcome==@metric').set_index('sample').loc[SAMPLES]
        y=g['mean'] if g.direction.iloc[0]>0 else 1/g['mean']
        z=y/y.mean()
        for sample in SAMPLES:
            audits.append(dict(outcome=metric,sample=sample,from_printed_S1=z[sample],
                              printed_Table4=t4.loc[sample,metric],difference=z[sample]-t4.loc[sample,metric]))
    pd.DataFrame(audits).to_csv(DEFAULT_OUT/'source_table_audit.csv',index=False)
    links=0
    if REPORT.exists():
        tree=html.fromstring(REPORT.read_text());ids=tree.xpath('//@id')
        assert len(ids)==len(set(ids))
        for ref in tree.xpath('//@href | //@src'):
            u=urlsplit(ref)
            if u.scheme or ref.startswith('data:'):continue
            target=(REPORT.parent/unquote(u.path)).resolve() if u.path else REPORT
            assert target.exists(),str(target)
            if u.fragment and target.suffix=='.html':
                assert unquote(u.fragment) in html.fromstring(target.read_text()).xpath('//@id'),ref
            links+=1
    result=dict(source_cells=143,formulation_endpoint_rows=99,choice_checks=checks,
                uncertainty_distributions=len(sums),local_links=links,
                source_discrepancy='APTT S7 Table 4 differs from normalized Table S1; retain S1 input',
                checks_passed=True)
    (DEFAULT_OUT/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':main()
