import unittest
from credit_spread_stress import run


class TestTool(unittest.TestCase):
    def base(self, **extra):
        d=dict(continuous_base_rate=.03,instruments=[dict(id='A',continuous_spread=.02,cashflows=[dict(years=2,amount=100)])],scenarios=[dict(rate_bp=100,spread_bp=100)]);d.update(extra);return d
    def test_distinction(self):
        r=run(self.base())['scenarios'][0]['portfolio_pnl'];self.assertAlmostEqual(r['rate_only_pnl'],r['spread_only_pnl'])
    def test_interaction(self):
        r=run(self.base())['scenarios'][0]['portfolio_pnl'];self.assertAlmostEqual(r['combined_pnl'],r['rate_only_pnl']+r['spread_only_pnl']+r['interaction_pnl'])
        self.assertGreater(r['interaction_pnl'],0)
    def test_zero_shock(self):
        r=run(self.base(scenarios=[{}]))['scenarios'][0]['portfolio_pnl'];self.assertEqual(r['combined_pnl'],0)
    def test_spread_only(self):
        r=run(self.base(scenarios=[dict(spread_bp=100)]))['scenarios'][0]['portfolio_pnl'];self.assertEqual(r['rate_only_pnl'],0);self.assertLess(r['spread_only_pnl'],0)
    def test_quantity(self):
        d=self.base();p=run(d)['base_value'];d['instruments'][0]['quantity']=3;self.assertAlmostEqual(run(d)['base_value'],3*p)
    def test_duplicate(self):
        d=self.base();d['instruments']*=2
        with self.assertRaises(ValueError):run(d)
    def test_bad_flow(self):
        d=self.base();d['instruments'][0]['cashflows'][0]['years']=0
        with self.assertRaises(ValueError):run(d)


if __name__ == "__main__":
    unittest.main()
