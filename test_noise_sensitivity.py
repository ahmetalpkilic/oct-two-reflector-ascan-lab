import unittest
from noise_sensitivity import evaluate

class NoiseTests(unittest.TestCase):
    def test_clean_gap_and_assignment(self):
        result = evaluate(0, trials=5)
        self.assertEqual(result['accepted'], 5)
        self.assertLess(result['assigned_gap_rmse_um'], .5)

    def test_seeded_reproducibility(self):
        self.assertEqual(evaluate(300, trials=20), evaluate(300, trials=20))

    def test_noise_can_break_assignment(self):
        result = evaluate(1000)
        self.assertGreater(result['assignment_failures'], 100)
        self.assertLess(result['accepted'], 100)
