import pytest


@pytest.mark.parametrize("query,hits", [
    ({"pattern": "A.B"}, 1),
    ({"pattern": "["}, 1),
    ({"pattern": "Labs"}, 2),
    ({"pattern": "labs"}, 0),
    ({"pattern": ""}, 4),
    ({}, 4),
])
def test_watchlist_counts_lines_containing_literal_text(client, tmp_path, monkeypatch, query, hits):
    watchlist = tmp_path / "sanctions.xml"
    watchlist.write_text(
        "<entries>\n"
        "<entry>A.B Labs [A.B]</entry>\n"
        "<entry>ACB Labs</entry>\n"
        "</entries>\n"
    )
    monkeypatch.setattr("gnb.routes.kyc.SANCTIONS_XML", str(watchlist))

    resp = client.get("/api/kyc/watchlist/search", query_string=query)
    assert resp.status_code == 200
    assert resp.get_json() == {"hits": hits}
