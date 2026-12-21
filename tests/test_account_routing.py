from gnb.db import get_db


def test_routing_lookup_treats_apostrophe_as_data(app, client):
    routing = "test'route"
    with app.app_context():
        db = get_db()
        db.execute("UPDATE accounts SET routing_number = ? WHERE id = ?", (routing, 100))
        db.commit()

    resp = client.get("/api/accounts/routing", query_string={"routing": routing})

    assert resp.status_code == 200
    assert resp.get_json() == [{"id": 100}]
