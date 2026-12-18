import unittest

from hospital.datasets.cohorts import split
from ml.catalog import MODELS, build, dataset, evaluate, validation, vector


class CatalogTest(unittest.TestCase):
    def test_all_models(self):
        train, test = split(42, 0, 500)
        for model in MODELS:
            state = vector(build(model))
            self.assertEqual(len(state), 49 if model.endswith("MLP") else 5)
            self.assertEqual(vector(build(model, state)), state)
            self.assertGreater(validation(model, state), 0)
            result = evaluate(model, build(model), dataset(train, model), dataset(test, model))
            self.assertIn("MAE days" if model.startswith("Stay") else "auc", result)

    def test_admission_excludes_stay(self):
        row = split(42, 1, 500)[0][0]
        x, _ = dataset([row, row._replace(days=60)], "Stay")
        self.assertTrue(x[0].equal(x[1]))
