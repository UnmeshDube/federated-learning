import unittest

try:
    from hospital.datasets.cohorts import (
        SIZES,
        Episode,
        episodes,
        split,
        validation_cases,
    )
except ModuleNotFoundError:
    from cohorts import SIZES, Episode, episodes, split, validation_cases


class CohortTests(unittest.TestCase):
    def test_partition(self):
        for site, size in enumerate(SIZES):
            train, test = split(42, site, size)
            self.assertEqual(len(train), size * 4 // 5)
            self.assertCountEqual(train + test, episodes(42, site, size))
            self.assertEqual((train, test), split(42, site, size))

    def test_validation_stream(self):
        cases = validation_cases(42)
        self.assertEqual(len(cases), 1000)
        self.assertNotEqual(cases[:200], list(episodes(42, 0, 200)))

    def test_discharge_contract(self):
        row = Episode(59, 12, 5, 1, 6, 30)
        self.assertEqual(row.readmission(), ((.5, 1., .1, .25), 1))
        self.assertEqual(row._replace(return_day=31).readmission()[1], 0)
