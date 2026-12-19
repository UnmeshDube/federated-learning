import json
import os
import secrets
import sqlite3
import time
from contextlib import closing
from pathlib import Path

import torch
from fastapi import FastAPI, Header, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

from backend.credentials import fingerprint, rotate, session_key
from backend.monitor import resources
from backend.registry import roster
from hospital.datasets.cohorts import split
from hospital.training import fit, initialize
from ml.catalog import MODELS, build, dataset, evaluate, vector


class Store:
    def __init__(self, root: Path, site: int):
        self.site = site
        self.root = root / str(site)
        self.path = self.root / "service.db"
        if not self.root.exists():
            self.root.mkdir(parents=True)
            initialize(self.path)
            with closing(sqlite3.connect(self.path)) as db, db:
                db.execute("CREATE TABLE items (k TEXT PRIMARY KEY,v TEXT)")
            for role in (["hospital"] if site else ["admin", "researcher", "viewer"]):
                key = os.getenv("DEMO_ACCESS_KEY") or secrets.token_urlsafe(24)
                (self.root / role).write_text(key)
        if not self.path.is_file():
            raise RuntimeError("missing service store")

    def put(self, key, value):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("INSERT OR REPLACE INTO items VALUES (?,?)",
                       (key, json.dumps(value, allow_nan=False)))

    def get(self, key, default=None):
        with closing(sqlite3.connect(self.path)) as db:
            row = db.execute("SELECT v FROM items WHERE k=?", (key,)).fetchone()
        return json.loads(row[0]) if row else default

    def entries(self, prefix):
        with closing(sqlite3.connect(self.path)) as db:
            return [json.loads(v) for v, in db.execute(
                "SELECT v FROM items WHERE k LIKE ? ORDER BY rowid DESC", (prefix + "%",))]

    def audit(self, event, role):
        self.put("audit:" + secrets.token_hex(12),
                 {"time": int(time.time()), "event": event, "role": role})

    def data(self, model, plan=None):
        train, test = split(plan.seed if plan else 42, self.site - 1, roster(self.root.parent)[1][self.site - 1],
                            iid=plan.iid if plan else False,
                            imbalance=plan.imbalance if plan else 0.)
        return dataset(train, model), dataset(test, model)


class Command(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    model: str = MODELS[0]
    steps: int = Field(10, ge=1, le=200)
    inputs: list[float] = Field(default_factory=list, max_length=4)
    run: str = Field("", max_length=64)
    rounds: int = Field(3, ge=1, le=20)
    noise: float = Field(0, ge=0, le=5)
    fault: str = Field("", max_length=40)
    roster: list[int] = Field(default_factory=lambda: [1, 2, 3, 4, 5])
    budget: float = Field(8, ge=0, le=8)
    seed: int = Field(42, ge=0, le=1000000)
    iid: bool = False
    imbalance: float = Field(0, ge=-1, le=1)
    clip: float = Field(1., ge=.5, le=1.)
    rate: float = Field(.1, ge=.001, le=.3)
    timeout: float = Field(15., ge=1, le=60)
    pretrain: bool = False
    name: str = Field('', max_length=60)
    patients: int = Field(1000, ge=500, le=2000)
    target: int = Field(1, ge=1, le=10)
    version: int = Field(0, ge=0, le=20)


def service(store, extension=None):
    site = store.site
    app = FastAPI()
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])
    roles = ["hospital"] if site else ["admin", "researcher", "viewer"]

    @app.get("/api/info")
    def info():
        names, counts = roster(store.root.parent)
        return {"site": site, "name": names[site], "names": names,
                "counts": counts, "models": MODELS}

    @app.post("/api/login")
    def login(credentials: dict[str, str]):
        role = credentials.get("role", "")
        if role not in roles or not secrets.compare_digest(
                (store.root / role).read_bytes(), credentials.get("password", "").encode()):
            store.audit("Login rejected", "unknown")
            raise HTTPException(401, "Invalid credentials")
        token = secrets.token_urlsafe(32)
        stamp = fingerprint(credentials["password"].encode())
        store.put(session_key(token), [role, time.time() + 14400, stamp])
        store.audit("Signed in", role)
        return {"token": token}

    def identity(authorization):
        if not authorization.startswith("Bearer "):
            raise HTTPException(401)
        key = session_key(authorization[7:])
        role, expiry, stamp = store.get(key, ["", 0, ""])
        if (expiry <= time.time() or role not in roles or
                not secrets.compare_digest(stamp, fingerprint((store.root / role).read_bytes()))):
            raise HTTPException(401, "Sign in again")
        return role, key

    @app.post("/api/rotate")
    def change_key(body: dict[str, str], authorization: str = Header("")):
        role, _ = identity(authorization)
        if role not in ("admin", "hospital"):
            raise HTTPException(403)
        path = store.root / role
        if not secrets.compare_digest(path.read_bytes(), body.get("current", "").encode()):
            raise HTTPException(403)
        rotate(path)
        store.audit("Access key rotated", role)
        return {"rotated": True}

    @app.post("/api/{action}")
    def execute(action: str, cmd: Command, authorization: str = Header("")):
        role, key = identity(authorization)
        if action == "logout":
            store.audit("Signed out", role)
            store.put(key, ["", 0, ""])
            return {}
        if role in ("viewer", "researcher") and action != "status":
            store.audit("Write denied", role)
            raise HTTPException(403)
        if cmd.model not in MODELS:
            raise HTTPException(422)
        if action == "audit":
            return store.entries("audit:")[:200]
        if site and action == "train":
            started = time.perf_counter()
            train, test = store.data(cmd.model, cmd)
            state = fit(cmd.model, vector(build(cmd.model)), train, cmd.steps, rate=cmd.rate)
            record = {"model": cmd.model, "state": state, "steps": cmd.steps,
                      "seconds": time.perf_counter() - started,
                      "metrics": evaluate(cmd.model, build(cmd.model, state), train, test)}
            store.put("local:" + secrets.token_hex(8), record)
            store.audit("Local training completed", role)
            return record["metrics"]
        if site and action == "predict":
            if len(cmd.inputs) != 4 or not all(0 <= n <= 1 for n in cmd.inputs):
                raise HTTPException(422)
            records = [r for r in store.entries("local:") if r["model"] == cmd.model]
            if cmd.run:
                row = store.get("run:" + cmd.run)
                if not row or row["plan"]["model"] != cmd.model or "state" not in row:
                    raise HTTPException(409, "Global version unavailable")
                records = [row]
            if not records:
                raise HTTPException(409, "Train a local model first")
            p = build(cmd.model, records[0]["state"])(torch.tensor(cmd.inputs)).item()
            return {"value": 60 * min(1., max(0., p)) if cmd.model.startswith("Stay")
                    else torch.tensor(p).sigmoid().item()}
        if action == "status":
            result = {"resources": resources(), "role": role, "runs": store.entries("run:")}
            if site:
                train, test = store.data(cmd.model, cmd)
                result.update(train=len(train[1]), test=len(test[1]),
                              means=train[0].mean(0).tolist(), history=store.entries("local:"))
            if extension:
                result.update(extension(action, cmd))
            return result
        if extension:
            response = extension(action, cmd)
            if action in ("register", "budget", "toggle", "accept", "decline", "create", "rollback",
                          "start", "refresh", "pause", "stop"):
                store.audit(action, role)
            return response
        raise HTTPException(404)

    if Path("frontend/dist/index.html").exists():
        app.mount("/", StaticFiles(directory="frontend/dist", html=True))
    return app
