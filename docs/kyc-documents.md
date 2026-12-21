# Retrieve a KYC document

`GET /api/kyc/documents/customer-1?name=proof.pdf` returns the bytes of
`proof.pdf` directly inside the `customer-1` directory under `GNB_UPLOAD_DIR`.

Use the exact stored customer ID and filename. Both must be single nonempty
components unchanged by Werkzeug's `secure_filename`. Invalid components
return HTTP 400 rather than being silently renamed. Missing files, symbolic
links and non-regular files return HTTP 404.
