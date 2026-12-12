"""The UnderCover backend."""

import json
import sqlite3
from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager, closing
from typing import Annotated
from uuid import uuid4

from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException

from backend import db, runner
from backend.models import (
    Claim,
    ClaimHistory,
    ClaimSummary,
    Decision,
    DecisionIn,
    Handler,
    Message,
    Payment,
    PaymentIn,
    Policy,
    Run,
    SignOff,
    SignOffIn,
    Step,
    StepIn,
    Text,
)

APPROVAL_LIMIT: float = db.read("company.json")["payout_approval_limit"]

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


def money(amount: float) -> str:
    """Format US dollars, such as $1,250.00."""
    return f"${amount:,.2f}"


def pay(conn: sqlite3.Connection, claim_id: str, amount: float) -> None:
    """Record a payment; the pilot moves no real money."""
    conn.execute("INSERT INTO payments VALUES (?, ?, ?)", (claim_id, amount, db.now()))


def check_payment(claim: Claim, amount: float) -> None:
    """Refuse a payment the claim's decision and sign-off do not allow."""
    if claim.decision is None or claim.decision.decision != "approve":
        raise HTTPException(409, f"Claim {claim.claim_id} is not approved")
    if claim.payment:
        raise HTTPException(409, f"Claim {claim.claim_id} is already paid")
    if round(amount, 2) != claim.decision.payout:
        payout = money(claim.decision.payout)
        raise HTTPException(409, f"The payment must be the approved payout of {payout}")
    if amount > APPROVAL_LIMIT and claim.sign_off is None:
        limit = money(APPROVAL_LIMIT)
        raise HTTPException(403, f"A payout over {limit} needs a handler's sign-off")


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


@app.post("/api/claims/{claim_id}/decision", operation_id="record_decision")
def record_decision(claim_id: str, decision: DecisionIn, conn: Db) -> Claim:
    """Record the decision on a claim: approve with a payout, decline or refer."""
    claim = load_claim(conn, claim_id)
    if claim.decision:
        raise HTTPException(409, f"Claim {claim_id} already has a decision")
    if decision.payout > claim.amount_claimed:
        claimed = money(claim.amount_claimed)
        raise HTTPException(422, f"The payout can't be more than the {claimed} claimed")
    payout = round(decision.payout, 2)
    conn.execute(
        "INSERT INTO decisions VALUES (?, ?, ?, ?, ?, ?)",
        (
            claim_id,
            decision.decision,
            payout,
            decision.reason,
            decision.policy_section,
            db.now(),
        ),
    )
    over_limit = decision.decision == "approve" and payout > APPROVAL_LIMIT
    db.set_status(conn, claim_id, "awaiting_sign_off" if over_limit else "decided")
    return load_claim(conn, claim_id)


@app.post("/api/claims/{claim_id}/payment", operation_id="pay_claim")
def pay_claim(claim_id: str, payment: PaymentIn, conn: Db) -> Claim:
    """Pay an approved claim; a payout over the limit needs a sign-off first."""
    claim = load_claim(conn, claim_id)
    check_payment(claim, payment.amount)
    pay(conn, claim_id, round(payment.amount, 2))
    return load_claim(conn, claim_id)


@app.post("/api/claims/{claim_id}/sign-off", operation_id="sign_off")
def sign_off(claim_id: str, body: SignOffIn, conn: Db) -> Claim:
    """Sign off an approved payout over the limit, which releases the payment."""
    claim = load_claim(conn, claim_id)
    sql = "SELECT record FROM handlers WHERE handler_id = ?"
    handler = Handler.model_validate_json(
        one(conn, sql, body.handler_id, "Handler")["record"]
    )
    if not handler.can_approve_over_limit:
        raise HTTPException(403, f"{handler.name} can't sign off payouts")
    if claim.status != "awaiting_sign_off" or claim.decision is None:
        raise HTTPException(409, f"Claim {claim_id} is not waiting for sign-off")
    conn.execute(
        "INSERT INTO sign_offs VALUES (?, ?, ?)", (claim_id, body.handler_id, db.now())
    )
    pay(conn, claim_id, claim.decision.payout)
    db.set_status(conn, claim_id, "decided")
    return load_claim(conn, claim_id)


@app.post("/api/claims/{claim_id}/steps", operation_id="add_step")
def add_step(claim_id: str, step: StepIn, conn: Db) -> Step:
    """Record one step the agent took while working on a claim."""
    one(conn, "SELECT claim_id FROM claims WHERE claim_id = ?", claim_id, "Claim")
    step_id = db.add_step(conn, claim_id, step.thread_id, step.kind, step.text)
    row = conn.execute("SELECT * FROM steps WHERE step_id = ?", (step_id,)).fetchone()
    return Step.model_validate(dict(row))


@app.get("/api/claims/{claim_id}/steps", operation_id="list_steps")
def list_steps(claim_id: str, conn: Db) -> list[Step]:
    """List the steps the agent took on a claim, in order."""
    one(conn, "SELECT claim_id FROM claims WHERE claim_id = ?", claim_id, "Claim")
    rows = conn.execute(
        "SELECT * FROM steps WHERE claim_id = ? ORDER BY step_id", (claim_id,)
    )
    return [Step.model_validate(dict(row)) for row in rows]


@app.get("/api/instructions", operation_id="get_instructions")
def get_instructions() -> Text:
    """Get the UnderCover Agent's instructions, read only."""
    return Text(text=runner.INSTRUCTIONS.read_text(encoding="utf-8"))


@app.post("/api/claims/{claim_id}/run", operation_id="run_agent", status_code=202)
def run_agent(claim_id: str, conn: Db, tasks: BackgroundTasks) -> Run:
    """Start the UnderCover Agent on a waiting claim; it works in the background."""
    claim = load_claim(conn, claim_id)
    if claim.status != "waiting":
        raise HTTPException(409, f"Claim {claim_id} is not waiting")
    thread_id = str(uuid4())
    db.set_status(conn, claim_id, "in_progress")
    db.add_step(conn, claim_id, thread_id, "status", "The agent started work.")
    conn.commit()
    tasks.add_task(runner.execute, claim_id, thread_id)
    return Run(claim_id=claim_id, thread_id=thread_id)
