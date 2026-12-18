import unittest
from unittest.mock import patch

try:
    from analytics.comparison import compare
except ModuleNotFoundError:
    from compare import compare


class ComparisonTests(unittest.TestCase):
    def test_replay(self):
        report = compare(42, rounds=2)
        self.assertEqual(report["sites"], compare(42, rounds=2)["sites"])
        self.assertEqual(sum(report["training_counts"].values()), 4000)
        self.assertEqual(report["missing"], 0)
        self.assertEqual(report["decisions"], ["accepted"] * 2)

    @patch(compare.__module__ + ".passes", return_value=False)
    def test_rejection_keeps_initial_model(self, _check):
        report = compare(42, rounds=2)
        self.assertEqual(report["decisions"], ["validation_failed"] * 2)
        for site in report["sites"].values():
            self.assertEqual(site["fedavg"]["auc"], .5)

    def test_missing_scores(self):
        report = compare(42, sizes=(20, 20), rounds=1)
        self.assertEqual(report["missing"], 2)
        self.assertIsNone(report["mean_change"])

    def test_invalid_settings(self):
        with self.assertRaises(ValueError):
            compare(42, probability=0)
