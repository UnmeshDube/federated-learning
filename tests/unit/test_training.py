import tempfile
import unittest
from pathlib import Path

from hospital.datasets.cohorts import split
from hospital.training import fit, initialize, reserve
from ml.catalog import build, dataset, vector


class PrivacyTests(unittest.TestCase):
    def test_durable_reservation(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ledger.db"
            initialize(path)
            first = reserve(path, 2, 1.5)
            with self.assertRaises(ValueError):
                reserve(path, 2, 1.5, first)
            self.assertGreater(reserve(path, 2, 1.5), first)

    def test_private_update(self):
        model = "Stay MLP"
        data = dataset(split(42, 0, 500)[0], model)
        state = vector(build(model))
        self.assertNotEqual(state, fit(model, state, data, 2, 1.5))
