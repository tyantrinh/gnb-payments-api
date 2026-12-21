# Transfer template imports

Send a JSON object directly to `POST /api/transfers/templates/import` with
`Content-Type: application/json`. For example, `{"memo":"Rent"}` returns
`{"imported":"{'memo': 'Rent'}"}`. The `imported` field remains a string.

Include at least one field and use nonblank field names. Malformed input,
non-object values and legacy base64-encoded pickles return HTTP 400.
