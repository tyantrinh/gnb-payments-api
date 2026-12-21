# Loan risk scores

`POST /api/loans/risk-score` accepts a `scoring_model` string containing a
single assignment to `score`. For example, `{"scoring_model":"score = 80 - 2 * 4"}`
returns `{"score":72}`.

Use at most 256 characters and only real numbers, parentheses, and `+`, `-`,
`*`, `/`, `**`. Powers use floating-point arithmetic. Variable references,
function calls, additional statements, invalid arithmetic and non-finite
intermediate or final values return HTTP 400.
