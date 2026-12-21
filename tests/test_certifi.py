import ssl

import certifi


def test_ca_bundle_excludes_emsign_ecc_g3():
    context = ssl.create_default_context(cafile=certifi.where())
    names = {
        value
        for ca in context.get_ca_certs()
        for entry in ca["subject"]
        for key, value in entry
        if key == "commonName"
    }
    assert "emSign ECC Root CA - G3" not in names
