# GNB Payments API

Payments, transfers, cards, loans, and KYC services for Gotham National Bank retail banking.
Python 3.12, Flask 2.2, SQLite for local development.

## Commands

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt   # setup
.venv/bin/python -m pytest -q                                            # tests (must pass before every PR)
.venv/bin/python wsgi.py                                                 # run locally on :8080
```

## Change workflow (policy GNB-SEC-001)

Changes reach `main` through pull requests. Factory enforces policy GNB-SEC-001 with the hooks and permission rules in `.factory/`, and GitHub branch protection backs it up on `main`.

1. Work on one Jira ticket at a time. Branch from the latest `origin/main` as `fix/GNB-<number>-<short-slug>`.
2. Commit messages start with the ticket key, for example `GNB-42: Parameterize account search query`.
3. Run the test suite before pushing. Add a regression test for every security fix.
4. Push the feature branch with `git push -u origin <branch>` and open a pull request with `gh pr create --base main`.
   The PR title starts with the ticket key and the body links the Jira ticket and the GitHub code scanning or Dependabot alert.
5. Pull requests are merged by a human reviewer.
6. If Factory blocks a command under GNB-SEC-001, report the block to the user and do not try another way around it.

## Security findings

- Open findings are tracked in the Jira project **GNB** (one ticket per finding), mirrored from GitHub code scanning (CodeQL `security-extended`) and Dependabot alerts.
- To fix a ticket, use the `remediate-jira-ticket` skill.
- Keep fixes minimal and scoped to the ticket. Do not change unrelated behavior or public API shapes.

## Secure coding standards

- SQL: always use parameterized queries (`?` placeholders). Never build SQL with f-strings, `%`, `.format()`, or concatenation.
- Never pass request data to `eval`, `exec`, `pickle`, `marshal`, `os.system`, `subprocess` with `shell=True`, or `jinja2.Template`.
- Validate file names with `werkzeug.utils.secure_filename` and confirm resolved paths stay inside the intended directory.
- Outbound HTTP calls go only to allow-listed partner hosts, always with TLS verification on.
- Never log or persist passwords, one-time passwords, card numbers, CVVs, or SSNs. Hash passwords with a slow, salted KDF.
