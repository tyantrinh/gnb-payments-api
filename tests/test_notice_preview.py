import pytest


@pytest.mark.parametrize(("body", "expected"), [
    ("Notice from {{ bank }}", "Notice from Gotham National Bank"),
    ("{{bank}} & {{ bank }}", "Gotham National Bank &amp; Gotham National Bank"),
    ("{{ 1 + 1 }}", "{{ 1 + 1 }}"),
    ("Unfinished {{", "Unfinished {{"),
    ("<b>Update</b>", "&lt;b&gt;Update&lt;/b&gt;"),
])
def test_notice_preview_treats_body_as_text(client, body, expected):
    response = client.post("/admin/notices/preview", data={"body": body})

    assert response.status_code == 200
    assert response.mimetype == "text/html"
    assert response.get_data(as_text=True) == expected
