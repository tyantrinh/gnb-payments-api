# GNB Payments API

Core retail payments service for **Gotham National Bank**: customer accounts, funds transfers, bill pay, cards, loans, statements, KYC/AML document intake, and regulatory reporting.

## Quick start

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
.venv/bin/python wsgi.py   # http://localhost:8080/health
```

## Layout

| Path | Purpose |
| --- | --- |
| `gnb/routes/accounts.py` | Account and customer lookups |
| `gnb/routes/transfers.py` | Internal and scheduled transfers |
| `gnb/routes/payments.py` | Bill pay, payees, card network, ACH |
| `gnb/routes/cards.py` | Card lifecycle, wallets, disputes |
| `gnb/routes/loans.py` | Loan servicing and credit pulls |
| `gnb/routes/statements.py` | Statement rendering and delivery |
| `gnb/routes/kyc.py` | KYC/AML document intake and sanctions screening |
| `gnb/routes/auth.py` | Login, registration, tokens |
| `gnb/routes/notifications.py` | OTP and customer notices |
| `gnb/routes/reports.py` | Regulatory and internal reports |
| `gnb/routes/admin.py` | Back-office operations |
| `gnb/services/crypto.py` | Card data encryption and partner TLS |

## Rendering statements

`POST /api/statements/render` accepts a JSON object with an HTTPS `source_url`
on a host in `STATEMENT_SOURCE_HOSTS` (default: `gothamnationalbank.example`).
The optional `output` must be a plain filename of at most 255 characters,
such as `monthly-01.pdf`, without directories, spaces or shell punctuation.
It defaults to `statement.pdf`.
Invalid arguments return HTTP 400. Success returns `{"rendered": "<filename>"}`.

## Security

- GitHub code scanning (CodeQL `security-extended`) and Dependabot run on every push and pull request.
- Findings are tracked in Jira project **GNB**.
- `main` is protected: changes land only through reviewed pull requests. See `AGENTS.md` for the AI-assisted development policy (GNB-SEC-001).

---

Gotham National Bank is fictional. This repository is a demonstration codebase that intentionally contains vulnerabilities. Do not deploy it.
