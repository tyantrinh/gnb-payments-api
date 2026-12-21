# Upload a loan document

`POST /api/loans/documents` takes a multipart `document` and a plain `name`,
such as `agreement-1.pdf`. Use that same name for signing. The service stores
the file in the existing `GNB_UPLOAD_DIR/loans` directory and returns
`{"saved": true}`. Downloads still read separately from `GNB_STATEMENTS_DIR/loans`.

Names must be nonempty, at most 255 characters, unchanged by `secure_filename`
and must not start with a hyphen. Invalid names, directories and symbolic links
return HTTP 400. A completed upload replaces the destination atomically. The
server requires POSIX directory-relative file operations with no-follow support.
