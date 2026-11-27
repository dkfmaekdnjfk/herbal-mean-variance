"""Independent integer-weight checks of every reported finite contrast."""
import unittest
from decimal import Decimal as D

import run_shi2013 as analysis

# Independently transcribed from the rendered original table, in printed order.
PRINTED = [
    ('34.32','21.30','44.38'), ('34.42','23.78','41.80'),
    ('34.48','26.17','39.35'), ('38.19','22.24','39.57'),
    ('37.00','23.86','39.15'), ('41.95','21.72','36.33'),
    ('3.14','73.27','23.59'), ('5.64','67.41','26.95'),
    ('7.81','64.83','27.35'), ('8.17','62.96','28.87'),
    ('10.30','55.72','33.98'), ('22.89','42.76','34.35'),
]


class TestShi2013(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = analysis.read_source()
        cls.rows, cls.axes = analysis.analyze(cls.source)

    def test_all_original_values(self):
        actual = [tuple(r['printed_percent'][p] for p in analysis.PHASES) for r in self.source]
        self.assertEqual(actual, PRINTED)

    def test_every_contrast_by_integer_weights(self):
        for row in self.rows:
            with self.subTest(row=(row['phase'], row['start_uM'], row['end_uM'])):
                phase = analysis.PHASES.index(row['phase'])
                lo = analysis.BER.index(row['berberine_low_uM'])
                hi = analysis.BER.index(row['berberine_high_uM'])
                values = [int(D(PRINTED[i][phase])*100) for i in [lo,hi,lo+6,hi+6]]
                def weighted(w):
                    return D(sum(a*b for a,b in zip(w,values)))/100
                for field, weights in {
                    'ber_change_evo0_pp':[-1,1,0,0],
                    'ber_change_evo45_pp':[0,0,-1,1],
                    'evo_change_ber_low_pp':[-1,0,1,0],
                    'evo_change_ber_high_pp':[0,-1,0,1],
                    'interaction_pp':[1,-1,-1,1],
                }.items():
                    self.assertEqual(row[field],weighted(weights))
                weights = [-1,0,0,1] if row['direction']=='both_increase' else [0,1,-1,0]
                self.assertEqual(row['joint_pp'],weighted(weights))
                for path in [row['first_ber'],row['first_evo']]:
                    self.assertEqual(path['first_pp']+path['second_pp'],weighted(weights))

    def test_extent_and_key_comparisons(self):
        self.assertEqual(len(self.rows),90)
        self.assertEqual(len(self.axes),108)
        get = lambda phase,lo,hi,direction: next(r for r in self.rows if
            (r['phase'],r['berberine_low_uM'],r['berberine_high_uM'],r['direction']) ==
            (phase,lo,hi,direction))
        r = get('G2_M',5,30,'both_increase')
        self.assertEqual(r['joint_pp'],D('16.59'))
        self.assertEqual(r['first_evo']['first_pp'],D('38.66'))
        self.assertEqual(r['first_evo']['second_pp'],D('-22.07'))
        self.assertTrue(r['both_orders_opposing'])
        self.assertFalse(r['common_start_joint_smaller_than_both'])
        s = get('S',15,30,'ber_increase_evo_decrease')
        self.assertEqual(s['joint_pp'],D('2.35'))
        self.assertFalse(s['both_orders_opposing'])
        self.assertTrue(s['first_evo']['joint_smaller_than_both'])
        self.assertEqual(s['ber_only_from_start_pp'],D('0.37'))


if __name__ == '__main__':
    unittest.main()
