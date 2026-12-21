import ssl
from unittest.mock import patch

from gnb.services.crypto import connect_to_core_banking


def test_core_banking_requires_verified_modern_tls():
    host = "core.example.test"
    with (
        patch("gnb.services.crypto.socket.create_connection") as connect,
        patch.object(ssl.SSLContext, "wrap_socket", autospec=True) as wrap,
    ):
        result = connect_to_core_banking(host)

    connect.assert_called_once_with((host, 8443))
    context = wrap.call_args.args[0]
    wrap.assert_called_once_with(context, connect.return_value, server_hostname=host)
    assert context.minimum_version >= ssl.TLSVersion.TLSv1_2
    assert context.verify_mode == ssl.CERT_REQUIRED
    assert context.check_hostname
    assert result is wrap.return_value
