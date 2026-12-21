# Signing a loan document

Upload the document through `POST /api/loans/documents`, then send its plain
filename to `POST /api/loans/documents/sign` as `{"document":"agreement-1.pdf"}`.
The service looks under the `loans` subdirectory of `GNB_UPLOAD_DIR`.

Unsafe names and symlinks return HTTP 400. Missing documents return HTTP 404.
The service returns `{"signed":true}` only when the signer exits successfully.
A failed or unavailable signer returns HTTP 502 with `{"signed":false}`.
