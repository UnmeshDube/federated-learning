"""In-memory arithmetic for one trusted synthetic round."""
from dataclasses import dataclass
from math import fsum, hypot, isfinite

Vector = tuple[float, ...]


@dataclass(frozen=True)
class Update:
    site: str
    assignment: str
    delta: Vector


@dataclass(frozen=True)
class Decision:
    state: Vector
    reason: str
    shares: dict[str, float]
    rejected: tuple[str, ...]


def valid(vector, size):
    return (type(vector) is tuple and len(vector) == size
            and all(type(x) is float and isfinite(x) for x in vector))


def decide(base, assignment, counts, updates, passes_validation, cap=1.0):
    """Caller binds assignment to one attempt, task, layout and base."""
    roster = dict(counts)
    if (not roster or not assignment or not base or not valid(base, len(base))
            or not isfinite(cap) or cap <= 0
            or any(type(n) is not int or n <= 0 for n in roster.values())):
        raise ValueError("invalid round configuration")

    accepted: dict[str, Vector] = {}
    rejected = []
    for reply in updates:
        site = reply.site
        if site not in roster:
            rejected.append("uninvited")
        elif reply.assignment != assignment:
            rejected.append("wrong_assignment")
        elif not valid(reply.delta, len(base)):
            rejected.append("invalid_delta")
        elif site in accepted:
            if accepted[site] != reply.delta:
                rejected.append("conflict")
        elif not isfinite(hypot(*reply.delta)):
            rejected.append("invalid_norm")
        else:
            accepted[site] = reply.delta

    total = sum(roster[s] for s in accepted)
    shares = {s: roster[s] / total for s in accepted}
    if len(accepted) <= len(roster) // 2:
        return Decision(base, "no_quorum", shares, tuple(rejected))

    weighted = []
    for site, delta in accepted.items():
        norm = hypot(*delta)
        scale = cap / norm if norm > cap else 1.0
        weighted.append(tuple(x * scale * shares[site] for x in delta))
    candidate = tuple(b + fsum(column) for b, column in zip(base, zip(*weighted)))
    if not valid(candidate, len(base)) or passes_validation(base, candidate) is not True:
        return Decision(base, "validation_failed", shares, tuple(rejected))
    return Decision(candidate, "accepted", shares, tuple(rejected))
