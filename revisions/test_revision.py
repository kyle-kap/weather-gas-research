import unittest
import numpy as np
import pandas as pd
from study import read, DATA, ROOT, OUT, paths, updates, market, DAY, skill, regression
from audit import accounting, event, evaluate


class RevisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.f = read(DATA / "mex.csv")
        cls.p = read(DATA / "futures.csv")
        cls.spot = read(ROOT.parent / "reversals/inputs/gas.csv").DHHNGSP
        cls.u = updates(cls.f)

    def test_pair(self):
        z = self.u.loc["2024-01-12"]
        self.assertAlmostEqual(z.old, 240 + 1 / 6)
        self.assertAlmostEqual(z.new, 247 + 1 / 3)
        self.assertAlmostEqual(z["update"], 43 / 6)
        self.assertAlmostEqual(event(self.f).iloc[0].fixed_total, 158.5)

    def test_calendar_identity(self):
        a = accounting(self.f)
        np.testing.assert_allclose(a["rolling"], a.calendar + a["update"], atol=2e-8)
        self.assertEqual(len(a), 1970)
        self.assertEqual((a.opposite & a.material).sum(), 250)

    def test_unchanged_weather(self):
        # A forecast path indexed only by target date has no forecast news.
        f = self.f.iloc[:8].copy()
        for col in f:
            f[col] = 30 + np.arange(len(f)) + int(col[-1])
        a = accounting(f)
        self.assertTrue(a["update"].eq(0).all())
        self.assertTrue(a.calendar.eq(-6).all())

    def test_missing_forecast(self):
        f = self.f.copy()
        f.loc["2024-01-11", "KORD_min3"] = np.nan
        q = updates(f)
        self.assertTrue(q.loc["2024-01-11":"2024-01-12", "update"].isna().all())
        self.assertTrue(pd.notna(q.loc["2024-01-13", "update"]))

    def test_price_alignment(self):
        z = market(self.u, self.p, self.spot)
        self.assertEqual(len(z), 449)
        self.assertTrue(((z.index.day >= 2) & (z.index.day <= 20)).all())
        self.assertTrue((z.index - DAY).isin(self.p.index).all())
        self.assertNotIn(pd.Timestamp("2024-01-16"), z.index)
        self.assertAlmostEqual(z.loc["2024-01-12", "F1"], np.log(3.313 / 3.097))
        self.assertAlmostEqual(z.loc["2024-01-12", "early"], -3.0)
        self.assertTrue((regression(z).holm24 > 0.05).all())

    def test_no_future_conditioning(self):
        a = market(self.u, self.p, self.spot, early_only=True)
        u = self.u.copy()
        u.loc["2024-01-11":, "update"] = np.nan
        b = market(u, self.p, self.spot * 0 + 1, early_only=True)
        pd.testing.assert_frame_equal(a.loc[:"2024-01-12"], b.loc[:"2024-01-12"])
        o = evaluate(a)
        self.assertEqual(len(o), 558)
        a.loc["2024":, "F1"] += 1
        pd.testing.assert_series_equal(o.forecast, evaluate(a).forecast)

    def test_reference_separate(self):
        ref = read(DATA / "reference.csv")
        self.assertEqual(skill(self.u, ref).iloc[0].n, 1970)
        self.assertTrue((skill(self.u, ref).mae_gain > 0).all())


if __name__ == "__main__":
    unittest.main()
