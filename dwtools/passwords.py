"""Strong password generation and strength checking (stdlib only)."""
import math
import secrets
import string

SYMBOLS = "!@#$%^&*()-_=+[]{}<>?"


def generate(length: int = 16, symbols: bool = True) -> str:
    """Generate one strong password guaranteed to mix character classes."""
    if length < 4:
        raise ValueError("length must be at least 4")
    alphabet = string.ascii_letters + string.digits + (SYMBOLS if symbols else "")
    while True:
        pwd = "".join(secrets.choice(alphabet) for _ in range(length))
        if (
            any(c.islower() for c in pwd)
            and any(c.isupper() for c in pwd)
            and any(c.isdigit() for c in pwd)
            and (not symbols or any(c in SYMBOLS for c in pwd))
        ):
            return pwd


def generate_many(count: int = 5, length: int = 16, symbols: bool = True) -> list:
    return [generate(length, symbols) for _ in range(count)]


def strength(password: str) -> dict:
    """Estimate password strength: entropy bits + a human label."""
    pool = 0
    if any(c.islower() for c in password):
        pool += 26
    if any(c.isupper() for c in password):
        pool += 26
    if any(c.isdigit() for c in password):
        pool += 10
    if any(c in string.punctuation for c in password):
        pool += len(string.punctuation)
    bits = round(len(password) * math.log2(pool), 1) if pool else 0.0
    if bits < 40:
        label = "Weak"
    elif bits < 60:
        label = "Fair"
    elif bits < 90:
        label = "Strong"
    else:
        label = "Excellent"
    return {"length": len(password), "entropy_bits": bits, "label": label}
