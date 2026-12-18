"""Synthetic episodes only. An episode's local position is its patient index."""
from math import exp
from random import Random
from typing import NamedTuple

SIZES = (500, 750, 1000, 1250, 1500)


class Episode(NamedTuple):
    age: int
    prior: int
    chronic: int
    emergency: int
    days: int
    return_day: int  # 31 represents complete follow-up without a 30-day return

    def readmission(self):
        return ((self.age - 18) / 82, min(self.prior, 10) / 10,
                self.days / 60, min(self.chronic, 20) / 20), int(self.return_day <= 30)


def episodes(seed: int, site: int, size: int, *, validation=False, iid=False, imbalance=0.):
    rng = Random(f"{'validation' if validation else 'hospital'}:{seed}:{site}")
    profile = 4 if iid else site % 5
    for _ in range(size):
        age = rng.randint(45 if profile == 3 else 18, 65 if profile == 0 else 100)
        prior = rng.randint(0, 11 if profile == 1 else 6)
        chronic = rng.randint(0, 14 if profile == 3 else 8)
        emergency = rng.randrange(2)
        days = min(60, int(rng.expovariate(0.2) + chronic + emergency * 3))
        if profile == 2:
            days //= 2
        effect = (-0.2, 0.1, 0.2, -0.1, 0.0)[profile]
        logit = -4 + age / 80 + prior / 4 + chronic / 7 + days / 20 + effect + imbalance
        returned = rng.random() < 1 / (1 + exp(-logit))
        yield Episode(age, prior, chronic, emergency, days,
                      rng.randint(1, 30) if returned else 31)


def split(seed: int, site: int, size: int, fraction: float = 0.8, *, iid=False, imbalance=0.):
    cut = int(size * fraction)
    if not 0 < cut < size:
        raise ValueError("both splits must contain patients")
    patients = list(episodes(seed, site, size, iid=iid, imbalance=imbalance))
    Random(f"split-v1:{seed}:{site}").shuffle(patients)
    return patients[:cut], patients[cut:]


def validation_cases(seed: int):
    return [row for site in range(5)
            for row in episodes(seed, site, 200, validation=True)]
