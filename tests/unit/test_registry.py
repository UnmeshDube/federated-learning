import tempfile
import unittest
from pathlib import Path

from backend.registry import register, roster
from backend.service import Store


class EnrollmentTests(unittest.TestCase):
    def test_immutable_slots(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for i in range(6, 11):
                self.assertEqual(register(root, f"Demo {i}", 625), i)
            self.assertEqual(len(roster(root)[1]), 10)
            site = Store(root, 10)
            self.assertEqual(len(site.data("Stay")[0][0]), 500)
            with self.assertRaises(ValueError):
                register(root, "Overflow", 500)

    def test_invalid_slots(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name, size in [("City General Hospital", 500), ("X", 500), ("Test", 501)]:
                with self.assertRaises(ValueError):
                    register(Path(tmp), name, size)
