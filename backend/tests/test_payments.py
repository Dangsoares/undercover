from contextlib import closing

from backend import db
from backend.tests.helpers import decide, pay


def sign_off(client, claim_id, handler_id):
    return client.post(
        f"/api/claims/{claim_id}/sign-off", json={"handler_id": handler_id}
    )


def test_pay_an_approval_within_the_limit(client):
    decide(client, "CLM-1001", "approve", 420)
    response = pay(client, "CLM-1001", 420)
    assert response.status_code == 200
    payment = client.get("/api/claims/CLM-1001").json()["payment"]
    assert payment["amount"] == 420.0
    assert payment["paid_at"]


def test_a_claim_is_paid_once(client):
    decide(client, "CLM-1001", "approve", 420)
    pay(client, "CLM-1001", 420)
    response = pay(client, "CLM-1001", 420)
    assert response.status_code == 409
    assert response.json()["detail"] == "Claim CLM-1001 is already paid"


def test_payment_must_match_the_payout(client):
    decide(client, "CLM-1001", "approve", 420)
    response = pay(client, "CLM-1001", 400)
    assert response.status_code == 409
    assert response.json()["detail"] == (
        "The payment must be the approved payout of $420.00"
    )


def test_only_approved_claims_are_paid(client):
    assert pay(client, "CLM-1001", 420).status_code == 409
    decide(client, "CLM-1001", "decline", 0)
    assert pay(client, "CLM-1001", 420).status_code == 409
    decide(client, "CLM-1002", "refer", 0)
    response = pay(client, "CLM-1002", 100)
    assert response.status_code == 409
    assert response.json()["detail"] == "Claim CLM-1002 is not approved"


def test_payment_over_the_limit_is_blocked_until_sign_off(client):
    decide(client, "CLM-1003", "approve", 3750)
    response = pay(client, "CLM-1003", 3750)
    assert response.status_code == 403
    assert response.json()["detail"] == (
        "A payout over $1,000.00 needs a handler's sign-off"
    )
    claim = client.get("/api/claims/CLM-1003").json()
    assert claim["payment"] is None
    assert claim["status"] == "awaiting_sign_off"


def test_payment_at_the_limit_needs_no_sign_off(client):
    decide(client, "CLM-1002", "approve", 1000)
    assert pay(client, "CLM-1002", 1000).status_code == 200


def test_sign_off_pays_the_claim(client):
    decide(client, "CLM-1003", "approve", 3750)
    response = sign_off(client, "CLM-1003", "HND-01")
    assert response.status_code == 200
    claim = response.json()
    assert claim["status"] == "decided"
    assert claim["payment"]["amount"] == 3750.0
    assert claim["sign_off"]["handler_id"] == "HND-01"
    assert claim["sign_off"]["handler_name"] == "Dana Whitfield"
    assert claim["sign_off"]["signed_off_at"]


def test_sign_off_needs_a_claim_waiting_for_it(client):
    decide(client, "CLM-1001", "approve", 420)
    response = sign_off(client, "CLM-1001", "HND-01")
    assert response.status_code == 409
    assert response.json()["detail"] == "Claim CLM-1001 is not waiting for sign-off"


def test_sign_off_by_an_unknown_handler(client):
    decide(client, "CLM-1003", "approve", 3750)
    response = sign_off(client, "CLM-1003", "HND-99")
    assert response.status_code == 404
    assert response.json()["detail"] == "Handler HND-99 not found"


def test_sign_off_by_a_handler_without_authority(client):
    with closing(db.connect()) as conn, conn:
        conn.execute(
            "UPDATE handlers SET record = json_set(record, '$.can_approve_over_limit',"
            " json('false')) WHERE handler_id = 'HND-03'"
        )
    decide(client, "CLM-1003", "approve", 3750)
    response = sign_off(client, "CLM-1003", "HND-03")
    assert response.status_code == 403
    assert client.get("/api/claims/CLM-1003").json()["payment"] is None
