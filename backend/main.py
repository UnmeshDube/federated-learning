"""CPU demo launcher. One process per site. Use Ctrl+C to stop the group."""
import os
import subprocess
import sys
from pathlib import Path


def main():
    # Keep CPU thread pools bounded before importing torch, scipy or numpy.
    for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[variable] = "1"
    root = Path(".local")
    if len(sys.argv) == 1:
        from backend.registry import roster
        from backend.transport import provision

        if not (root / "tls").exists():
            provision(root)
        children = []
        try:
            for site in range(6):
                children.append(subprocess.Popen(
                    [sys.executable, "-m", "backend.main", str(site)]))
            while children[0].poll() is None:
                while len(children) < len(roster(root)[0]):
                    slot = len(children)
                    if not (root / 'tls' / str(slot)).exists():
                        provision(root, [slot])
                    children.append(subprocess.Popen(
                        [sys.executable, '-m', 'backend.main', str(slot)]))
                try:
                    children[0].wait(timeout=2)
                except subprocess.TimeoutExpired:
                    continue
        except KeyboardInterrupt:
            pass
        finally:
            for child in children:
                if child.poll() is None:
                    child.terminate()
        return
    import uvicorn

    from backend.network import Network
    from backend.service import Store, service
    from backend.transport import serve

    site = int(sys.argv[1])
    db = Store(root, site)
    network = Network(db)
    if site:
        serve(network.internal, root / "tls" / str(site), 9310 + site)
    host = "0.0.0.0" if os.getenv("DEMO_CONTAINER") == "1" else "127.0.0.1"
    uvicorn.run(service(db, network), host=host, port=9210 + site, access_log=False)


if __name__ == "__main__":
    main()
