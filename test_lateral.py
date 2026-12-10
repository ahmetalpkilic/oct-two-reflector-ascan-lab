import unittest
import numpy as np
from lateral import X, WAVELENGTH, SIGMA_NA, pupil_response, fwhm, measure, scan

class LateralTests(unittest.TestCase):
    def test_analytic_gaussian_width(self):
        for beta in (0.,1.,3.):
            predicted = WAVELENGTH*np.sqrt(np.log(2)*(1+beta**2))/(np.pi*SIGMA_NA)
            self.assertAlmostEqual(fwhm(X,abs(pupil_response(beta)))/predicted,1.,delta=.003)

    def test_correction_restores_pair(self):
        bad,good=measure(3.),measure(0.)
        # Coherent lobes can give a false impression of successful resolution.
        self.assertGreater(abs(bad['feature_separation_um']-12.),.5)
        self.assertGreater(good['valley_dip'],.2)
        self.assertAlmostEqual(good['feature_separation_um'],12.,delta=.5)
        self.assertAlmostEqual(bad['isolated_axial_fwhm_um'],good['isolated_axial_fwhm_um'],delta=.02)

    def test_phase_sign_and_depth_ground_truth(self):
        np.testing.assert_allclose(abs(pupil_response(3)),abs(pupil_response(-3)),atol=1e-14)
        x,z,b=scan(0)
        for depth in (180.,425.):
            region=abs(z-depth)<15
            recovered=z[region][np.argmax(b[region,np.argmin(abs(x-6))])]
            self.assertLess(abs(recovered-depth),1.8)
