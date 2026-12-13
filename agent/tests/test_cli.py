from contextlib import closing

import httpx
import pytest

from agent import __main__ as cli
from agent import main
from backend import db


def decline(claim_id, thread_id):
    """Stand in for the agent: record one step and a decline."""
    with closing(db.connect()) as conn, conn:
        db.add_step(conn, claim_id, thread_id, "message", "Declined.")
        conn.execute(
            "INSERT INTO decisions VALUES (?, 'decline', 0, 'No cover.', '3', 'now')",
            (claim_id,),
        )
        db.set_status(conn, claim_id, "decided")


@pytest.fixture
def worked(monkeypatch):
    claims = []

    def fake_run(claim_id, thread_id):
        claims.append(claim_id)
        decline(claim_id, thread_id)

    monkeypatch.setattr(main, "run", fake_run)
    return claims


def test_one_claim(worked, capsys):
    assert cli.cli(["CLM-1001"]) == 0
    assert worked == ["CLM-1001"]
    assert capsys.readouterr().out.splitlines() == [
        "CLM-1001: the agent is working",
        "  The agent started work.",
        "  Declined.",
        "  The agent finished.",
        "CLM-1001: decline",
    ]


def test_every_waiting_claim_in_queue_order(worked, capsys):
    with closing(db.connect()) as conn, conn:
        conn.execute(
            "UPDATE claims SET status = 'decided'"
            " WHERE claim_id NOT IN ('CLM-1002', 'CLM-1001')"
        )
    assert cli.cli([]) == 0
    assert worked == ["CLM-1001", "CLM-1002"]
    assert capsys.readouterr().out.startswith("2 waiting claims\n")


def test_a_claim_that_is_not_waiting(worked, capsys):
    cli.cli(["CLM-1001"])
    capsys.readouterr()
    cli.cli(["CLM-1001"])
    assert capsys.readouterr().out == "CLM-1001: Claim CLM-1001 is not waiting\n"
    assert worked == ["CLM-1001"]


def test_the_backend_is_not_running(monkeypatch, capsys):
    def offline():
        raise httpx.ConnectError("refused")

    monkeypatch.setattr(main, "backend", offline)
    assert cli.cli(["CLM-1001"]) == 1
    assert "The backend is not running" in capsys.readouterr().err


def test_describe_steps():
    def step(kind, text):
        return {"kind": kind, "text": text}

    assert cli.describe(step("tool_call", "get_claim")) == "  > get_claim"
    assert (
        cli.describe(step("tool_call", 'pay_claim\n{"amount": 420}'))
        == '  > pay_claim {"amount": 420}'
    )
    assert (
        cli.describe(step("tool_result", "pay_claim\nRefused (403): Needs sign-off"))
        == "  < pay_claim: Refused (403): Needs sign-off"
    )
    assert cli.describe(step("message", "Approved.")) == "  Approved."
    compact = "record_decision\n" + '{"claim_id":"CLM-1004"}' * 10
    assert cli.describe(step("tool_result", compact)) == (
        "  < record_decision: " + ('{"claim_id":"CLM-1004"}' * 5)[:97] + "..."
    )


def test_outcomes():
    def claim(decision, payout, status="decided", payment=None):
        return {
            "claim_id": "CLM-1003",
            "status": status,
            "payment": payment,
            "decision": decision and {"decision": decision, "payout": payout},
        }

    assert cli.outcome(claim(None, 0)) == "CLM-1003: no decision, back in the queue"
    assert cli.outcome(claim("refer", 0)) == "CLM-1003: refer"
    assert (
        cli.outcome(claim("approve", 420, payment={"amount": 420}))
        == "CLM-1003: approve $420.00, paid"
    )
    assert (
        cli.outcome(claim("approve", 3750, status="awaiting_sign_off"))
        == "CLM-1003: approve $3,750.00, waiting for sign-off"
    )
    assert cli.outcome(claim("approve", 420)) == "CLM-1003: approve $420.00, not paid"


def test_follow_waits_for_the_run_to_close(monkeypatch, capsys):
    replies = iter(
        [
            [{"thread_id": "t", "kind": "status", "text": "Started."}],
            [
                {"thread_id": "t", "kind": "status", "text": "Started."},
                {"thread_id": "other", "kind": "message", "text": "Not mine."},
                {"thread_id": "t", "kind": "status", "text": "Finished."},
            ],
        ]
    )
    naps = []
    monkeypatch.setattr(main, "get", lambda path: next(replies))
    monkeypatch.setattr(cli.time, "sleep", naps.append)
    cli.follow("CLM-1001", "t")
    assert capsys.readouterr().out == "  Started.\n  Finished.\n"
    assert naps == [cli.POLL_SECONDS]
