import unittest
import numpy as np
from lab import camera, reconstruct, DK
from scale_uncertainty import evaluate

class ScaleTests(unittest.TestCase):
    def test_shared_scale_law(self):
        signal = camera([180,425], noise=0)
        base = reconstruct(signal, DK)[2]
        for error in [-.02, .02]:
            measured = reconstruct(signal, DK*(1+error))[2]
            np.testing.assert_allclose(measured, base/(1+error), rtol=1e-12)

    def test_repeatable_but_out_of_tolerance(self):
        row = evaluate(2)
        self.assertGreater(abs(row['bias_um']), 3.60)
        self.assertLess(row['repeatability_sd_um'], .01)
