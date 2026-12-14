import unittest
from spacer_validation import evaluate, measured_gap

class SpacerTests(unittest.TestCase):
    def test_held_out_acceptance(self):
        rows = evaluate()
        self.assertNotIn(200, [r['truth_um'] for r in rows])
        self.assertTrue(all(abs(r['corrected_um']-r['truth_um']) < 3.596484375 for r in rows))
        self.assertGreater(abs(rows[1]['raw_um']-245), 3.596484375)

    def test_reference_uncertainty_transfers(self):
        for exact, biased in zip(evaluate(), evaluate(2)):
            self.assertAlmostEqual(biased['corrected_um']/exact['corrected_um'], 1.01)

    def test_scale_law(self):
        self.assertAlmostEqual(measured_gap(245, .02)*1.02, measured_gap(245, 0))
