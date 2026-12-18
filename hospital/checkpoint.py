"""Detect a single-file rollback. Both SQLite files must stay on local storage."""
import hashlib
import sqlite3
from contextlib import closing
from pathlib import Path


def attach(db, path):
    marker = Path(path).with_suffix(".checkpoint.db")
    if not marker.is_file():
        raise ValueError("missing ledger checkpoint")
    db.execute("ATTACH DATABASE ? AS witness", (str(marker),))
    for schema in ("main", "witness"):
        if db.execute(f"PRAGMA {schema}.journal_mode").fetchone()[0] != "delete":
            raise ValueError("multi-file commit requires rollback journals")


def checkpoint(db, raw):
    digest = hashlib.sha256(raw.encode()).hexdigest()
    db.execute("INSERT OR REPLACE INTO witness.seal VALUES (1, ?)", (digest,))


def verify(db, raw):
    [(expected,)] = db.execute("SELECT digest FROM witness.seal").fetchall()
    if expected != hashlib.sha256(raw.encode()).hexdigest():
        raise ValueError("ledger checkpoint mismatch")


def enroll(path):
    """Run only for a new database or an independently checked legacy ledger."""
    marker = Path(path).with_suffix(".checkpoint.db")
    marker.touch(exist_ok=False)
    with closing(sqlite3.connect(path)) as db, db:
        attach(db, path)
        db.execute("BEGIN IMMEDIATE")
        [(raw,)] = db.execute("SELECT history FROM ledger").fetchall()
        db.execute("CREATE TABLE witness.seal(id INTEGER PRIMARY KEY,digest TEXT NOT NULL)")
        checkpoint(db, raw)
