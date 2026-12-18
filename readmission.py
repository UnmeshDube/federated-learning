"""Non-private readmit30@1 logistic@1 simulation with CPU PyTorch."""
from math import isfinite

import torch
from torch.nn.functional import binary_cross_entropy_with_logits

try:
    from hospital.datasets.cohorts import split
except ModuleNotFoundError:
    from cohorts import split
try:
    from federation.aggregation.fedavg import Update, Vector
except ModuleNotFoundError:
    from fedavg import Update, Vector

ZERO = (0.,) * 5


def tensors(rows):
    inputs, labels = zip(*(row.readmission() for row in rows))
    return torch.tensor(inputs, dtype=torch.float32), torch.tensor(labels, dtype=torch.float32)


def logits(x, state):
    w = torch.tensor(state, dtype=torch.float32)
    return x @ w[:4] + w[4]


def passes(data, old, new):
    x, y = data
    before, after = (binary_cross_entropy_with_logits(logits(x, w), y).item()
                     for w in (old, new))
    return isfinite(before) and isfinite(after) and after <= 1.05 * before


def scores(data, state):
    x, y = data
    p = logits(x, state).sigmoid()
    positives = p[y == 1]
    negatives = p[y == 0]
    if min(len(positives), len(negatives)) < 5:
        return None
    # Pairwise ROC-AUC with half credit for tied risks.
    gap = positives[:, None] - negatives
    auc = ((gap > 0).float() + .5 * (gap == 0)).mean()
    return {"auc": auc.item(), "brier": ((p - y) ** 2).mean().item(),
            "calibration_bias": (p - y).mean().item()}


class Hospital:
    def __init__(self, seed, site, size, fraction=.8):
        train, test = split(seed, site, size, fraction)
        self.site = str(site + 1)
        self.count = len(train)
        self._train = tensors(train)
        self._test = tensors(test)
        self._local: Vector = ZERO
        self._rng = torch.Generator().manual_seed(seed * 10000 + site)

    def update(self, base, assignment, steps=10, rate=.1, probability=.05):
        x, y = self._train
        # Columns are independent local and federated logistic models.
        weights = torch.tensor([self._local, base], dtype=torch.float32).T.contiguous()
        for _ in range(steps):
            mask = torch.rand(self.count, generator=self._rng) < probability
            batch = x[mask]
            errors = (batch @ weights[:4] + weights[4]).sigmoid() - y[mask, None]
            scale = rate / (self.count * probability)
            weights[:4] -= scale * (batch.T @ errors)
            weights[4] -= scale * errors.sum(0)
        self._local = tuple(weights[:, 0].tolist())
        return Update(self.site, assignment,
                      tuple(a - b for a, b in zip(weights[:, 1].tolist(), base)))

    def evaluate(self, global_state):
        return scores(self._test, self._local), scores(self._test, global_state)
