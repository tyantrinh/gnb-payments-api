def test_sanctions_check_matches_country_literally(client, tmp_path, monkeypatch):
    sanctions = tmp_path / "sanctions.xml"
    sanctions.write_text(
        "<entries>"
        "<entry><country>Côte d'Ivoire</country><name>Alpha</name></entry>"
        "<entry><country>Canada</country><name>Beta</name></entry>"
        "</entries>",
        encoding="utf-8",
    )
    monkeypatch.setattr("gnb.routes.kyc.SANCTIONS_XML", str(sanctions))

    for country, names in [("Côte d'Ivoire", ["Alpha"]), ("Canada", ["Beta"]), ("Spain", [])]:
        resp = client.get("/api/kyc/sanctions/check", query_string={"country": country})
        assert resp.status_code == 200
        assert resp.get_json() == {"names": names}
