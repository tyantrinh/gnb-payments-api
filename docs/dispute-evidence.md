# Fetch dispute evidence

Set `GNB_DISPUTE_EVIDENCE_URLS` to a whitespace-separated list of approved
HTTPS URLs on port 443. The default is an empty list. Only include documents
the endpoint is allowed to return.

For `POST /api/cards/disputes/evidence`, send the exact configured URL,
including its path and query, in the JSON field `evidence_url`:

```json
{"evidence_url": "https://evidence.gnb-partners.example/documents/receipt.pdf?version=2"}
```

The endpoint returns the document bytes on success. Unapproved destinations
and nonpublic DNS answers return HTTP 400. Redirects are not followed.
Partner errors, redirects and connection failures return HTTP 502.
