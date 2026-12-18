import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from backend.service import Store, service


class ServiceTest(unittest.TestCase):
    def test_boundary(self):
        with tempfile.TemporaryDirectory() as tmp:
            site = Store(Path(tmp), 1)
            other = TestClient(service(Store(Path(tmp), 2)), base_url="http://localhost")
            client = TestClient(service(site), base_url="http://localhost")
            token = client.post("/api/login", json={
                "role": "hospital", "password": (site.root / "hospital").read_text()
            }).json()["token"]
            headers = {"Authorization": "Bearer " + token}
            self.assertEqual(other.post("/api/status", headers=headers, json={}).status_code, 401)
            client.headers.update(headers)
            self.assertIn("auc", client.post("/api/train", json={}).json())
            self.assertIn("value", client.post("/api/predict", json={"inputs": [.1]*4}).json())
            entries = client.post("/api/audit", json={}).json()
            self.assertEqual(entries[0]["event"], "Local training completed")
            self.assertEqual(set(entries[0]), {"time", "role", "event"})
            client.post("/api/logout", json={})
            self.assertEqual(client.post("/api/status", json={}).status_code, 401)
