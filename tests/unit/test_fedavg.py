import unittest

try:
    from federation.aggregation.fedavg import Update, decide
except ModuleNotFoundError:
    from fedavg import Update, decide


class RoundTests(unittest.TestCase):
    def setUp(self):
        self.counts = {"A": 400, "B": 600, "C": 800, "D": 1000, "E": 1200}
        self.rows = [Update(s, "r1", (x,)) for s, x in
                     zip("ABD", (.10, .05, -.02))]

    def simulate(self, rows, check=lambda old, new: True):
        return decide((.4,), "r1", self.counts, rows, check)

    def test_registered_counts_and_retry(self):
        result = self.simulate(self.rows + self.rows)
        self.assertAlmostEqual(result.state[0], .425)
        self.assertEqual(result.shares, {"A": .2, "B": .3, "D": .5})
        self.assertFalse(result.rejected)

    def test_rejections_preserve_base(self):
        rows = self.rows[:2] * 2 + [
            Update("C", "stay", (.1,)), Update("D", "r1", (float("nan"),)),
            Update("E", "r1", (1., 2.)), Update("X", "r1", (.1,)),
            Update("A", "r1", (.2,))]
        result = self.simulate(rows, lambda *_: self.fail())
        self.assertEqual(result.reason, "no_quorum")
        self.assertEqual(result.state, (.4,))
        self.assertEqual(result.rejected, ("wrong_assignment", "invalid_delta",
                                           "invalid_delta", "uninvited", "conflict"))

    def test_whole_vector_cap(self):
        result = decide((0., 0.), "r", {"A": 1}, [Update("A", "r", (3., 4.))],
                        lambda *_: True)
        self.assertAlmostEqual(result.state[0], .6)
        self.assertAlmostEqual(result.state[1], .8)

    def test_failed_validation(self):
        result = self.simulate(self.rows, lambda old, new: new[0] < old[0])
        self.assertEqual(result.reason, "validation_failed")
        self.assertEqual(result.state, (.4,))
