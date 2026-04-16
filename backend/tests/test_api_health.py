def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_cards_list_empty(client):
    r = client.get("/cards")
    assert r.status_code == 200
    assert isinstance(r.json(), list)
