"""One synthetic row per patient. Ledger covers private updates only."""
import json
import secrets
import sqlite3
from contextlib import closing

import torch
from opacus.accountants import RDPAccountant
from opacus.grad_sample import GradSampleModule
from opacus.optimizers import DPOptimizer

from ml.catalog import build, losses, vector

DELTA = 1e-6
LIMIT = 8.


def initialize(path):
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE ledger (history TEXT NOT NULL)")
        db.execute("INSERT INTO ledger VALUES ('[]')")


def reserve(path, steps, noise, limit=LIMIT):
    if noise < 1 or steps < 1:
        raise ValueError("invalid privacy plan")
    with closing(sqlite3.connect(f"file:{path}?mode=rw", uri=True)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        account = RDPAccountant()
        [(history,)] = db.execute("SELECT history FROM ledger").fetchall()
        account.history = [tuple(entry) for entry in json.loads(history)]
        for _ in range(steps):
            account.step(noise_multiplier=noise, sample_rate=.05)
        cost = account.get_epsilon(delta=DELTA)
        if not 0 < cost <= min(limit, LIMIT):
            raise ValueError("budget exhausted")
        db.execute("UPDATE ledger SET history=?", (json.dumps(account.history),))
    return cost


def fit(model, state, data, steps, noise=0., seed=42):
    x, y = data
    net = build(model, state)
    rng = torch.Generator().manual_seed(secrets.randbits(63) if noise else seed)
    if noise:
        net = GradSampleModule(net)
    optimizer = torch.optim.SGD(net.parameters(), lr=.1)
    if noise:
        optimizer = DPOptimizer(optimizer, noise_multiplier=noise, max_grad_norm=1.,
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
