# Test a payment webhook

Send `POST /api/payments/webhooks/test` with a JSON body such as
`{"callback_url":"https://gothamnationalbank.example/hooks/payment"}`.
The URL must use HTTPS on port 443, match `ALLOWED_CALLBACK_DOMAIN` exactly
and use the path `/hooks/payment`. An optional `?channel=test` selects a channel.
Use a single nonempty channel name with ASCII letters, digits, `.`, `_`, `~` or
`-`. Other paths, extra query fields and fragments are rejected. The partner
receives `{"event":"test"}` with the channel encoded separately in the query.

Only a 2xx response sets `delivered` to `true`. The API does not follow redirects
or retry the POST. Invalid destinations return HTTP 400. A failed connection or
nonpublic DNS answer returns HTTP 502.
