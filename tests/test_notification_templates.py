from unittest.mock import patch

from lxml import etree


def test_template_import_disables_entity_resolution_and_network_access(client):
    with patch("gnb.routes.notifications.etree.XMLParser", wraps=etree.XMLParser) as parser:
        resp = client.post(
            "/api/notifications/templates/import",
            data=b"<templates><template>Welcome</template><template>Notice</template></templates>",
            content_type="application/xml",
        )

    assert resp.status_code == 200
    assert resp.get_json() == {"templates": 2}
    assert parser.call_args.kwargs["resolve_entities"] is False
    assert parser.call_args.kwargs["no_network"] is True
