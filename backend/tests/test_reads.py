from contextlib import closing

from fastapi.testclient import TestClient

from backend import db
from backend.main import app


def scalar(sql):
    with closing(db.connect()) as conn:
        return conn.execute(sql).fetchone()[0]


def test_startup_loads_the_seed_data(tmp_path, monkeypatch):
    monkeypatch.setenv("UNDERCOVER_DB", str(tmp_path / "fresh.db"))
    with TestClient(app):
        assert scalar("SELECT COUNT(*) FROM claims") == 25
        assert scalar("SELECT COUNT(*) FROM policies") == 50
        assert scalar("SELECT COUNT(*) FROM customers") == 49
        assert scalar("SELECT COUNT(*) FROM plans") == 3
        assert scalar("SELECT COUNT(*) FROM handlers") == 3


def test_startup_keeps_existing_data(client):
    with closing(db.connect()) as conn, conn:
        conn.execute("UPDATE claims SET status = 'decided' WHERE claim_id = 'CLM-1002'")
    db.init()
    assert client.get("/api/claims/CLM-1002").json()["status"] == "decided"


def test_list_claims(client):
    claims = client.get("/api/claims").json()
    assert len(claims) == 25
    assert {claim["status"] for claim in claims} == {"waiting"}
    submitted = [claim["submitted_on"] for claim in claims]
    assert submitted == sorted(submitted)
    assert claims[0] == {
        "claim_id": "CLM-1001",
        "customer_name": "Maya Patel",
        "claim_type": "trip_delay",
        "submitted_on": "2026-06-24",
        "amount_claimed": 420.0,
        "summary": "Flight home canceled by the airline, rebooked the next morning",
        "status": "waiting",
        "decision": None,
        "payout": None,
    }


def test_get_claim(client):
    claim = client.get("/api/claims/CLM-1001").json()
    assert claim["customer_name"] == "Maya Patel"
    assert claim["story"].startswith("My flight home from Rome")
    assert len(claim["items"]) == 3
    assert sum(item["amount"] for item in claim["items"]) == 420.0
    assert len(claim["documents"]) == 4
    assert claim["status"] == "waiting"
    assert claim["decision"] is None
    assert claim["sign_off"] is None
    assert claim["payment"] is None


def test_unknown_claim(client):
    response = client.get("/api/claims/CLM-9999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Claim CLM-9999 not found"}


def test_get_policy(client):
    policy = client.get("/api/policies/POL-2001").json()
    assert policy["plan"] == "premium"
    assert policy["travelers"] == ["Maya Patel"]
    assert policy["plan_details"]["trip_delay_max"] == 800.0
    assert policy["plan_details"]["deductible"] == 50.0


def test_unknown_policy(client):
    assert client.get("/api/policies/POL-9999").status_code == 404


def test_claim_history_leaves_out_contact_details(client):
    history = client.get("/api/customers/CUS-3001/claim-history").json()
    assert history["name"] == "Maya Patel"
    assert [claim["claim_id"] for claim in history["previous_claims"]] == ["CLM-0412"]
    assert not {"email", "phone", "address", "date_of_birth"} & set(history)


def test_policy_wording(client):
    text = client.get("/api/policy-wording").json()["text"]
    assert text.startswith("# UnderCover Travel Insurance: Policy Wording")


def test_list_handlers(client):
    names = [handler["name"] for handler in client.get("/api/handlers").json()]
    assert names == ["Dana Whitfield", "Marcus Oyelaran", "Priya Raman"]


def test_reset_restores_the_seed_data(client):
    with closing(db.connect()) as conn, conn:
        conn.execute("UPDATE claims SET status = 'decided'")
        conn.execute(
            "INSERT INTO decisions VALUES ('CLM-1001', 'decline', 0, 'x', '3', 'now')"
        )
    response = client.post("/api/reset")
    assert response.status_code == 200
    claims = client.get("/api/claims").json()
    assert {claim["status"] for claim in claims} == {"waiting"}
    assert scalar("SELECT COUNT(*) FROM decisions") == 0
