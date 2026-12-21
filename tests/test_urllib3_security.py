import gzip
from http.server import BaseHTTPRequestHandler, HTTPServer
from importlib.metadata import requires
from pathlib import Path
from threading import Thread
from unittest.mock import patch

import pytest
import requests
import urllib3
from packaging.requirements import Requirement
from packaging.version import Version
from urllib3 import HTTPSConnectionPool, PoolManager
from urllib3.response import HTTPResponse


@pytest.mark.parametrize("ticket, patched_version", [
    ("GNB-116", "2.6.0"),
    ("GNB-117", "2.6.0"),
    ("GNB-118", "2.6.3"),
    ("GNB-119", "2.7.0"),
    ("GNB-120", "2.8.0"),
    ("GNB-121", "2.8.0"),
])
def test_urllib3_pin_covers_security_advisories(ticket, patched_version):
    requirements = Path(__file__).resolve().parents[1] / "requirements.txt"
    pin = next(line.split("==")[1] for line in requirements.read_text().splitlines() if line.startswith("urllib3=="))

    assert Version(pin) >= Version(patched_version), ticket
    assert Version(urllib3.__version__) == Version(pin)


def test_requests_declares_support_for_installed_urllib3():
    dependency = next(Requirement(item) for item in requires("requests") if Requirement(item).name == "urllib3")

    assert Version(urllib3.__version__) in dependency.specifier


@pytest.mark.parametrize("host, expected_cookie", [("first.example", "theme=dark"), ("other.example", None)])
def test_cookie_on_redirect(host, expected_cookie):
    redirect = HTTPResponse(status=302, headers={"Location": f"https://{host}/next"})
    with patch.object(HTTPSConnectionPool, "urlopen", side_effect=[redirect, HTTPResponse(status=200)]) as send:
        PoolManager().request("GET", "https://first.example/", headers={"Cookie": "theme=dark"})

    assert send.call_count == 2
    assert send.call_args.kwargs["headers"].get("Cookie") == expected_cookie


def test_requests_streams_gzip_after_redirect():
    payload = b"partner response" * 128

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/start":
                self.send_response(302)
                self.send_header("Location", "/final")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            data = gzip.compress(payload)
            self.send_response(200)
            self.send_header("Content-Encoding", "gzip")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with requests.Session() as session:
            session.trust_env = False
            with session.get(f"http://127.0.0.1:{server.server_port}/start", stream=True, timeout=5) as response:
                assert response.status_code == 200
                assert len(response.history) == 1
                assert b"".join(response.iter_content(chunk_size=13)) == payload
    finally:
        server.shutdown()
        thread.join(timeout=5)
        server.server_close()
