import unittest

from hospital.datasets.cohorts import split
from hospital.training import fit
from ml.catalog import build, dataset, vector


class ProfileTest(unittest.TestCase):
    def test_profiles(self):
        original, held = split(42, 0, 500)
        iid, other = split(42, 0, 500, iid=True)
        self.assertNotEqual(original, iid)
        self.assertEqual(len(held), len(other))
        self.assertEqual(iid, split(42, 0, 500, iid=True)[0])

    def test_learning_rate(self):
        state = vector(build("Readmission"))
        data = dataset(split(42, 0, 500)[0], "Readmission")
        high = fit("Readmission", state, data, 1)
        low = fit("Readmission", state, data, 1, rate=.05)
        self.assertAlmostEqual(high[-1], 2 * low[-1])
