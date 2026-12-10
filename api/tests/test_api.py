def test_health(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_frontend_is_served(client):
    res = client.get("/")
    assert res.status_code == 200
    assert "家計簿アプリ" in res.text
