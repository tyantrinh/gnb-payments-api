# Download a biller logo

For `GET /api/payments/billers/logo`, pass an HTTPS URL on
`billers.gnb-partners.example` in the `url` query parameter. The API accepts
port 443 only. It preserves the path and query and does not follow redirects.

Success returns the logo bytes and partner content type, defaulting to `image/png`
if omitted. Invalid origins return HTTP 400. Nonpublic DNS answers, connection
failures, redirects and other non-2xx responses return HTTP 502.
