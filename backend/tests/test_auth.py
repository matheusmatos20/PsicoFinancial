def test_login_and_me(client):
    login = client.post("/api/v1/auth/login", json={"email": "test@local.com", "password": "123456"})
    assert login.status_code == 200
    data = login.json()
    assert "access_token" in data
    assert "refresh_token" in data

    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {data['access_token']}"})
    assert me.status_code == 200
    assert me.json()["email"] == "test@local.com"


def test_refresh_token(client):
    login = client.post("/api/v1/auth/login", json={"email": "test@local.com", "password": "123456"}).json()
    refresh = client.post("/api/v1/auth/refresh", json={"refresh_token": login["refresh_token"]})
    assert refresh.status_code == 200
    assert "access_token" in refresh.json()
