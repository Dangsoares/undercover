from contextlib import closing

from agent import main as agent
from backend import db, runner
from backend.tests.helpers import decide


def status_of(claim_id):
    with closing(db.connect()) as conn:
        sql = "SELECT status FROM claims WHERE claim_id = ?"
        return conn.execute(sql, (claim_id,)).fetchone()["status"]


def steps_of(client, claim_id):
    return [
        (step["kind"], step["text"])
        for step in client.get(f"/api/claims/{claim_id}/steps").json()
    ]


def test_get_instructions(client):
    text = client.get("/api/instructions").json()["text"]
    assert text == runner.INSTRUCTIONS.read_text(encoding="utf-8")
    assert text.startswith("You are the UnderCover Agent.")


def test_run_agent_works_the_claim_in_the_background(client, monkeypatch):
    seen = []

    def fake_run(claim_id, thread_id):
        seen.append((claim_id, thread_id, status_of(claim_id)))
        decide(client, claim_id, "decline", 0)

    monkeypatch.setattr(agent, "run", fake_run)
    response = client.post("/api/claims/CLM-1001/run")
    assert response.status_code == 202
    thread_id = response.json()["thread_id"]
    assert response.json() == {"claim_id": "CLM-1001", "thread_id": thread_id}
    assert seen == [("CLM-1001", thread_id, "in_progress")]
    assert status_of("CLM-1001") == "decided"
    assert steps_of(client, "CLM-1001") == [
        ("status", "The agent started work."),
        ("status", "The agent finished."),
    ]


def test_run_agent_needs_a_waiting_claim(client):
    decide(client, "CLM-1001", "decline", 0)
    response = client.post("/api/claims/CLM-1001/run")
    assert response.status_code == 409
    assert response.json()["detail"] == "Claim CLM-1001 is not waiting"
    assert client.post("/api/claims/CLM-9999/run").status_code == 404


def test_a_failed_run_puts_the_claim_back(client, monkeypatch):
    def fake_run(claim_id, thread_id):
        raise RuntimeError("model unavailable")

    monkeypatch.setattr(agent, "run", fake_run)
    client.post("/api/claims/CLM-1001/run")
    assert status_of("CLM-1001") == "waiting"
    assert steps_of(client, "CLM-1001")[1:] == [
        ("error", "The agent failed: model unavailable"),
        (
            "status",
            "The agent stopped without a decision, so the claim is back in the queue.",
        ),
    ]


def test_a_run_without_a_decision_puts_the_claim_back(client, monkeypatch):
    monkeypatch.setattr(agent, "run", lambda claim_id, thread_id: "Done.")
    client.post("/api/claims/CLM-1001/run")
    assert status_of("CLM-1001") == "waiting"
    assert steps_of(client, "CLM-1001")[-1][0] == "status"


def test_startup_frees_interrupted_claims(client):
    with closing(db.connect()) as conn, conn:
        db.set_status(conn, "CLM-1002", "in_progress")
        db.add_step(conn, "CLM-1002", "thread-9", "status", "The agent started work.")
    db.init()
    assert status_of("CLM-1002") == "waiting"
    last = client.get("/api/claims/CLM-1002/steps").json()[-1]
    assert last["kind"] == "error"
    assert last["thread_id"] == "thread-9"
