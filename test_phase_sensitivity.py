import unittest
import numpy as np
from lateral import scan, measure
from phase_sensitivity import accepted

class PhaseTests(unittest.TestCase):
    def test_periodic_camera_and_reconstruction(self):
        for beta in (0.,3.):
            np.testing.assert_allclose(scan(beta,0)[2],scan(beta,2*np.pi)[2],atol=1e-10)

    def test_destructive_interference_at_midpoint(self):
        x,z,b0=scan(0.,0.)
        _,_,bpi=scan(0.,np.pi)
        iz,ix=np.argmin(abs(z-425)),np.argmin(abs(x))
        self.assertLess(bpi[iz,ix],b0[iz,ix]*.001)

    def test_ideal_pair_across_phase_and_false_valley(self):
        for phase in np.linspace(0,2*np.pi,13):
            self.assertTrue(accepted(measure(0.,phase)))
        self.assertFalse(accepted(measure(3.,0.)))
