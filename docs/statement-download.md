# Statement downloads

`GET /api/statements/download?file=account-1/2026-01.pdf` returns the file
as `application/pdf`. A filename at the root, such as `summary.pdf`, also works.

Use a relative path under `GNB_STATEMENTS_DIR`. Each component must be nonempty,
no longer than 255 characters and unchanged by `secure_filename`. Invalid paths
return HTTP 400. Missing files, directories and symbolic links return HTTP 404.
The server requires POSIX directory-relative opens with no-follow support.
