import unittest
import numpy as np
from calibration import experiment


class CalibrationTest(unittest.TestCase):
    def test_scale_and_deep_peak_width(self):
        wrong, span, corrected = experiment().values()
        gap = lambda row: np.diff(row[2]).item()
        self.assertAlmostEqual(gap(wrong)*1.05, gap(span))
        self.assertLess(abs(gap(corrected)-245), corrected[0][1])
        def half_height_bins(row):
            z, amplitude, _ = row
            peak = amplitude[(z>380) & (z<470)]
            return np.count_nonzero(peak >= peak.max()/2)
        self.assertLess(half_height_bins(corrected), half_height_bins(span))
