import unittest
import numpy as np
import pandas as pd
from reversal import panel,inputs,annual,fit,contributions,BASE,CLOCKS
from legs import classify,legs


class ReversalTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p,cls.w = inputs()
        cls.d = panel(cls.p,cls.w)

    def test_clocks(self):
        z = self.d.loc['2024-01-16']
        self.assertEqual(z.before,self.w.loc['2024-01-11'])
        self.assertEqual(z.yesterday,self.w.loc['2024-01-15'])
        self.assertAlmostEqual(z.r,np.log(3.25/13.20))

    def test_no_outcome_in_predictors(self):
        p,w = self.p.copy(),self.w.copy()
        p.loc['2024-01-16':] *= 3
        w.loc['2024-01-12':] += 10
        cols = BASE+['before']
        pd.testing.assert_frame_equal(panel(p,w).loc[:'2024-01-16',cols],
                                      self.d.loc[:'2024-01-16',cols])

    def test_exact_accounting(self):
        table = legs(self.d)
        for k in CLOCKS:
            b = fit(self.d,[k]).params[k]
            self.assertAlmostEqual(contributions(self.d,k).sum(),b)
            for _,s in table[table.clock==k].groupby('threshold'):
                self.assertEqual(s.n.sum(),4503)
                self.assertAlmostEqual(s.beta.sum(),b)

    def test_crossings(self):
        state = classify(self.d)
        self.assertEqual(state.loc['2024-01-12'],'entry')
        self.assertEqual(state.loc['2024-01-16'],'exit')
        self.assertEqual((state=='exit').sum(),12)

    def test_frozen_coefficients(self):
        o = annual(self.d)
        self.assertEqual(len(o),3279)
        z = self.d.copy()
        z.loc['2025':,'r'] = 0
        pd.testing.assert_frame_equal(o.filter(like='pred_'),annual(z).filter(like='pred_'))

    def test_matching_vintage(self):
        old = pd.read_csv('baseline/inputs/prices.csv',index_col=0,parse_dates=True).fred.dropna()
        pd.testing.assert_series_equal(self.p.loc['2021':],old,check_names=False)


if __name__=='__main__':
    unittest.main()
