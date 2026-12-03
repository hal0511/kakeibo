def test_health(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_frontend_is_served(client):
    res = client.get("/")
    assert res.status_code == 200
    assert "家計簿アプリ" in res.text


def test_create_and_list_categories(client):
    res = client.post("/api/categories", json={"name": "食費"})
    assert res.status_code == 201
    assert res.json()["default_owner_share_pct"] == 50

    res = client.post(
        "/api/categories",
        json={"name": "水道代", "is_fixed_cost": True, "monthly_budget": 4000},
    )
    assert res.status_code == 201

    names = [c["name"] for c in client.get("/api/categories").json()]
    assert names == ["食費", "水道代"]


def test_duplicate_category_is_rejected(client):
    client.post("/api/categories", json={"name": "食費"})
    res = client.post("/api/categories", json={"name": "食費"})
    assert res.status_code == 409


def test_share_pct_out_of_range_is_rejected(client):
    res = client.post("/api/categories", json={"name": "旅費", "default_owner_share_pct": 120})
    assert res.status_code == 422
