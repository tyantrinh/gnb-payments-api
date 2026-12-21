# Statement signature uploads

`POST /api/statements/signature` uses the multipart `filename` field, not the
original name of the `signature` file. Supply one nonempty filename unchanged
by `secure_filename`, up to 255 characters, such as `account-1.png`.

The endpoint returns HTTP 400 for invalid names, directories and symbolic links.
Valid uploads create or replace a file directly in `GNB_UPLOAD_DIR` and return
`{"saved": true}`. An interrupted upload leaves the previous file intact.
