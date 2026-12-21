import runpy
from unittest.mock import patch

import pytest

from gnb import config


def test_imported_wsgi_app_is_not_in_debug_mode(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATABASE", str(tmp_path / "test.sqlite3"))
    monkeypatch.setenv("GNB_DEBUG", "1")
    assert runpy.run_module("wsgi")["app"].debug is False


@pytest.mark.parametrize("flag", [None, "0", "invalid", "1"])
def test_debug_requires_local_opt_in(tmp_path, monkeypatch, flag):
    monkeypatch.setattr(config, "DATABASE", str(tmp_path / "test.sqlite3"))
    monkeypatch.delenv("GNB_DEBUG", raising=False)
    if flag is not None:
        monkeypatch.setenv("GNB_DEBUG", flag)

    with patch("werkzeug.serving.run_simple") as serve:
        app = runpy.run_module("wsgi", run_name="__main__")["app"]

    debug = flag == "1"
    assert app.debug is debug
    assert serve.call_args.kwargs["use_debugger"] is debug
    assert serve.call_args.kwargs["use_reloader"] is debug
    assert serve.call_args.args[:2] == ("127.0.0.1" if debug else "0.0.0.0", 8080)
