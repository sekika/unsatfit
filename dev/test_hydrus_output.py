"""Regression tests for HYDRUS input and template output."""

import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from unsatfit._hydrus import save_input, save_template


class TestHydrusOutput(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = Path(self.folder.name) / "output"
        self.path.write_text("existing content\n")
        self.model = SimpleNamespace(
            model_name="custom",
            model={"custom": {"param": ["theta", "fixed", "conductivity"]}},
            ht_only=True,
            param_ht=["theta"],
            param_const=["fixed"],
            value_const=[2],
            fitted=[1],
            param=["theta", "conductivity"],
        )

    def test_template_failure_preserves_existing_file(self):
        self.model.model["custom"]["param"] = ["theta", None]
        with self.assertRaises(TypeError):
            save_template(self.model, self.path)
        self.assertEqual(self.path.read_text(), "existing content\n")

    def test_template_output(self):
        save_template(self.model, self.path)
        self.assertEqual(self.path.read_text(),
                         "ptf #\ncustom\n# theta      #\n# fixed      #\n"
                         "# conductivity #\n")

    def test_missing_conductivity_preserves_existing_file(self):
        with self.assertRaises(SystemExit):
            save_input(self.model, self.path)
        self.assertEqual(self.path.read_text(), "existing content\n")

    def test_missing_constant_preserves_existing_file(self):
        self.model.ht_only = False
        self.model.value_const = []
        with self.assertRaises(KeyError):
            save_input(self.model, self.path)
        self.assertEqual(self.path.read_text(), "existing content\n")

    def test_input_output_for_both_fitting_modes(self):
        save_input(self.model, self.path, hc_param=[3])
        self.assertEqual(self.path.read_text(), "custom\n1\n2\n3\n")
        self.model.ht_only = False
        self.model.fitted = [1, 3]
        save_input(self.model, self.path)
        self.assertEqual(self.path.read_text(), "custom\n1\n2\n3\n")


if __name__ == "__main__":
    unittest.main()
