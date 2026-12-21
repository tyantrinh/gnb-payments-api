# Published report permissions

`POST /api/reports/publish` creates a private temporary file in `GNB_REPORTS_DIR`
before writing report contents. Publication replaces the destination atomically.
New and replaced reports use owner-only read and write permissions (`0600`).

Run report consumers as the service account or arrange access separately.
Existing reports retain their previous permissions until republished.
