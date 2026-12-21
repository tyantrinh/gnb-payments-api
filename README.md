# GNB Payments API

Core retail payments service for **Gotham National Bank**: customer accounts, funds transfers, bill pay, cards, loans, statements, KYC/AML document intake, and regulatory reporting.

## Quick start

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
.venv/bin/python wsgi.py   # http://localhost:8080/health
```

## Mainframe encryption

Before calling `legacy_mainframe_encrypt`, mount a dedicated AES data key from
your key management service as a read-only secret. Set `GNB_MAINFRAME_KEY_FILE`
to its path. Use 16, 24, or 32 raw bytes, not encoded text. Do not reuse a card
encryption key. Missing, unreadable, or invalid keys stop encryption.

The helper accepts bytes and returns a random 12-byte nonce, the AES-GCM
ciphertext, and a 16-byte authentication tag, concatenated in that order.
There is no padding or associated data. Verify the tag before using the data.

This format is incompatible with the previous Triple DES/ECB format. Upgrade
readers before switching writers. Track the format and key version separately
from the payload. Migrate existing records through an authorized re-encryption
process and verify them before retiring old keys. The helper does not convert
old records or fall back to the legacy format.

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
