from datetime import date

from tests.conftest import auth_headers


def test_create_transaction(client):
    headers = auth_headers(client)
    payload = {
        "entry_type": "ENTRADA",
        "description": "Sessão paga",
        "amount": 180,
        "status": "PAGO",
        "due_date": date.today().isoformat(),
        "paid_date": date.today().isoformat(),
    }
    res = client.post("/api/v1/transactions", json=payload, headers=headers)
    assert res.status_code == 201
    assert res.json()["description"] == "Sessão paga"

    listing = client.get("/api/v1/transactions", headers=headers)
    assert listing.status_code == 200
    assert len(listing.json()) >= 1
