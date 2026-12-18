"""Regression tests for AIC and AICc with retention and conductivity data."""

import unittest
from pathlib import Path

import numpy as np

from unsatfit import Fit


CLAY = Path(__file__).resolve().parents[1] / "docs" / "sample" / "clay2362"


class TestFitAICc(unittest.TestCase):
    def check_retention_and_conductivity_aicc(self, sparse):
        h_t, theta = np.loadtxt(CLAY / "swrc.csv", delimiter=",", skiprows=1, unpack=True)
        h_k, conductivity = np.loadtxt(CLAY / "hcc.csv", delimiter=",", skiprows=1, unpack=True)
        if sparse:
            indices = [0, (h_k.size - 1) // 2, h_k.size - 1]
            h_k, conductivity = h_k[indices], conductivity[indices]

        fit = Fit()
        fit.swrc = (h_t, theta)
        fit.unsat = (h_k, conductivity)
        wrf = fit.get_wrf_vg()
        fit.set_model("VG", const=[wrf, "r=2"])
        fit.ini = ((max(conductivity),), (1, 2, 4, 6))
        fit.b_p = (-1, 6)
        fit.b_ks = (0.95 * max(conductivity), 2 * max(conductivity) * max(1, min(h_k)**2))
        fit.optimize()

        self.assertTrue(fit.success)
        k = fit.fitted.size
        self.assertEqual(k, 2)
        np.testing.assert_allclose(fit.aic_ht, theta.size * np.log(fit.mse_ht) + 2 * k)
        np.testing.assert_allclose(fit.aicc_ht, fit.aic_ht + 12 / (theta.size - 3))
        np.testing.assert_allclose(fit.aic_ln_hk, conductivity.size * np.log(fit.mse_ln_hk) + 2 * k)
        if sparse:
            self.assertEqual(conductivity.size, k + 1)
            self.assertIsNone(fit.aicc_ln_hk)
        else:
            np.testing.assert_allclose(fit.aicc_ln_hk,
                                       fit.aic_ln_hk + 12 / (conductivity.size - 3))
        self.assertEqual(fit.aicc_ln_h, fit.aicc_ln_hk)

    def test_retention_and_conductivity_aicc(self):
        self.check_retention_and_conductivity_aicc(sparse=False)

    def test_sparse_conductivity_aicc_is_undefined(self):
        self.check_retention_and_conductivity_aicc(sparse=True)


if __name__ == "__main__":
    unittest.main()
