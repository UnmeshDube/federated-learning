import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from backend.network import Network
from backend.service import Command, Store


class NetworkTest(unittest.TestCase):
    def test_recovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            nodes = [Network(Store(Path(tmp), i)) for i in range(6)]
            office = nodes[0]
            with patch.object(office, "contact",
                              side_effect=lambda i, msg, row: nodes[i].work(msg)):
                office("create", Command.model_validate({"rounds": 1}))
                row = office.db.entries("run:")[0]
                action = Command.model_validate({"run": row["id"]})
                for site in nodes[1:4]:
                    site("accept", action)
                nodes[3]("toggle", action)
                office.run(row)
                self.assertEqual(row["events"][0]["decision"], "no_quorum")
                nodes[3]("toggle", action)
                office.run(row)
                self.assertEqual(row["version"], 1)
                office("rollback", action)
                restored = Store(Path(tmp), 0).entries("run:")[0]
                self.assertEqual(restored["version"], 0)
                self.assertEqual(len(restored["versions"]), 2)
