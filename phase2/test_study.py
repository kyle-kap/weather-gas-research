import unittest
import numpy as np
import pandas as pd
from study import panel, fit, design, load, LAGS


class StudyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a,cls.w = panel()

    def test_replication(self):
        train,test = self.a.iloc[:984],self.a.iloc[984:]
        self.assertEqual(len(test),246)
        model = fit(train,'simple',['trail'])
        self.assertAlmostEqual(model.params.trail,-.00159346,7)
        self.assertAlmostEqual(model.pvalues.trail,.11074,4)
        self.assertAlmostEqual(model.predict(design(test,['trail'])).corr(test.simple),.0330,4)
        self.assertAlmostEqual(model.resid.pow(2).max()/model.ssr,.543357,5)

    def test_holiday(self):
        x = self.a.loc['2024-01-16']
        self.assertEqual(x.gap,4)
        self.assertAlmostEqual(x.simple,3.25/13.2-1)
        for i,lag in enumerate(LAGS,1):
            self.assertEqual(x[lag],self.w.seasonal.loc[pd.Timestamp('2024-01-16')-pd.Timedelta(days=i)])

    def test_season(self):
        t = load('temperature.csv').loc[:'2020']
        jan = t[(t.index.month==1)&(t.index.day==11)]
        self.assertAlmostEqual(self.w.normal.loc['2024-01-11'],(18.33-jan).clip(lower=0).values.mean())
        self.assertAlmostEqual(self.w.normal.loc['2024-02-29'],
                               (self.w.normal.loc['2024-02-28']+self.w.normal.loc['2024-03-01'])/2)

    def test_source(self):
        q = load('prices.csv')
        self.assertEqual(q.fred.count(),1249)
        self.assertTrue(q.fred.equals(q.eia))
        np.testing.assert_allclose(self.a.log,np.log1p(self.a.simple))


if __name__=='__main__':
    unittest.main()
