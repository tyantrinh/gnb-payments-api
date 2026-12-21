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

## Loan amortization

`POST /api/loans/amortization` accepts a finite numeric `principal` and a
`payment_formula` string of up to 256 characters. For example,
`{"principal": 1200, "payment_formula": "principal / 12"}` returns `{"payment": 100.0}`.
Use only `principal`, real numbers, parentheses and `+`, `-`, `*`, `/`, `**`.
Function calls, invalid arithmetic and non-finite values return HTTP 400.

## Security

- GitHub code scanning (CodeQL `security-extended`) and Dependabot run on every push and pull request.
- Findings are tracked in Jira project **GNB**.
- `main` is protected: changes land only through reviewed pull requests. See `AGENTS.md` for the AI-assisted development policy (GNB-SEC-001).

---

Gotham National Bank is fictional. This repository is a demonstration codebase that intentionally contains vulnerabilities. Do not deploy it.
