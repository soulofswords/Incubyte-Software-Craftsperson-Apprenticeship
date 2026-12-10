"""Password hashing (PBKDF2-SHA256 from the standard library) and JWT helpers."""

import hashlib
import hmac
import os
from datetime import UTC, datetime, timedelta

import jwt

PBKDF2_ITERATIONS = 310_000
TOKEN_ALGORITHM = "HS256"
TOKEN_LIFETIME = timedelta(hours=12)


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        _, iterations, salt_hex, digest_hex = stored_hash.split("$")
    except ValueError:
        return False
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), bytes.fromhex(salt_hex), int(iterations)
    )
    return hmac.compare_digest(digest.hex(), digest_hex)


def create_access_token(user_id: int, role: str, secret: str) -> str:
    now = datetime.now(UTC)
    payload = {"sub": str(user_id), "role": role, "iat": now, "exp": now + TOKEN_LIFETIME}
    return jwt.encode(payload, secret, algorithm=TOKEN_ALGORITHM)


def decode_access_token(token: str, secret: str) -> dict:
    """Returns the token payload, raising jwt.PyJWTError when it is invalid or expired."""
    return jwt.decode(token, secret, algorithms=[TOKEN_ALGORITHM])
