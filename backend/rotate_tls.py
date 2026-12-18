"""Offline demo PKI renewal. Only the internal TLS directory changes."""
import secrets
import socket
import ssl
from pathlib import Path
from tempfile import TemporaryDirectory

from backend.registry import roster
from backend.transport import provision


def renew(root: Path):
    active = root / "tls"
    if not active.is_dir() or active.is_symlink():
        raise RuntimeError("missing local certificate directory")
    sites = range(1, len(roster(root)[0]))
    for port in (*range(9210, 9221), *range(9311, 9321)):
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", port))
    previous = root / ("retired-" + secrets.token_hex(8))
    with TemporaryDirectory(dir=root) as tmp:
        stage = Path(tmp)
        provision(stage, sites)
        for site in sites:
            folder = stage / "tls" / str(site)
            for role in ("office", "hospital"):
                ctx = ssl.create_default_context(cafile=str(folder / (role + ".crt")))
                ctx.load_cert_chain(folder / (role + ".pem"), folder / (role + ".key"))
        active.rename(previous)
        try:
            (stage / "tls").rename(active)
        except OSError:
            previous.rename(active)
            raise
    return previous


if __name__ == "__main__":
    renew(Path(".local"))
