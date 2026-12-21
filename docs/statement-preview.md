# Preview a statement template

`GET /api/statements/preview` returns the text of `default.html` from
`GNB_STATEMENTS_DIR/templates`. Use `?template=annual/summary.html` to
preview a different file. The endpoint does not render template expressions.

Each relative path component must be nonempty, at most 255 characters and
unchanged by `secure_filename`. Invalid paths return HTTP 400. Missing files,
directories and symbolic links return HTTP 404. The server requires POSIX
directory-relative file operations with no-follow support.
