from pathlib import Path

from fastapi.testclient import TestClient

from backend.service import Store, service


def test_role_key_rotation(tmp_path: Path):
    site = Store(tmp_path, 1)
    client = TestClient(service(site), base_url="http://localhost")
    key = site.root / "hospital"
    old = key.read_text()
    credentials = {"role": "hospital", "password": old}
    token = client.post("/api/login", json=credentials).json()["token"]
    assert token.encode() not in site.path.read_bytes()
    client.headers["Authorization"] = "Bearer " + token
    assert client.post("/api/rotate", json={"current": "wrong"}).status_code == 403
    assert client.post("/api/rotate", json={"current": old}).json() == {"rotated": True}
    assert client.post("/api/status", json={}).status_code == 401
    assert client.post("/api/login", json=credentials).status_code == 401
    credentials["password"] = key.read_text()
    assert client.post("/api/login", json=credentials).status_code == 200
