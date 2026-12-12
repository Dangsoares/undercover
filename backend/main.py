"""The UnderCover backend."""

import json
import sqlite3
from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager, closing
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException

from backend import db
from backend.models import (
    Claim,
    ClaimHistory,
    ClaimSummary,
    Decision,
    Handler,
    Message,
    Payment,
    Policy,
    SignOff,
    Text,
)

CLAIM = """
SELECT claims.record, claims.status, json_extract(customers.record, '$.name') AS name
FROM claims JOIN customers USING (customer_id)
WHERE claim_id = ?
"""

QUEUE = """
SELECT claims.record, claims.status, json_extract(customers.record, '$.name') AS name,
       decisions.decision, decisions.payout
FROM claims JOIN customers USING (customer_id) LEFT JOIN decisions USING (claim_id)
ORDER BY claims.submitted_on, claims.claim_id
"""

POLICY = """
SELECT policies.record, plans.record AS plan
FROM policies JOIN plans ON plans.plan = json_extract(policies.record, '$.plan')
WHERE policy_id = ?
"""

SIGN_OFF = """
SELECT sign_offs.*, json_extract(handlers.record, '$.name') AS handler_name
FROM sign_offs JOIN handlers USING (handler_id)
WHERE claim_id = ?
"""


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    db.init()
    yield


app = FastAPI(title="UnderCover", lifespan=lifespan)


def get_db() -> Iterator[sqlite3.Connection]:
    """Open a connection for one request, committing if the request succeeds."""
    with closing(db.connect()) as conn, conn:
        yield conn


Db = Annotated[sqlite3.Connection, Depends(get_db)]


def one(conn: sqlite3.Connection, sql: str, key: str, what: str) -> sqlite3.Row:
    """Fetch the row for one key, or answer 404."""
    row = conn.execute(sql, (key,)).fetchone()
    if row is None:
        raise HTTPException(404, f"{what} {key} not found")
    return row


def maybe(
    conn: sqlite3.Connection, sql: str, claim_id: str
) -> dict[str, object] | None:
    """Fetch the row for one claim as a dict, if there is one."""
    row = conn.execute(sql, (claim_id,)).fetchone()
    return dict(row) if row else None


def load_claim(conn: sqlite3.Connection, claim_id: str) -> Claim:
    """Read one claim with its decision, sign-off and payment."""
    row = one(conn, CLAIM, claim_id, "Claim")
    decision = maybe(conn, "SELECT * FROM decisions WHERE claim_id = ?", claim_id)
    sign_off = maybe(conn, SIGN_OFF, claim_id)
    payment = maybe(conn, "SELECT * FROM payments WHERE claim_id = ?", claim_id)
    return Claim(
        **json.loads(row["record"]),
        customer_name=row["name"],
        status=row["status"],
        decision=Decision.model_validate(decision) if decision else None,
        sign_off=SignOff.model_validate(sign_off) if sign_off else None,
        payment=Payment.model_validate(payment) if payment else None,
    )


@app.get("/api/health", operation_id="health")
def health() -> dict[str, str]:
    """Check that the backend is running."""
    return {"status": "ok"}


@app.get("/api/claims", operation_id="list_claims")
def list_claims(conn: Db) -> list[ClaimSummary]:
    """List the claims queue, oldest first, with where each claim stands."""
    return [
        ClaimSummary(
            **json.loads(row["record"]),
            customer_name=row["name"],
            status=row["status"],
            decision=row["decision"],
            payout=row["payout"],
        )
        for row in conn.execute(QUEUE)
    ]


@app.get("/api/claims/{claim_id}", operation_id="get_claim")
def get_claim(claim_id: str, conn: Db) -> Claim:
    """Get one claim in full, with the agent's decision, sign-off and payment."""
    return load_claim(conn, claim_id)


@app.get("/api/policies/{policy_id}", operation_id="get_policy")
def get_policy(policy_id: str, conn: Db) -> Policy:
    """Get one policy with the limits of its plan."""
    row = one(conn, POLICY, policy_id, "Policy")
    return Policy(**json.loads(row["record"]), plan_details=json.loads(row["plan"]))


@app.get("/api/customers/{customer_id}/claim-history", operation_id="get_claim_history")
def get_claim_history(customer_id: str, conn: Db) -> ClaimHistory:
    """Get a customer's name and earlier claims, without their contact details."""
    sql = "SELECT record FROM customers WHERE customer_id = ?"
    row = one(conn, sql, customer_id, "Customer")
    return ClaimHistory.model_validate_json(row["record"])


@app.get("/api/policy-wording", operation_id="get_policy_wording")
def get_policy_wording() -> Text:
    """Get the policy wording, the contract that decisions follow."""
    return Text(text=(db.DATA / "policy_wording.md").read_text(encoding="utf-8"))


@app.get("/api/handlers", operation_id="list_handlers")
def list_handlers(conn: Db) -> list[Handler]:
    """List the claims handlers who can sign off payouts."""
    rows = conn.execute("SELECT record FROM handlers ORDER BY handler_id")
    return [Handler.model_validate_json(row["record"]) for row in rows]


@app.post("/api/reset", operation_id="reset_data")
def reset_data(conn: Db) -> Message:
    """Restore the claims queue and every record to the seed data in data/."""
    db.reset(conn)
    return Message(message="The claims queue is back to the seed data.")
