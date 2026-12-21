from unittest.mock import patch


def test_publish_does_not_change_permissions_by_path(client, tmp_path, monkeypatch):
    monkeypatch.setattr("gnb.config.REPORTS_DIR", str(tmp_path))
    target = tmp_path / "monthly.csv"
    with patch("gnb.routes.reports.os.chmod") as chmod:
        response = client.post("/api/reports/publish", json={
            "name": target.name, "content": "monthly report\n",
        })

    assert response.status_code == 200
    assert response.get_json() == {"published": str(target)}
    assert target.read_text() == "monthly report\n"
    chmod.assert_not_called()
