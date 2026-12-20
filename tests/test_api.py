def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_get_account(client):
    resp = client.get("/api/accounts/100")
    assert resp.status_code == 200
    assert resp.get_json()[0]["customer_id"] == 1


def test_search_by_last_name(client):
    resp = client.get("/api/accounts/search?name=Kyle")
    names = [c["first_name"] for c in resp.get_json()]
    assert names == ["Selina"]


def test_transactions_sorted(client):
    resp = client.get("/api/accounts/200/transactions")
    assert resp.status_code == 200
    assert resp.get_json()[0]["description"] == "Gotham Transit"


def test_create_and_fetch_transfer(client):
    resp = client.post("/api/transfers", json={"from_account": 100, "to_account": 200, "amount": 25.0, "memo": "Rent"})
    assert resp.status_code == 201
    reference = resp.get_json()["reference"]
    fetched = client.get(f"/api/transfers/{reference}").get_json()
    assert fetched[0]["amount"] == 25.0
    assert fetched[0]["memo"] == "Rent"


def test_cancel_transfer(client):
    reference = client.post("/api/transfers", json={"from_account": 100, "to_account": 300, "amount": 5}).get_json()["reference"]
    client.post(f"/api/transfers/{reference}/cancel")
    assert client.get(f"/api/transfers/{reference}").get_json()[0]["status"] == "cancelled"


def test_register_then_login(client):
    resp = client.post("/api/auth/register", json={
        "first_name": "Barbara", "last_name": "Gordon", "email": "barbara@gcpd.example",
        "username": "bgordon", "password": "oracle-2026",
    })
    assert resp.status_code == 201
    login = client.post("/api/auth/login", json={"username": "bgordon", "password": "oracle-2026"})
    assert login.status_code == 200
    assert "token" in login.get_json()


def test_login_rejects_bad_password(client):
    resp = client.post("/api/auth/login", json={"username": "bwayne", "password": "wrong"})
    assert resp.status_code == 401


def test_validate_card(client):
    assert client.get("/api/reports/validate/card?value=4111111111111111").get_json()["valid"] is True
    assert client.get("/api/reports/validate/card?value=abc").get_json()["valid"] is False
