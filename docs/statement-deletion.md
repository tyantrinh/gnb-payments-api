# Delete an archived statement

`DELETE /api/statements/archive?path=account-1/jan.pdf` deletes one regular
file under `GNB_STATEMENTS_DIR/archive` and returns `{"deleted": true}`.
Direct filenames such as `summary.pdf` also work.

Use a relative path with nonempty components of at most 255 characters each,
unchanged by `secure_filename`. Invalid paths return HTTP 400. Missing files,
directories and symbolic links return HTTP 404. The server requires POSIX
directory-relative file operations with no-follow support.
