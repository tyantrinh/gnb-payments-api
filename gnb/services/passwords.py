import re

from werkzeug.security import check_password_hash, generate_password_hash


_METHOD = "pbkdf2:sha256:600000"


def hash_password(password: str) -> str:
    return generate_password_hash(password, method=_METHOD, salt_length=16)


def verify_password(stored: str | None, password: str) -> str | None:
    """Return the verified hash to retain, upgrading legacy records on success."""
    if isinstance(stored, str) and stored.startswith(f"{_METHOD}$"):
        try:
            return stored if check_password_hash(stored, password) else None
        except (TypeError, ValueError):
            return None

    # Do the slow work for unknown users and failed legacy logins as well.
    replacement = hash_password(password)
    if not isinstance(stored, str) or not re.fullmatch(r"[0-9a-f]{32}|[0-9a-f]{40}", stored):
        return None

    # Werkzeug 2.2 accepts unsalted records as method$$digest. Never write this format.
    method = "md5" if len(stored) == 32 else "sha1"
    return replacement if check_password_hash(f"{method}$${stored}", password) else None
