# GNB Payments API

Core retail payments service for **Gotham National Bank**: customer accounts, funds transfers, bill pay, cards, loans, statements, KYC/AML document intake, and regulatory reporting.

## Quick start

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
.venv/bin/python wsgi.py   # http://localhost:8080/health
```

## KYC document uploads

Send a single filename, not a path, in the multipart `document` field of `POST /api/kyc/upload`.
Use the returned `saved` name: for example, `proof of address.pdf` becomes `proof_of_address.pdf`.
Uploading the same stored name replaces the previous file. Invalid names and destinations
that are directories or symbolic links return HTTP 400.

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

## Security

- GitHub code scanning (CodeQL `security-extended`) and Dependabot run on every push and pull request.
- Findings are tracked in Jira project **GNB**.
- `main` is protected: changes land only through reviewed pull requests. See `AGENTS.md` for the AI-assisted development policy (GNB-SEC-001).

---

Gotham National Bank is fictional. This repository is a demonstration codebase that intentionally contains vulnerabilities. Do not deploy it.
