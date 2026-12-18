"""One synthetic row per patient. Ledger covers private updates only."""
import json
import secrets
import sqlite3
from contextlib import closing
from functools import lru_cache

import torch
from opacus.accountants import RDPAccountant
from opacus.grad_sample import GradSampleModule
from opacus.optimizers import DPOptimizer

from hospital.checkpoint import attach, checkpoint, enroll, verify
from ml.catalog import build, losses, vector

DELTA = 1e-6
LIMIT = 8.


def initialize(path):
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE ledger (history TEXT NOT NULL)")
        db.execute("INSERT INTO ledger VALUES ('[]')")
    enroll(path)


def _account(raw):
    entries = json.loads(raw)
    if not isinstance(entries, list):
        raise TypeError("invalid ledger")
    account = RDPAccountant()
    for sigma, probability, count in entries:
        if not (1 <= sigma <= 5 and probability == .05 and type(count) is int and count > 0):
            raise ValueError("invalid mechanism history")
        account.history.append((sigma, probability, count))
    return account


@lru_cache(maxsize=32)
def _epsilon(raw):
    account = _account(raw)
    return account.get_epsilon(delta=DELTA) if account.history else 0.


def snapshot(path):
    with closing(sqlite3.connect(f"file:{path}?mode=ro", uri=True)) as db:
        attach(db, path)
        db.execute("BEGIN")
        [(raw,)] = db.execute("SELECT history FROM ledger").fetchall()
        verify(db, raw)
        return {"epsilon": _epsilon(raw), "mechanisms": json.loads(raw)}


def reserve(path, steps, noise, limit=LIMIT):
    if not 1 <= noise <= 5 or steps < 1:
        raise ValueError("invalid privacy plan")
    with closing(sqlite3.connect(f"file:{path}?mode=rw", uri=True)) as db, db:
        attach(db, path)
        db.execute("BEGIN IMMEDIATE")
        [(history,)] = db.execute("SELECT history FROM ledger").fetchall()
        verify(db, history)
        account = _account(history)
        if db.execute("SELECT 1 FROM sqlite_master WHERE name='items'").fetchone():
            prior = db.execute("SELECT v FROM items WHERE k='epsilon'").fetchone()
            if prior and _epsilon(history) + 1e-10 < json.loads(prior[0]):
                raise ValueError("inconsistent ledger")
        for _ in range(steps):
            account.step(noise_multiplier=noise, sample_rate=.05)
        cost = account.get_epsilon(delta=DELTA)
        if not 0 < cost <= min(limit, LIMIT):
            raise ValueError("budget exhausted")
        raw = json.dumps(account.history)
        db.execute("UPDATE ledger SET history=?", (raw,))
        checkpoint(db, raw)
        if db.execute("SELECT 1 FROM sqlite_master WHERE name='items'").fetchone():
            db.execute("INSERT OR REPLACE INTO items VALUES ('epsilon',?)", (json.dumps(cost),))
    return cost


def fit(model, state, data, steps, noise=0., seed=42, rate=.1, clip=1.):
    if not .5 <= clip <= 1.:
        raise ValueError("invalid patient bound")
    x, y = data
    net = build(model, state)
    rng = torch.Generator().manual_seed(secrets.randbits(63) if noise else seed)
    if noise:
        net = GradSampleModule(net)
    optimizer = torch.optim.SGD(net.parameters(), lr=rate)
    if noise:
        optimizer = DPOptimizer(optimizer, noise_multiplier=noise, max_grad_norm=clip,
                                expected_batch_size=len(y) // 20,
                                generator=torch.Generator().manual_seed(secrets.randbits(63)))
    for _ in range(steps):
        optimizer.zero_grad()
        mask = torch.rand(len(y), generator=rng) < .05
        if not mask.any():
            if noise:
                for param in net.parameters():
                    param.grad_sample = param.new_empty((0, *param.shape))
                optimizer.step()
            continue
        objective = losses(model, net(x[mask]).flatten(), y[mask])
        (objective.mean() if noise else objective.sum() / (len(y) * .05)).backward()
        optimizer.step()
    return vector(net)
