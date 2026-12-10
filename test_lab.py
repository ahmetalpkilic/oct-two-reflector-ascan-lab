import unittest
import numpy as np
from lab import camera, reconstruct, DK, N

class DepthTests(unittest.TestCase):
    def test_off_grid_recovery(self):
        for truth in ([180,425],[90,375],[340,620]):
            z, _, peaks = reconstruct(camera(truth), DK)
            np.testing.assert_allclose(peaks, truth, atol=z[1]/2)

    def test_calibration_error(self):
        _, _, peaks = reconstruct(camera([180,425]), 1.05*DK)
        np.testing.assert_allclose(peaks, np.array([180,425])/1.05, atol=np.pi/(2*N*DK*1.05))

    def test_flat_fields(self):
        from lab import SOURCE
        np.testing.assert_allclose(camera([0,0],noise=0), 1000*SOURCE*(1+.12+.075)**2)
