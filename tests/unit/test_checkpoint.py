import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path

from hospital.training import initialize, reserve, snapshot


class CheckpointTests(unittest.TestCase):
    def test_replay_and_concurrent_spending(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "site.db"
            initialize(path)
            with ThreadPoolExecutor(max_workers=3) as pool:
                costs = list(pool.map(lambda _: reserve(path, 2, 1.5), range(3)))
            self.assertEqual(len(set(costs)), 3)
            self.assertEqual(snapshot(path)["mechanisms"], [[1.5, .05, 6]])
            with closing(sqlite3.connect(path)) as db, db:
                db.execute("UPDATE ledger SET history='[]'")
            with self.assertRaises(ValueError):
                snapshot(path)
            with self.assertRaises(ValueError):
                reserve(path, 2, 1.5)
