"""Public enrollment metadata. A slot is never reassigned to a new cohort."""
import json
from pathlib import Path

from hospital.datasets.cohorts import SIZES

DEFAULT = ["Federation office", "City General Hospital", "Sunrise Medical Center",
           "Green Valley Hospital", "Metropolitan Healthcare", "National Medical Institute"]


def roster(root: Path):
    path = root / "roster.json"
    if not path.exists():
        return DEFAULT.copy(), list(SIZES)
    extra = json.loads(path.read_text())
    if not isinstance(extra, list) or len(extra) > 5:
        raise ValueError("invalid site registry")
    names = DEFAULT.copy()
    counts = list(SIZES)
    for item in extra:
        name, size = item
        if not isinstance(name, str) or not 2 <= len(name) <= 60 or name in names:
            raise ValueError("invalid site name")
        if type(size) is not int or not 500 <= size <= 2000 or size % 125:
            raise ValueError("invalid site size")
        names.append(name)
        counts.append(size)
    return names, counts


def register(root: Path, name: str, size: int):
    names, counts = roster(root)
    name = name.strip()
    if len(counts) >= 10 or not 2 <= len(name) <= 60 or not name.isprintable():
        raise ValueError("invalid enrollment")
    if name.casefold() in {n.casefold() for n in names}:
        raise ValueError("duplicate site")
    if not 500 <= size <= 2000 or size % 125:
        raise ValueError("unsupported cohort size")
    entries = list(zip(names[6:], counts[5:]))
    entries.append((name, size))
    temp = root / "roster.tmp"
    temp.write_text(json.dumps(entries))
    temp.replace(root / "roster.json")
    return len(names)
