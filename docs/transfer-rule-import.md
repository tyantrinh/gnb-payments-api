# Transfer rule imports

Send an `application/json` body to `POST /api/transfers/rules/import` instead
of Python marshal data. Use one nonempty object with nonblank field names,
or a nonempty array of such objects.

For example, `{"daily_limit":5000}` returns `{"rules":"{'daily_limit': 5000}"}`.
Invalid input returns HTTP 400, including an array with any invalid entry.
