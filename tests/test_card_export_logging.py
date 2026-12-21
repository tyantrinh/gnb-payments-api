import logging

import pytest

from gnb.routes import reports


@pytest.mark.parametrize("count", [0, 2])
def test_card_export_logs_only_record_count(client, monkeypatch, tmp_path, caplog, count):
    cards = [
        {
            "customer_id": f"customer-marker-{i}",
            "card_number": f"card-marker-{i}",
            "cvv": f"code-marker-{i}",
            "expiry": f"expiry-marker-{i}",
        }
        for i in range(count)
    ]
    monkeypatch.setattr(reports, "rows", lambda cursor: cards)
    monkeypatch.setattr(reports.config, "REPORTS_DIR", str(tmp_path))

    with caplog.at_level(logging.INFO, logger="gnb.reports"):
        response = client.get("/api/reports/cards/export")

    assert response.status_code == 200
    assert response.get_json() == {"path": str(tmp_path / "cards.csv")}
    records = [record for record in caplog.records if record.name == "gnb.reports"]
    assert [record.getMessage() for record in records] == [f"Card export complete: {count} records"]
    assert records[0].args == (count,)
