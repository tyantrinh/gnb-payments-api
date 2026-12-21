from gnb.db import get_db


def test_search_users_matches_substring_with_apostrophe(app, client):
    username = "test.o'neil"
    with app.app_context():
        db = get_db()
        user_id = db.execute("INSERT INTO customers (username) VALUES (?)", (username,)).lastrowid
        db.commit()

    response = client.get("/admin/users/search", query_string={"q": "O'Ne"})
    assert response.status_code == 200
    assert response.get_json() == [{"id": user_id, "username": username, "role": "customer"}]
