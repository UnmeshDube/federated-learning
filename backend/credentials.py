"""Local-only access key management. No key material in API responses."""
import hashlib
import os
import secrets
from pathlib import Path
from tempfile import NamedTemporaryFile


def fingerprint(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def session_key(token: str) -> str:
    return "access:" + fingerprint(token.encode())


def rotate(path: Path):
    with NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        handle.write(secrets.token_urlsafe(24).encode())
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(handle.name, path)
