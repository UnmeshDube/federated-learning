import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from backend.network import Network
from backend.registry import register, roster
from backend.service import Store, service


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

    def test_admin_enrollment(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Store(Path(tmp), 0)
            client = TestClient(service(db, Network(db)), base_url="http://localhost")
            for role, code in [("viewer", 403), ("admin", 200)]:
                token = client.post("/api/login", json={
                    "role": role, "password": (db.root / role).read_text()}).json()["token"]
                result = client.post("/api/register", json={"name": "Research site"},
                                     headers={"Authorization": "Bearer " + token})
                self.assertEqual(result.status_code, code)
            self.assertEqual(client.get("/api/info").json()["names"][-1], "Research site")

    def test_invalid_slots(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name, size in [("City General Hospital", 500), ("X", 500), ("Test", 501)]:
                with self.assertRaises(ValueError):
                    register(Path(tmp), name, size)
