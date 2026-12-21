from unittest.mock import patch

from lxml import etree


def test_kyc_xml_disables_entity_resolution_and_network_access(client):
    with patch("gnb.routes.kyc.etree.XMLParser", wraps=etree.XMLParser) as parser:
        resp = client.post(
            "/api/kyc/documents/xml",
            data=b"<document><id>42</id></document>",
            content_type="application/xml",
        )

    assert resp.status_code == 200
    assert resp.get_json() == {"root": "document"}
    assert parser.call_args.kwargs["resolve_entities"] is False
    assert parser.call_args.kwargs["no_network"] is True
