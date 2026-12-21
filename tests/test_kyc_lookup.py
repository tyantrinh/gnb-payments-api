def test_customer_lookup_matches_apostrophes_literally(client, tmp_path, monkeypatch):
    sanctions = tmp_path / "sanctions.xml"
    sanctions.write_text("<entries><entry><name>O'Brien Labs</name></entry></entries>")
    monkeypatch.setattr("gnb.routes.kyc.SANCTIONS_XML", str(sanctions))

    for name, count in [("O'Brien Labs", 1), ("OBrien Labs", 0)]:
        resp = client.get("/api/kyc/customers/lookup", query_string={"name": name})
        assert resp.status_code == 200
        assert resp.get_json() == {"matches": count}
