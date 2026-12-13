"""Runs the UnderCover Agent on a claim in the background."""

from contextlib import closing
from pathlib import Path

from agent import main as agent
from backend import db

INSTRUCTIONS = Path(__file__).parent / "instructions.md"
NO_DECISION = "The agent stopped without a decision, so the claim is back in the queue."
FINISHED = "The agent finished."


def execute(claim_id: str, thread_id: str) -> None:
    """Run the agent on a claim and close the run with a status step, putting the
    claim back in the queue if the agent stopped without a decision."""
    try:
        agent.run(claim_id, thread_id)
    except Exception as error:
        with closing(db.connect()) as conn, conn:
            db.add_step(
                conn, claim_id, thread_id, "error", f"The agent failed: {error}"
            )
    with closing(db.connect()) as conn, conn:
        sql = "SELECT status FROM claims WHERE claim_id = ?"
        if conn.execute(sql, (claim_id,)).fetchone()["status"] == "in_progress":
            db.add_step(conn, claim_id, thread_id, "status", NO_DECISION)
            db.set_status(conn, claim_id, "waiting")
        else:
            db.add_step(conn, claim_id, thread_id, "status", FINISHED)
