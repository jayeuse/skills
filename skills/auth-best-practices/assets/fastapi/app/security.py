import hashlib
import re
import secrets
import unicodedata

from pwdlib import PasswordHash

_hasher = PasswordHash.recommended()  # Argon2id

# A starter list. Before real use, load a large list of leaked passwords from a file.
COMMON = frozenset(
    {
        "123456789012345",
        "1234567890123456",
        "abcdefghijklmnop",
        "correcthorsebatterystaple",
        "iloveyouiloveyou",
        "passwordpassword",
        "passwordpassword123",
        "qwertyuiopasdfgh",
        "qwertyuiop123456",
        "thequickbrownfox",
        "welcometothejungle",
    }
)


def _normalize(password: str) -> str:
    # The same characters typed on two keyboards must give the same bytes.
    return unicodedata.normalize("NFC", password)


def _letters_and_digits(text: str) -> str:
    return re.sub(r"[\W_]", "", text.lower())


def hash_password(password: str) -> str:
    return _hasher.hash(_normalize(password))


def verify_password(password: str, hashed: str) -> tuple[bool, str | None]:
    """Also return a new hash when the stored one uses old parameters."""
    return _hasher.verify_and_update(_normalize(password), hashed)


def new_token() -> str:
    return secrets.token_urlsafe(32)  # 256 bits


def unusable_hash() -> str:
    """For an account with no password yet: nothing can match it."""
    return hash_password(new_token())


# Verified when the account is unknown, so both cases take the same time.
DUMMY_HASH = unusable_hash()


def token_digest(token: str) -> str:
    """Store this, never the token. A fast hash is enough for a random value."""
    return hashlib.sha256(token.encode()).hexdigest()


def password_problem(
    password: str, username: str, app_name: str, min_length: int
) -> str | None:
    """Length and guessable choices only. No composition rules, no expiry."""
    if len(password) < min_length:
        return f"Use at least {min_length} characters."
    plain = _letters_and_digits(password)
    if username in password.lower():
        return "Do not include the username."
    name = _letters_and_digits(app_name)
    if len(name) >= 4 and name in plain:
        return "Do not include the name of this app."
    if len(set(password)) < 5 or plain in COMMON:
        return "That password is easy to guess. Try a short sentence."
    return None
