import sqlite3
import tempfile
import unittest
from pathlib import Path

from hospital.datasets.cohorts import split
from hospital.training import fit, initialize, reserve, snapshot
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

    def test_reservation_survives_without_reply(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ledger.db"
            initialize(path)
            cost = reserve(path, 3, 1.5)
            self.assertEqual(snapshot(path)["epsilon"], cost)
            with sqlite3.connect(path) as db:
                db.execute("UPDATE ledger SET history='[[1, 0, 50]]'")
            db.close()
            with self.assertRaises(ValueError):
                reserve(path, 3, 1.5)

    def test_private_update(self):
        model = "Stay MLP"
        data = dataset(split(42, 0, 500)[0], model)
        state = vector(build(model))
        self.assertNotEqual(state, fit(model, state, data, 2, 1.5))
