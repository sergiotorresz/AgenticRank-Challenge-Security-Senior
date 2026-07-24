from tests.conftest import HEADERS


def test_create_transaction_returns_201(client):
    resp = client.post("/transactions", json={"amount_cents": 5000}, headers=HEADERS)
    assert resp.status_code == 201
    assert resp.json()["amount_cents"] == 5000


def test_list_transactions_scoped_to_caller(client):
    resp = client.get("/transactions", headers=HEADERS)
    assert resp.status_code == 200
    body = resp.json()
    assert isinstance(body, list)
    assert all(t["merchant_id"] == "mrc_northwind" for t in body)


def test_missing_api_key_returns_401(client):
    resp = client.get("/transactions")
    assert resp.status_code == 401
