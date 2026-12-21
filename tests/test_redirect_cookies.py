from unittest.mock import patch

import pytest
from urllib3 import HTTPSConnectionPool, PoolManager
from urllib3.response import HTTPResponse


@pytest.mark.parametrize(
    "host, expected_cookie", [("first.example", "theme=dark"), ("other.example", None)]
)
def test_cookie_on_redirect(host, expected_cookie):
    redirect = HTTPResponse(status=302, headers={"Location": f"https://{host}/next"})
    responses = [redirect, HTTPResponse(status=200)]
    with patch.object(HTTPSConnectionPool, "urlopen", side_effect=responses) as send:
        PoolManager().request(
            "GET", "https://first.example/", headers={"Cookie": "theme=dark"}
        )

    assert send.call_count == 2
    assert send.call_args.kwargs["headers"].get("Cookie") == expected_cookie
