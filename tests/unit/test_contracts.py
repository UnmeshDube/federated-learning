import unittest

from backend.contracts import allowed_request, filter_reply


class ContractTests(unittest.TestCase):
    def test_minimal_responses(self):
        reply = {"token": "a"*64, "delta": [0.]*5, "epsilon": 0}
        self.assertEqual(filter_reply("train", reply, 5), reply)
        for bad in (None, {}, {"error": "unexpected payload"}, {**reply, "row": 1},
                    {**reply, "delta": None}, {**reply, "epsilon": float("nan")},
                    {**reply, "delta": [float("inf")]*5}):
            self.assertEqual(filter_reply("train", bad, 5), {"error": "Invalid"})

    def test_unexpected_fields(self):
        self.assertTrue(allowed_request({"action": "ping"}))
        self.assertFalse(allowed_request({"action": "ping", "extra": 0}))
