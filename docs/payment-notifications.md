# Payment partner notifications

Set `GNB_PAYMENT_NOTIFICATION_URLS` to a whitespace-separated list of approved
HTTPS endpoints on port 443. No endpoints are enabled by default.

`POST /api/payments/notify` still accepts a JSON `partner_url` field. Its value
must match a configured entry exactly, including the path and query. For example:

```json
{"partner_url":"https://billers.gnb-partners.example/notifications/payment"}
```

The server sends a single GET to the configured endpoint. It returns the partner
status in `status` without following redirects. Invalid destinations return
HTTP 400. Nonpublic DNS answers and connection failures return HTTP 502.
