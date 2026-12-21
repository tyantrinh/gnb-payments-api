# Import a rewards ledger

`POST /api/cards/rewards/import` still accepts a multipart file named `ledger`.
Send JSON instead of a Python pickle. The file must contain an array of nonempty
JSON objects, one per entry. The importer counts records and does not require
specific fields.

For example, `[{"points": 10}, {"points": -3}]` returns `{"entries": 2}`.
An empty array returns `{"entries": 0}`. Invalid JSON, legacy pickle files
and ledgers that do not match this structure return HTTP 400.
