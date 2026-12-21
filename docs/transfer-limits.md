# Transfer limit calculations

`GET /api/transfers/limits` returns `{"limit":5000}` by default. To supply
an expression, use the `expr` query parameter. For example,
`GET /api/transfers/limits?expr=2500*3` returns `{"limit":7500}`.

Use at most 256 characters and only finite real numbers, parentheses and
`+`, `-`, `*`, `/`. Encode a literal `+` as `%2B` in the URL. Unsupported
expressions, non-finite results and division by zero return HTTP 400.
