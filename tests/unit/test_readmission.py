import unittest

try:
    from hospital.datasets.cohorts import validation_cases
except ModuleNotFoundError:
    from cohorts import validation_cases
try:
    from ml.tasks.readmission import ZERO, Hospital, passes, scores, tensors
except ModuleNotFoundError:
    from readmission import ZERO, Hospital, passes, scores, tensors


class TrainingTests(unittest.TestCase):
    def test_paired_start_and_replay(self):
        site = Hospital(42, 0, 500)
        change = site.update(ZERO, "one")
        self.assertEqual(change, Hospital(42, 0, 500).update(ZERO, "one"))
        self.assertNotEqual(change.delta, ZERO)
        local, shared = site.evaluate(change.delta)
        self.assertIsNotNone(local)
        self.assertEqual(local, shared)

    def test_validation_and_reporting(self):
        data = tensors(validation_cases(99))
        self.assertTrue(passes(data, ZERO, ZERO))
        self.assertFalse(passes(data, ZERO, (10.,) * 5))
        metrics = scores(data, ZERO)
        assert metrics is not None
        self.assertEqual(metrics["auc"], .5)
        self.assertEqual(metrics["brier"], .25)
        self.assertIsNone(scores(tensors(validation_cases(99)[:4]), ZERO))
