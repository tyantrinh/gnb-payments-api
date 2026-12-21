# Watchlist search

`GET /api/kyc/watchlist/search?pattern=A.B` counts lines containing the literal,
case-sensitive text `A.B`. The period is not a wildcard. Regular expressions are
not supported.

`hits` counts each matching line once. An empty or omitted `pattern` matches
every line.
