from datetime import datetime, timezone

from tests.conftest import auth_headers


def test_create_session(client):
    headers = auth_headers(client)

    created_client = client.post(
        "/api/v1/clients",
        json={"name": "Ana", "default_session_value": 200},
        headers=headers,
    )
    assert created_client.status_code == 201
    client_id = created_client.json()["id"]

    payload = {
        "client_id": client_id,
        "scheduled_at": datetime.now(timezone.utc).isoformat(),
        "duration_minutes": 50,
        "value": 200,
        "status": "PENDENTE",
        "revenue_type": "PARTICULAR",
    }
    res = client.post("/api/v1/sessions", json=payload, headers=headers)
    assert res.status_code == 201
    assert res.json()["client_id"] == client_id
