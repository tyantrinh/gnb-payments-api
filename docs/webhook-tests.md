# Test a payment webhook

Send `POST /api/payments/webhooks/test` with a JSON body such as
`{"callback_url":"https://gothamnationalbank.example/hooks/payment"}`.
The URL must use HTTPS on port 443 and match `ALLOWED_CALLBACK_DOMAIN`
exactly. The webhook receives `{"event":"test"}` at the supplied path and query.

Only a 2xx response sets `delivered` to `true`. The API does not follow redirects
or retry the POST. Invalid destinations return HTTP 400. A failed connection or
nonpublic DNS answer returns HTTP 502.
