from pathlib import Path
import tempfile
import unittest
from main import demo, features, fit


class TestClassifier(unittest.TestCase):
    def test_host(self):
        self.assertEqual(features("https://[::1]/")[4], 1)
        self.assertEqual(features("docs.invalid/a")[4], 0)

    def test_training(self):
        with tempfile.TemporaryDirectory() as folder:
            rows = list(demo())
            report = fit(rows + rows, Path(folder))
            self.assertEqual(report["train_rows"] + report["test_rows"], 64)
            self.assertEqual(len(report["confusion_matrix"]), 4)

    def test_empty(self):
        with self.assertRaises(ValueError):
            fit([], Path("."))