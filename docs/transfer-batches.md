# Transfer batches

`POST /api/transfers/batch` accepts a JSON array, either as the multipart
file field `batch` or directly as an `application/json` request body.
For example, `[{"from_account":100,"to_account":200,"amount":25,"memo":"Rent"}]`
returns `{"count":1}`.

Each entry needs integer `from_account` and `to_account` values, a finite
numeric `amount`, and optionally a string `memo`. Invalid entries, malformed
JSON and legacy pickle uploads return HTTP 400 for the entire batch.
