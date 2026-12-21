# Credential escrow retired

Stop sending credentials to `POST /api/reports/credentials/escrow`. The endpoint now returns HTTP `410 Gone` instead of `200 OK` with `stored: true`. Do not retry the request.

```json
{"stored": false, "error": "credential escrow is no longer supported"}
```

The handler does not read the request body or store credentials. It leaves any existing `escrow.txt` untouched. Operators should restrict access to legacy files, rotate affected credentials and follow their approved process for secure disposal.
