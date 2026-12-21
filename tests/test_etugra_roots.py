import ssl

from requests.certs import where


def test_requests_trust_store_excludes_etugra_roots():
    context = ssl.create_default_context(cafile=where())
    roots = {
        value
        for ca in context.get_ca_certs()
        for entry in ca["subject"]
        for key, value in entry
        if key == "commonName"
    }
    removed = {
        "E-Tugra Certification Authority",
        "E-Tugra Global Root CA ECC v3",
        "E-Tugra Global Root CA RSA v3",
    }
    assert not roots.intersection(removed)
