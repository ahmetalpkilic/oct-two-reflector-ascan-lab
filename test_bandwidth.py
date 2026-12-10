import unittest
import numpy as np
from bandwidth import profile, width_k, valley_dip


class BandwidthTest(unittest.TestCase):
    def test_single_surface_gaussian_width(self):
        z, amp = profile(40, surfaces=(185.,))
        inside = z[amp >= .5]
        self.assertAlmostEqual(inside[-1]-inside[0], 4*np.log(2)/width_k(40),
                               delta=2*(z[1]-z[0]))

    def test_resolution_crossing(self):
        self.assertEqual(valley_dip(*profile(20)), 0)
        self.assertLess(valley_dip(*profile(36)), .2)
        self.assertGreater(valley_dip(*profile(37)), .2)
