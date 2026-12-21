from io import BytesIO
from unittest.mock import patch

from lxml import etree


def test_aml_report_disables_entity_resolution_and_network_access(client):
    report = BytesIO(b"<report><entry/><entry/></report>")
    with patch("gnb.routes.kyc.etree.XMLParser", wraps=etree.XMLParser) as parser:
        resp = client.post("/api/kyc/aml/report", data={"report": (report, "report.xml")})

    assert resp.status_code == 200
    assert resp.get_json() == {"entries": 2}
    assert parser.call_args.kwargs["resolve_entities"] is False
    assert parser.call_args.kwargs["no_network"] is True
