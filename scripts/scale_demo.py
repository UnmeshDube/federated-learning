"""Run only against an isolated ten-site synthetic demo after enrollment."""
import json
import time
from pathlib import Path

import httpx


def login(site):
    client = httpx.Client(base_url=f"http://127.0.0.1:{9210+site}/api/",
                          timeout=60, trust_env=False)
    role = "hospital" if site else "admin"
    key = Path(f".local/{site}/{role}").read_text()
    token = client.post("login", json={"role": role, "password": key}).raise_for_status()
    client.headers["Authorization"] = "Bearer " + token.json()["token"]
    return client


def trial(clients, roster, seed, fault=""):
    def office(action, **body):
        return clients[0].post(action, json=body).raise_for_status().json()

    before = {r["id"] for r in office("status")["runs"]}
    office("create", seed=seed, roster=roster, iid=True, rounds=3, steps=10,
           fault=fault, target=roster[0], timeout=60)
    [study] = [r for r in office("status")["runs"] if r["id"] not in before]
    for site in roster:
        clients[site].post("accept", json={"run": study["id"]}).raise_for_status()
    office("start", run=study["id"])
    deadline = time.monotonic() + 240
    while time.monotonic() < deadline:
        time.sleep(1)
        study = next(r for r in office("status")["runs"] if r["id"] == study["id"])
        if study["status"] != "Running":
            break
    if study["status"] != "Finished":
        raise RuntimeError("unfinished benchmark")
    return {"sites": len(roster), "seed": seed, "fault": fault,
            "payload": study["bytes"], "events": study["events"]}


def main():
    clients = []
    try:
        for site in range(11):
            clients.append(login(site))
        health = clients[0].post("status", json={}).raise_for_status().json()
        if health["nodes"] != [True]*10 or health["names"][6] != "Benchmark Site 6":
            raise RuntimeError("requires dedicated ten-site benchmark")
        all_sites = list(range(1, 11))
        trial(clients, all_sites, 9000)
        for seed in range(9001, 9004):
            for roster in ([1, 3, 5], list(range(1, 6)), all_sites):
                result = trial(clients, roster, seed)
                if any(len(e["shares"]) != len(roster) for e in result["events"]):
                    raise RuntimeError("incomplete participation")
                print(json.dumps(result), flush=True)
        for fault in ("Timeout", "Duplicate", "No quorum"):
            print(json.dumps(trial(clients, list(range(1, 6)), 9004, fault)), flush=True)
    finally:
        for client in clients:
            client.post("logout", json={})
            client.close()


if __name__ == "__main__":
    main()
