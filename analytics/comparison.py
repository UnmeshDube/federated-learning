"""Run with python compare.py (PyTorch 2.13). Synthetic, non-private only."""
import argparse
import json
import platform
from functools import partial
from statistics import mean
from uuid import uuid4

import torch

try:
    from hospital.datasets.cohorts import SIZES, validation_cases
except ModuleNotFoundError:
    from cohorts import SIZES, validation_cases
try:
    from federation.aggregation.fedavg import decide
except ModuleNotFoundError:
    from fedavg import decide
try:
    from ml.tasks.readmission import ZERO, Hospital, passes, tensors
except ModuleNotFoundError:
    from readmission import ZERO, Hospital, passes, tensors


def compare(seed, sizes=SIZES, fraction=.8, rounds=20, steps=10, rate=.1, probability=.05):
    if not (sizes and min(sizes) > 1 and 0 < fraction < 1 and rounds > 0
            and steps > 0 and 0 < rate <= 1 and 0 < probability <= 1):
        raise ValueError("invalid experiment settings")
    sites = [Hospital(seed, i, size, fraction) for i, size in enumerate(sizes)]
    counts = {s.site: s.count for s in sites}
    check = partial(passes, tensors(validation_cases(seed + 100000)))
    state = ZERO
    run = uuid4().hex
    reasons = []
    for attempt in range(1, rounds + 1):
        assignment = f"readmit30@1/logistic@1/{run}/{attempt}"
        updates = [s.update(state, assignment, steps, rate, probability) for s in sites]
        decision = decide(state, assignment, counts, updates, check)
        reasons.append(decision.reason)
        state = decision.state

    results = {}
    gains = []
    for site in sites:
        local, shared = site.evaluate(state)
        gain = None
        if local and shared:
            gain = shared["auc"] - local["auc"]
            gains.append(gain)
        results[site.site] = {"local": local, "fedavg": shared, "auc_change": gain}
    return {"seed": seed, "validation_seed": seed + 100000,
            "local_run": uuid4().hex, "fedavg_run": run, "training_counts": counts,
            "decisions": reasons, "sites": results, "missing": len(sites) - len(gains),
            "improved": sum(g > 0 for g in gains), "worst": min(gains, default=None),
            "mean_change": mean(gains) if gains else None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sizes", type=int, nargs="+", default=SIZES)
    parser.add_argument("--fraction", type=float, default=.8)
    parser.add_argument("--rounds", type=int, default=20)
    parser.add_argument("--steps", type=int, default=10)
    parser.add_argument("--rate", type=float, default=.1)
    parser.add_argument("--probability", type=float, default=.05)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--repeats", type=int, default=5)
    args = vars(parser.parse_args())
    start = args.pop("seed")
    repeats = args.pop("repeats")
    if repeats < 1:
        parser.error("repeats must be positive")
    torch.set_num_threads(1)
    runs = [compare(seed, **args) for seed in range(start, start + repeats)]
    gains = [r["mean_change"] for r in runs if r["mean_change"] is not None]
    print(json.dumps({"synthetic_non_private": True, "task": "readmit30@1",
                      "model": "logistic@1", "torch": torch.__version__,
                      "python": platform.python_version(), "settings": args,
                      "runs": runs, "mean_auc_change": mean(gains) if gains else None,
                      "range": [min(gains), max(gains)] if gains else None},
                     indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
