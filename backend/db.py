"""The UnderCover database: SQLite, loaded from data/ on first start."""

import json
import os
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Any

DATA = Path(__file__).parent.parent / "data"
DEFAULT_DB = Path(__file__).parent / "undercover.db"

RESET = [
    "DELETE FROM steps",
    "DELETE FROM payments",
    "DELETE FROM sign_offs",
    "DELETE FROM decisions",
    "DELETE FROM claims",
    "DELETE FROM policies",
    "DELETE FROM customers",
    "DELETE FROM plans",
    "DELETE FROM handlers",
]

SCHEMA = """
CREATE TABLE IF NOT EXISTS claims (
    claim_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    submitted_on TEXT NOT NULL,
    status TEXT NOT NULL,
    record TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS policies (
    policy_id TEXT PRIMARY KEY,
    record TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS customers (
    customer_id TEXT PRIMARY KEY,
    record TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS plans (plan TEXT PRIMARY KEY, record TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS handlers (
    handler_id TEXT PRIMARY KEY,
    record TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS decisions (
    claim_id TEXT PRIMARY KEY,
    decision TEXT NOT NULL,
    payout REAL NOT NULL,
    reason TEXT NOT NULL,
    policy_section TEXT NOT NULL,
    decided_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS sign_offs (
    claim_id TEXT PRIMARY KEY,
    handler_id TEXT NOT NULL,
    signed_off_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS payments (
    claim_id TEXT PRIMARY KEY,
    amount REAL NOT NULL,
    paid_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS steps (
    step_id INTEGER PRIMARY KEY AUTOINCREMENT,
    claim_id TEXT NOT NULL,
    thread_id TEXT NOT NULL,
    kind TEXT NOT NULL,
    text TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""


def read(name: str) -> Any:
    """Read one JSON file from data/."""
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def connect() -> sqlite3.Connection:
    """Open the database named in UNDERCOVER_DB, or backend/undercover.db."""
    conn = sqlite3.connect(
        os.getenv("UNDERCOVER_DB", str(DEFAULT_DB)), check_same_thread=False
    )
    conn.row_factory = sqlite3.Row
    return conn


def load(conn: sqlite3.Connection) -> None:
    """Load the seed data from data/ into empty tables."""
    for claim in read("claims.json"):
        del claim["status"]
        conn.execute(
            "INSERT INTO claims VALUES (?, ?, ?, 'waiting', ?)",
            (
                claim["claim_id"],
                claim["customer_id"],
                claim["submitted_on"],
                json.dumps(claim),
            ),
        )
    insert(conn, "INSERT INTO policies VALUES (?, ?)", "policies.json", "policy_id")
    insert(conn, "INSERT INTO customers VALUES (?, ?)", "customers.json", "customer_id")
    insert(conn, "INSERT INTO handlers VALUES (?, ?)", "handlers.json", "handler_id")
    conn.executemany(
        "INSERT INTO plans VALUES (?, ?)",
        [(plan["plan"], json.dumps(plan)) for plan in read("plans.json")["plans"]],
    )


def insert(conn: sqlite3.Connection, sql: str, name: str, key: str) -> None:
    """Insert each record of a data/ file under its id."""
    conn.executemany(sql, [(row[key], json.dumps(row)) for row in read(name)])


def init() -> None:
    """Create the tables and load the seed data if they are empty."""
    with closing(connect()) as conn, conn:
        conn.executescript(SCHEMA)
        if conn.execute("SELECT COUNT(*) FROM claims").fetchone()[0] == 0:
            load(conn)


def reset(conn: sqlite3.Connection) -> None:
    """Empty every table and load the seed data again."""
    for statement in RESET:
        conn.execute(statement)
    load(conn)
