"""Synthetic study definitions. Parameter order is fixed by each model builder."""
import math

import torch
from torch import nn

from hospital.datasets.cohorts import validation_cases
from ml.tasks.readmission import scores, tensors

torch.set_num_threads(1)
MODELS = ("Readmission", "Readmission MLP", "Stay", "Stay MLP")


def build(model, state=None):
    if model not in MODELS:
        raise ValueError("unsupported model")
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(11)
        net = (nn.Sequential(nn.Linear(4, 8), nn.Tanh(), nn.Linear(8, 1))
               if model.endswith("MLP") else nn.Linear(4, 1))
    if state is None:
        for param in net.parameters():
            if param.ndim == 1 or not model.endswith("MLP"):
                param.data.zero_()
    else:
        if len(state) != len(vector(net)) or not all(map(math.isfinite, state)):
            raise ValueError("invalid parameters")
        nn.utils.vector_to_parameters(torch.tensor(state, dtype=torch.float32), net.parameters())
    return net


def vector(net):
    return nn.utils.parameters_to_vector(net.parameters()).detach().tolist()


def dataset(rows, model):
    if model.startswith("Readmission"):
        return tensors(rows)
    inputs = [[(r.age - 18) / 82, min(r.prior, 10) / 10, r.chronic / 20, r.emergency]
              for r in rows]
    return torch.tensor(inputs), torch.tensor([r.days / 60 for r in rows])


def losses(model, prediction, y):
    if model.startswith("Stay"):
        return (prediction - y).square()
    return nn.functional.binary_cross_entropy_with_logits(prediction, y, reduction="none")


@torch.no_grad()
def evaluate(model, net, train, test):
    x, y = test
    pred = net(x).flatten()
    if min(len(train[1]), len(y)) < 50:
        raise ValueError("insufficient cohort")
    if model.startswith("Stay"):
        error = (pred.clamp(0, 1) - y) * 60
        metrics = {"MAE days": error.abs().mean().item(),
                   "RMSE days": error.square().mean().sqrt().item()}
    else:
        metrics = scores((pred[:, None].expand(-1, 4), y), (1., 0., 0., 0., 0.))
        if not metrics:
            return {}
        tp = ((pred >= 0) & (y == 1)).sum().item()
        precision = tp / max(1, (pred >= 0).sum().item())
        recall = tp / y.sum().item()
        metrics.update(accuracy=((pred >= 0) == y.bool()).float().mean().item(),
                       precision=precision, recall=recall,
                       f1=2 * recall * precision / max(1e-9, recall + precision))
    member = losses(model, net(train[0]).flatten(), train[1])
    other = losses(model, pred, y)
    gap = other[:, None] - member
    metrics["membership AUC"] = ((gap > 0).float() + .5 * (gap == 0)).mean().item()
    return metrics


def validation(model, state):
    x, y = dataset(validation_cases(100042), model)
    with torch.no_grad():
        pred = build(model, state)(x).flatten()
        if model.startswith("Stay"):
            return (pred.clamp(0, 1) - y).abs().mean().item() * 60
        return losses(model, pred, y).mean().item()


def acceptable(model, old, new):
    limit = old + .25 if model.startswith("Stay") else old * 1.05
    return math.isfinite(old) and math.isfinite(new) and new <= limit
