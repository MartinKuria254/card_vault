"""
Symmetric encryption for vault fields using Fernet (AES-128-CBC + HMAC).

- encrypt_data: called before saving card number, CVV, and expiry so the database
  never stores plaintext PCI-sensitive values.
- decrypt_data: used only in server-side views authorized for full card data (ADMIN),
  or internally when masking (decrypt then show last 4 only for STAFF/VIEWER).

The encryption key should be separate from SECRET_KEY in production (env CARD_ENCRYPTION_KEY).
"""
from __future__ import annotations

import base64
import hashlib

from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings


def _fernet() -> Fernet:
    key = getattr(settings, "CARD_ENCRYPTION_KEY", None)
    if key:
        return Fernet(key.encode() if isinstance(key, str) else key)
    # Deterministic dev fallback: never use in production without CARD_ENCRYPTION_KEY.
    derived = hashlib.sha256(settings.SECRET_KEY.encode()).digest()
    return Fernet(base64.urlsafe_b64encode(derived))


def encrypt_data(plain_text: str) -> str:
    """Encrypt UTF-8 text; returns ASCII token safe for TextField storage."""
    if plain_text is None:
        raise ValueError("Cannot encrypt None")
    return _fernet().encrypt(plain_text.encode("utf-8")).decode("ascii")


def decrypt_data(cipher_text: str) -> str:
    """Decrypt Fernet token back to UTF-8 string. Raises on tampering or wrong key."""
    if not cipher_text:
        raise ValueError("Cannot decrypt empty ciphertext")
    try:
        return _fernet().decrypt(cipher_text.encode("ascii")).decode("utf-8")
    except InvalidToken as e:
        raise ValueError("Invalid or corrupted ciphertext") from e


def mask_card_number(plain_number: str) -> str:
    """
    Masking: non-admin roles must never see full PAN.
    Show only last 4 digits; preceding digits replaced with groups of *.
    Example: 4111111111111111 -> **** **** **** 1111
    """
    digits = "".join(c for c in plain_number if c.isdigit())
    if len(digits) < 4:
        return "****"
    last4 = digits[-4:]
    # Visual groups of 4 for typical 13–19 digit PANs
    masked_len = len(digits) - 4
    groups = []
    remaining = masked_len
    while remaining > 0:
        take = min(4, remaining)
        groups.append("*" * take)
        remaining -= take
    groups.append(last4)
    return " ".join(groups)
