# Download a loan document

`GET /api/loans/documents?name=loan-1/schedule.pdf` returns the bytes of the
requested document under `GNB_STATEMENTS_DIR/loans`. Direct filenames such as
`terms.pdf` also work.

Use a relative path with nonempty components of at most 255 characters each,
unchanged by `secure_filename`. Invalid paths return HTTP 400. Missing files,
directories and symbolic links return HTTP 404. The server requires POSIX
directory-relative file operations with no-follow support.
