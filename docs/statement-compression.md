# Compress statements

Send `POST /api/statements/compress` with `{"archive_name":"monthly-01"}`.
The endpoint creates `monthly-01.zip` under `GNB_STATEMENTS_DIR` and returns
`{"archive":"monthly-01"}`. Repeating the request replaces that archive.

Use a plain filename of 1–251 characters without spaces or directory components.
Invalid names and linked destinations return HTTP 400. The ZIP preserves
subdirectories and skips symbolic links, the output archive and staging directories.
