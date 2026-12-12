"""The UnderCover database: SQLite, loaded from data/ on first start."""

import json
import os
import sqlite3
from contextlib import closing
from datetime import UTC, datetime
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


RESTARTED = (
    "The run stopped when the backend restarted, so the claim is back in the queue."
)

INTERRUPTED = """
SELECT claim_id,
       (SELECT thread_id FROM steps WHERE steps.claim_id = claims.claim_id
        ORDER BY step_id DESC LIMIT 1) AS thread_id
FROM claims WHERE status = 'in_progress'
"""


def init() -> None:
    """Create the tables, load the seed data if empty and free interrupted claims."""
    with closing(connect()) as conn, conn:
        conn.executescript(SCHEMA)
        if conn.execute("SELECT COUNT(*) FROM claims").fetchone()[0] == 0:
            load(conn)
        for claim_id, thread_id in conn.execute(INTERRUPTED).fetchall():
            add_step(conn, claim_id, thread_id, "error", RESTARTED)
            set_status(conn, claim_id, "waiting")


def now() -> str:
    """The current time in UTC, to the second."""
    return datetime.now(UTC).isoformat(timespec="seconds")


def set_status(conn: sqlite3.Connection, claim_id: str, status: str) -> None:
    """Move a claim to a new status."""
    conn.execute("UPDATE claims SET status = ? WHERE claim_id = ?", (status, claim_id))


def add_step(
    conn: sqlite3.Connection, claim_id: str, thread_id: str, kind: str, text: str
) -> int:
    """Record one step of the agent's work on a claim and return its id."""
    cursor = conn.execute(
        "INSERT INTO steps (claim_id, thread_id, kind, text, created_at)"
        " VALUES (?, ?, ?, ?, ?)",
        (claim_id, thread_id, kind, text, now()),
    )
    return cursor.lastrowid or 0


def reset(conn: sqlite3.Connection) -> None:
    """Empty every table and load the seed data again."""
    for statement in RESET:
        conn.execute(statement)
    load(conn)
