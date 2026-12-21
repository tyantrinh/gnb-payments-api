# Merchant verification

Set `GNB_MERCHANT_VERIFICATION_URLS` to a whitespace-separated list of approved
HTTPS endpoints on port 443 before starting the API. No destinations are
enabled by default. For example, if the configured endpoint is
`https://merchant.gnb-partners.example/verify`, send this JSON to
`POST /api/cards/merchant/verify`:

```json
{"merchant_url": "https://merchant.gnb-partners.example/verify"}
```

The URL must match a configured entry exactly, including the path and query.
Unlisted destinations and nonpublic DNS answers return HTTP 400. The API
reports `reachable: true` only for a verified HTTPS 2xx response. It does not
follow redirects.
