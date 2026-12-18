"""Regression tests for the named modified van Genuchten model."""

import tempfile
import unittest
from pathlib import Path

import numpy as np

from unsatfit import Fit


class TestModifiedVG(unittest.TestCase):
    def test_boundary_and_published_formula(self):
        # Ikezoe et al. (2026), 10.34467/jssoilphysics.163.0_3, Eq. 4/Table 2.
        qs, qr, a, n, ks, p = 0.7022, 0, 2.0654, 1.092, 5246, 0.5
        m = 1 - 1 / n

        for hs in (0.05, 2.0):
            with self.subTest(hs=hs):
                h = np.array([np.nextafter(hs, 0.0), hs,
                              np.nextafter(hs, np.inf), 3.0])
                vg_params = [qs, qr, a, m, ks, p, 1, 2]
                named = Fit()
                named.set_model("mvg")
                params = vg_params[:4] + [hs] + vg_params[4:]
                got = named.f_hk(params, h)
                self.assertAlmostEqual(got[0], ks, places=8)
                self.assertAlmostEqual(got[1], ks, places=8)
                self.assertAlmostEqual(got[2], ks, places=8)

                s = (1 + (a * h)**n)**(-m)
                at_entry = (1 + (a * hs)**n)**(-m)
                f = lambda x: (1 - x**(1 / m))**m
                expected = np.where(h < hs, ks,
                                    ks * (s / at_entry)**p *
                                    ((1 - f(s)) / (1 - f(at_entry)))**2)
                np.testing.assert_allclose(got, expected, rtol=1e-12)
                generic = Fit()
                generic.set_model("vg")
                generic.modified_model(hs)
                np.testing.assert_allclose(got, generic.f_hk(vg_params, h), rtol=1e-12)

    def test_fixed_air_entry_survives_save_load(self):
        hs = 2.0
        params = [0.7022, 0, 2.0654, 1 - 1 / 1.092, hs, 5246, 0.5, 1, 2]
        named = Fit()
        named.set_model("mvg", const=[[i, x] for i, x in enumerate(params, 1)])
        named.ht_only = False
        h = np.array([1.9, hs, 3.0])
        with tempfile.TemporaryDirectory() as folder:
            filename = str(Path(folder) / "model.inp")
            named.save_input(filename)
            restored = Fit()
            restored.load_input(filename)
            self.assertEqual(restored.parameters["hs"], hs)
            np.testing.assert_allclose(restored.f_hk([], h), named.f_hk([], h))
            np.testing.assert_allclose(restored.f_ht([], h), named.f_ht([], h))
            material = Path(folder) / "Mater.in"
            restored.save_mater(str(material))
            self.assertGreater(material.stat().st_size, 0)

    def test_zero_hs_is_standard_vg(self):
        h = np.array([0, 0.05, 2.0, 3.0, 50.0])
        params = [0.7022, 0, 2.0654, 1 - 1 / 1.092, 5246, 0.5, 1, 2]
        standard = Fit()
        standard.set_model("vg")
        named = Fit()
        named.set_model("mvg")
        np.testing.assert_allclose(named.f_hk(params[:4] + [0] + params[4:], h),
                                   standard.f_hk(params, h), rtol=1e-12)


if __name__ == "__main__":
    unittest.main()
