def test_refreshed_permanent_session_varies_by_cookie(client):
    with client.session_transaction() as session:
        session.permanent = True

    # The health route never reads the session, but Flask refreshes its cookie.
    response = client.get("/health")

    assert response.status_code == 200
    assert "Set-Cookie" in response.headers
    assert "Cookie" in response.vary
