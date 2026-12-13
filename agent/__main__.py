"""Run the UnderCover Agent from the command line.

uv run -m agent             works every waiting claim, in queue order
uv run -m agent CLM-1001    works one claim

Each claim runs through the backend's run_agent operation, the same path as
the dashboard's button, and its steps are printed as they arrive.
"""

import sys
import time
from typing import Any

import httpx

from agent import main

POLL_SECONDS = 1


def clip(text: str, width: int) -> str:
    """Put text on one line, cut to a width."""
    line = " ".join(text.split())
    return line if len(line) <= width else f"{line[: width - 3]}..."


def describe(step: dict[str, Any]) -> str:
    """Show one step on a line."""
    name, _, detail = step["text"].partition("\n")
    if step["kind"] == "tool_call":
        return f"  > {name} {clip(detail, 160)}".rstrip()
    if step["kind"] == "tool_result":
        return f"  < {name}: {clip(detail, 100)}"
    return f"  {step['text']}"


def follow(claim_id: str, thread_id: str) -> None:
    """Print the run's steps until the backend closes the run with a status step."""
    shown = 0
    while True:
        steps = [
            step
            for step in main.get(f"/api/claims/{claim_id}/steps")
            if step["thread_id"] == thread_id
        ]
        for step in steps[shown:]:
            print(describe(step))
        shown = len(steps)
        if len(steps) > 1 and steps[-1]["kind"] == "status":
            return
        time.sleep(POLL_SECONDS)


def outcome(claim: dict[str, Any]) -> str:
    """Sum up where the claim stands after the run."""
    decision = claim["decision"]
    if decision is None:
        return f"{claim['claim_id']}: no decision, back in the queue"
    result = f"{claim['claim_id']}: {decision['decision']}"
    if decision["decision"] != "approve":
        return result
    if claim["payment"]:
        return f"{result} ${decision['payout']:,.2f}, paid"
    if claim["status"] == "awaiting_sign_off":
        return f"{result} ${decision['payout']:,.2f}, waiting for sign-off"
    return f"{result} ${decision['payout']:,.2f}, not paid"


def work(claim_id: str) -> None:
    """Start the agent on one claim through the backend and follow its run."""
    with main.backend() as client:
        response = client.post(f"/api/claims/{claim_id}/run")
    if not response.is_success:
        print(f"{claim_id}: {response.json()['detail']}")
        return
    print(f"{claim_id}: the agent is working")
    follow(claim_id, response.json()["thread_id"])
    print(outcome(main.get(f"/api/claims/{claim_id}")))


def cli(claim_ids: list[str]) -> int:
    """Work the claims named, or every waiting claim in queue order."""
    try:
        if not claim_ids:
            claims = main.get("/api/claims")
            claim_ids = [c["claim_id"] for c in claims if c["status"] == "waiting"]
            print(f"{len(claim_ids)} waiting claims")
        for claim_id in claim_ids:
            work(claim_id)
    except httpx.ConnectError:
        print("The backend is not running. Start it with npm run dev.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(cli(sys.argv[1:]))
