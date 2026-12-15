import unittest
from acceptance_margin import budget, TOL
from spacer_validation import evaluate

class AcceptanceTests(unittest.TestCase):
    def test_bound_matches_endpoints(self):
        for r, lo, hi in zip(budget(.5), evaluate(-.5), evaluate(.5)):
            actual = max(abs(lo['corrected_um']-r['truth_um']), abs(hi['corrected_um']-r['truth_um']))
            self.assertAlmostEqual(actual, r['worst_abs_error_um'])
    def test_nominal_pass_is_not_robust_pass(self):
        self.assertTrue(all(r['margin_um'] >= 0 for r in budget(0)))
        self.assertTrue(any(r['margin_um'] < 0 for r in budget(.5)))
    def test_threshold(self):
        for r in budget():
            b = r['max_reference_bound_um']
            matched = next(x for x in budget(b) if x['truth_um'] == r['truth_um'])
            self.assertAlmostEqual(matched['worst_abs_error_um'], TOL)
