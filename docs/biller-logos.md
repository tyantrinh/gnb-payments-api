# Download a biller logo

Set `GNB_BILLER_LOGO_PATHS` to a whitespace-separated list of approved paths
on `billers.gnb-partners.example`, including any query strings. For example,
`/logo.png /logos/store.png?size=small` enables two logos. No paths are enabled
by default.

For `GET /api/payments/billers/logo`, pass the full HTTPS URL in the `url`
query parameter. The host must match exactly on port 443. The path and query
select a configured entry; the server downloads only that entry and does not
follow redirects.

Success returns the logo bytes and partner content type, defaulting to `image/png`
if omitted. Invalid origins and unlisted paths or queries return HTTP 400.
Nonpublic DNS answers, connection
failures, redirects and other non-2xx responses return HTTP 502.
