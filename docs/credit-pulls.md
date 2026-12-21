# Credit pull requests

`POST /api/loans/credit-pull` accepts a JSON object with an `ssn` field.
Use a string containing nine ASCII digits or the format `DDD-DD-DDDD`.
Nine-digit integers are also accepted, but cannot preserve leading zeros.

Success returns a JSON `report`. Invalid input returns HTTP 400 without
starting the bureau client. If the client fails, the API returns HTTP 502
without exposing its command or error output.
