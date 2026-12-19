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


def test_demo_login_only_on_creation(tmp_path, monkeypatch):
    monkeypatch.setenv("DEMO_ACCESS_KEY", "123")
    for site in (0, 1, 6):
        store = Store(tmp_path, site)
        client = TestClient(service(store), base_url="http://localhost")
        for role in (["hospital"] if site else ["admin", "researcher", "viewer"]):
            credentials = {"role": role, "password": "123"}
            assert client.post("/api/login", json=credentials).status_code == 200
    key = tmp_path / "6" / "hospital"
    key.write_text("replacement")
    Store(tmp_path, 6)
    assert key.read_text() == "replacement"
    monkeypatch.setenv("DEMO_ACCESS_KEY", "")
    office = Store(tmp_path / "other", 0)
    assert len({(office.root / role).read_text() for role in ("admin", "viewer")}) == 2
