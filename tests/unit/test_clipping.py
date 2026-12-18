import unittest
from unittest.mock import patch

from opacus.optimizers.optimizer import _generate_noise
from pydantic import ValidationError

from backend.service import Command
from hospital.datasets.cohorts import split
from hospital.training import fit
from ml.catalog import build, dataset, vector


class ClipTest(unittest.TestCase):
    def test_noise_to_bound_ratio(self):
        model = "Readmission"
        state = vector(build(model))
        data = dataset(split(42, 0, 500)[0], model)
        for bound in (.5, 1.):
            with patch("opacus.optimizers.optimizer._generate_noise",
                       wraps=_generate_noise) as generate:
                fit(model, state, data, 1, noise=1.5, clip=bound)
                self.assertGreater(generate.call_count, 0)
                for call in generate.call_args_list:
                    self.assertAlmostEqual(call.kwargs["std"] / bound, 1.5)
        for bound in (0, 1.01):
            with self.assertRaises(ValidationError):
                Command.model_validate({"clip": bound})
