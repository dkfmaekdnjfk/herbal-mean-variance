"""Focused independent checks of new calculations and report links."""
import json
from pathlib import Path
import unittest
from urllib.parse import unquote,urlsplit
import numpy as np
import pandas as pd
from lxml import html
from sources import ROOT, FEATURES, RESPONSE

OUTPUT=ROOT/'results/final/261018_lianhua_pair'


class FollowupChecks(unittest.TestCase):
    def test_scalar_covariance_split(self):
        d=pd.read_csv(OUTPUT/'published_measurements.csv')
        a,b=d.forsythoside_A.to_numpy(),d.isochlorogenic_acid_B.to_numpy()
        t=d[FEATURES].sum(axis=1).to_numpy()
        slope_a=np.cov(a,t,ddof=1)[0,1]/np.var(t,ddof=1)
        slope_b=np.cov(b,t,ddof=1)[0,1]/np.var(t,ddof=1)
        related=slope_a*slope_b*np.var(t,ddof=1)
        remainder=np.cov(a-slope_a*t,b-slope_b*t,ddof=1)[0,1]
        saved=pd.read_csv(OUTPUT/'fixed_coefficients_covariance_split.csv')
        np.testing.assert_allclose(saved.covariance,[np.cov(a,b,ddof=1)[0,1],related,remainder],atol=1e-12)
        self.assertLess(saved.iloc[2].pair_term,0)
        self.assertGreater(saved.iloc[1].pair_term,0)

    def test_all_bootstrap_covariances_and_joint_signs(self):
        data=pd.read_csv(OUTPUT/'published_measurements.csv')
        summary=json.loads((OUTPUT/'bootstrap_summary.json').read_text())
        with np.load(OUTPUT/'bootstrap_draw_indices.npz') as indices:
            for k,label in enumerate(['with_S40','without_S40']):
                d=data if k==0 else data[data.sample_id!='S40']
                x=d[FEATURES].to_numpy()[indices[label]]
                ca=x[:,:,2]-x[:,:,2].mean(axis=1,keepdims=True)
                cb=x[:,:,5]-x[:,:,5].mean(axis=1,keepdims=True)
                cov=np.sum(ca*cb,axis=1)/(len(d)-1)
                saved=pd.read_csv(OUTPUT/f'bootstrap_{label}.csv')
                np.testing.assert_allclose(cov,saved.covariance,atol=1e-12)
                np.testing.assert_allclose(2*cov*saved.beta_A*saved.beta_B,saved.pair_term,atol=1e-8)
                self.assertEqual(saved.sign_combination.value_counts().to_dict(),summary[k]['sign_counts'])

    def test_all_observed_contrasts(self):
        data=pd.read_csv(OUTPUT/'published_measurements.csv').set_index('sample_id')
        d=pd.read_csv(OUTPUT/'all_780_observed_batch_contrasts.csv')
        self.assertEqual(len(d),780)
        self.assertEqual(len(set(zip(d.batch_i,d.batch_j))),780)
        observed=np.array([data.loc[b,RESPONSE]-data.loc[a,RESPONSE] for a,b in zip(d.batch_i,d.batch_j)])
        np.testing.assert_allclose(observed,d.observed_potency_change,atol=1e-12)
        np.testing.assert_allclose(d.contribution_A+d.contribution_B,d.pair_prediction_change,atol=1e-10)
        np.testing.assert_allclose(d.pair_prediction_change+d.other5_prediction_change,d.full_prediction_change,atol=1e-10)

    def test_cross_validation_matches_previous_full_model(self):
        old=pd.read_csv(ROOT/'results/final/261006_candidate_verification/lq_leave_one_batch_out.csv')
        old=old[(old.exposure=='published_PT')&old.include_reference&(old.adjustment=='none')&(old.alpha==1)]
        new=pd.read_csv(OUTPUT/'cross_validation_predictions.csv')
        new=new[(new.model=='all7')&(new.alpha==1)].set_index('batch')
        old=old.set_index('excluded_batch').loc[new.index]
        np.testing.assert_allclose(new.prediction,old.predicted,atol=1e-8)
        self.assertEqual(len(new),40)

    def test_html_targets(self):
        path=ROOT/'obsidian/06_Plans/REPORT 261018 연화청온캡슐 성분쌍의 조성 변동과 반응 상쇄.html'
        tree=html.fromstring(path.read_bytes())
        ids=tree.xpath('//*[@id]/@id')
        self.assertEqual(len(ids),len(set(ids)))
        self.assertEqual(len(tree.xpath('//figure/img[starts-with(@src,"data:image/png;base64,")]')),4)
        self.assertEqual(len(tree.xpath('//math[@display="block"]')),4)
        for url in tree.xpath('//a/@href'):
            parsed=urlsplit(url)
            if parsed.scheme or parsed.netloc:
                continue
            if parsed.path:
                self.assertTrue((path.parent/unquote(parsed.path)).exists(),url)
            elif parsed.fragment:
                self.assertIn(parsed.fragment,ids,url)


if __name__=='__main__':
    unittest.main()
