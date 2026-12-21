import gunicorn


def test_gunicorn_uses_strict_header_defaults():
    assert gunicorn.version_info >= (22, 0, 0)

    from gunicorn.config import Config

    config = Config()
    assert config.strip_header_spaces is False
    assert config.permit_obsolete_folding is False
