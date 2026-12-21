from gnb.db import get_db


def user_roles(app):
    with app.app_context():
        return dict(get_db().execute("SELECT id, role FROM customers"))


def test_set_role_preserves_apostrophe_and_updates_only_selected_user(app, client):
    expected = user_roles(app)
    user_id = next(iter(expected))
    role = "auditor's assistant"
    expected[user_id] = role

    response = client.post(f"/admin/users/{user_id}/role", json={"role": role})

    assert response.status_code == 200
    assert response.get_json() == {"updated": True}
    assert user_roles(app) == expected


def test_set_role_unmatched_identifier_leaves_roles_unchanged(app, client):
    before = user_roles(app)
    client.post("/admin/users/unknown/role", json={"role": "auditor"})
    assert user_roles(app) == before
