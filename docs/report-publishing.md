# Publish a report

`POST /api/reports/publish` accepts a JSON `name`, such as `annual-2026.csv`,
and optional text `content`. It returns the published path in `published`.
Omitting `content` creates an empty report.

Use one nonempty filename, at most 255 characters, unchanged by `secure_filename`.
Invalid names, directories and symbolic links return HTTP 400. The server
stages the report under `GNB_REPORTS_DIR` and replaces the destination only
once the write completes.
