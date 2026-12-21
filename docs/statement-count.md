# Count statement directory entries

`GET /api/statements/count?dir=account-1/2026` counts the visible files and
subdirectories directly inside that directory. It returns `{"count": 2}` for
two visible entries. Hidden entries and nested contents are not counted.

Omit `dir`, leave it empty or use `.` to count the statement root. Missing
directories return zero. Absolute paths, parent components, symbolic links
and names changed by `secure_filename` return HTTP 400.
