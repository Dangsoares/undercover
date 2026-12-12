from contextlib import closing

import pytest

from backend import db
from backend.tests.helpers import decide


def test_approval_within_the_limit_is_decided(client):
    response = decide(client, "CLM-1001", "approve", 420)
    assert response.status_code == 200
    claim = response.json()
    assert claim["status"] == "decided"
    assert claim["decision"]["decision"] == "approve"
    assert claim["decision"]["payout"] == 420.0
    assert claim["decision"]["reason"] == "The policy wording settles it."
    assert claim["decision"]["policy_section"] == "Section 3, Trip Delay"
    assert claim["payment"] is None


def test_approval_over_the_limit_waits_for_sign_off(client):
    claim = decide(client, "CLM-1003", "approve", 3750).json()
    assert claim["status"] == "awaiting_sign_off"


def test_approval_at_the_limit_is_decided(client):
    assert decide(client, "CLM-1002", "approve", 1000).json()["status"] == "decided"


@pytest.mark.parametrize("decision", ["decline", "refer"])
def test_decline_and_refer_are_decided(client, decision):
    claim = decide(client, "CLM-1005", decision, 0).json()
    assert claim["status"] == "decided"
    assert claim["decision"]["payout"] == 0


def test_queue_shows_the_decision(client):
    decide(client, "CLM-1001", "approve", 420)
    first = client.get("/api/claims").json()[0]
    assert (first["decision"], first["payout"]) == ("approve", 420.0)


def test_a_claim_gets_one_decision(client):
    decide(client, "CLM-1001", "decline", 0)
    response = decide(client, "CLM-1001", "approve", 420)
    assert response.status_code == 409
    assert response.json()["detail"] == "Claim CLM-1001 already has a decision"


@pytest.mark.parametrize(
    ("decision", "payout"), [("decline", 50), ("refer", 10), ("approve", 0)]
)
def test_payout_must_fit_the_decision(client, decision, payout):
    assert decide(client, "CLM-1001", decision, payout).status_code == 422


def test_payout_cannot_exceed_the_amount_claimed(client):
    response = decide(client, "CLM-1001", "approve", 500)
    assert response.status_code == 422
    assert (
        response.json()["detail"] == "The payout can't be more than the $420.00 claimed"
    )


def test_decision_on_an_unknown_claim(client):
    assert decide(client, "CLM-9999", "decline", 0).status_code == 404


def test_steps_are_listed_in_order(client):
    for kind, text in [("tool_call", "get_claim()"), ("message", "Approved.")]:
        response = client.post(
            "/api/claims/CLM-1001/steps",
            json={"thread_id": "thread-1", "kind": kind, "text": text},
        )
        assert response.status_code == 200
    steps = client.get("/api/claims/CLM-1001/steps").json()
    assert [(step["kind"], step["text"]) for step in steps] == [
        ("tool_call", "get_claim()"),
        ("message", "Approved."),
    ]
    assert steps[0]["thread_id"] == "thread-1"
    assert steps[0]["step_id"] < steps[1]["step_id"]


def test_steps_of_an_unknown_claim(client):
    assert client.get("/api/claims/CLM-9999/steps").status_code == 404
    step = {"thread_id": "t", "kind": "message", "text": "x"}
    assert client.post("/api/claims/CLM-9999/steps", json=step).status_code == 404


def test_step_kind_is_checked(client):
    step = {"thread_id": "t", "kind": "chat", "text": "x"}
    assert client.post("/api/claims/CLM-1001/steps", json=step).status_code == 422


def test_reset_clears_decisions_and_steps(client):
    decide(client, "CLM-1001", "approve", 420)
    step = {"thread_id": "t", "kind": "message", "text": "x"}
    client.post("/api/claims/CLM-1001/steps", json=step)
    client.post("/api/reset")
    with closing(db.connect()) as conn:
        assert conn.execute("SELECT COUNT(*) FROM steps").fetchone()[0] == 0
    assert client.get("/api/claims/CLM-1001").json()["decision"] is None
