"""Security primitives: Argon2id, password policy, HS256 JWT, opaque tokens, rate limiting, and log redaction."""

import hashlib
import logging
import re
import secrets
import threading
import time
import uuid
from collections import deque
from datetime import UTC, datetime, timedelta
from functools import lru_cache
from pathlib import Path
from typing import Any

import jwt
from argon2 import PasswordHasher, Type
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError
from fastapi import HTTPException, Request, status

from app.config import get_settings

# Explicit Argon2id hasher per spec 03_DATA_AND_AUTH.md
_password_hasher = PasswordHasher(type=Type.ID)

# Pre-computed dummy hash for constant-time verification when an email is unknown
DUMMY_PASSWORD_HASH: str = _password_hasher.hash("prana-dummy-timing-equalization-secret")


def hash_password(password: str) -> str:
    """Hash a plaintext password using Argon2id."""
    return _password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a plaintext password against an Argon2id hash."""
    try:
        return _password_hasher.verify(password_hash, password)
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False


def verify_dummy_password(password: str) -> None:
    """Perform a dummy Argon2id verification to equalize login timing."""
    verify_password(password, DUMMY_PASSWORD_HASH)


@lru_cache(maxsize=1)
def load_common_passwords(path_str: str) -> frozenset[str]:
    """Load lowercased common passwords from disk."""
    path = Path(path_str)
    if not path.exists():
        return frozenset()
    with path.open("r", encoding="utf-8") as f:
        return frozenset(line.strip().lower() for line in f if line.strip())


def validate_password_policy(password: str) -> None:
    """Validate password length (10-128 chars) and reject common passwords."""
    if len(password) < 10 or len(password) > 128:
        raise ValueError("Password must be between 10 and 128 characters")
    settings = get_settings()
    common = load_common_passwords(str(settings.COMMON_PASSWORDS_PATH))
    if password.lower() in common:
        raise ValueError("Password is too common")


def create_access_token(user_id: str) -> tuple[str, int]:
    """Create an HS256 JWT access token with sub, iat, exp, jti, and type=access."""
    settings = get_settings()
    now = datetime.now(UTC)
    expires_delta = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    exp = now + expires_delta
    payload: dict[str, Any] = {
        "sub": user_id,
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
        "jti": str(uuid.uuid4()),
        "type": "access",
    }
    token = jwt.encode(payload, settings.JWT_SECRET, algorithm="HS256")
    return token, int(expires_delta.total_seconds())


def decode_access_token(token: str) -> dict[str, Any]:
    """Decode and validate an HS256 JWT access token."""
    settings = get_settings()
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET,
            algorithms=["HS256"],
            options={"require": ["sub", "iat", "exp", "jti", "type"]},
        )
    except jwt.PyJWTError as exc:
        raise ValueError("Invalid or expired access token") from exc

    if payload.get("type") != "access" or not isinstance(payload.get("sub"), str):
        raise ValueError("Invalid access token claims")
    return payload


def generate_opaque_token() -> str:
    """Generate a URL-safe 32-byte random token."""
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    """Compute SHA-256 hex digest for opaque token storage and lookup."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


class SlidingWindowRateLimiter:
    """In-memory sliding-window rate limiter for single-worker uvicorn."""

    def __init__(self, cleanup_interval_seconds: float = 60.0) -> None:
        self._lock = threading.Lock()
        self._hits: dict[str, deque[float]] = {}
        self._windows: dict[str, int] = {}
        self._cleanup_interval = cleanup_interval_seconds
        self._last_cleanup = time.monotonic()

    def _prune_stale_keys(self, now: float) -> None:
        """Remove expired timestamps and delete empty key buckets (caller holds lock)."""
        for existing_key in list(self._hits.keys()):
            bucket = self._hits[existing_key]
            window = self._windows.get(existing_key, 60)
            cutoff = now - window
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()
            if not bucket:
                del self._hits[existing_key]
                self._windows.pop(existing_key, None)
        self._last_cleanup = now

    def check(self, key: str, limit: int, window_seconds: int) -> None:
        """Record a hit for key and raise HTTP 429 if the window limit is exceeded."""
        now = time.monotonic()
        cutoff = now - window_seconds
        with self._lock:
            if now - self._last_cleanup >= self._cleanup_interval or len(self._hits) >= 1024:
                self._prune_stale_keys(now)

            bucket = self._hits.get(key)
            if bucket is None:
                bucket = deque()
                self._hits[key] = bucket
            self._windows[key] = window_seconds

            while bucket and bucket[0] <= cutoff:
                bucket.popleft()
            if len(bucket) >= limit:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Too many requests",
                )
            bucket.append(now)

    def reset(self) -> None:
        """Clear all recorded rate-limit state (used in tests)."""
        with self._lock:
            self._hits.clear()
            self._windows.clear()
            self._last_cleanup = time.monotonic()


rate_limiter = SlidingWindowRateLimiter()


def get_client_ip(request: Request) -> str:
    """Extract client IP address from request."""
    if request.client and request.client.host:
        return request.client.host
    return "unknown"


_REDACT_PATTERNS = [
    (re.compile(r"(Bearer\s+)[A-Za-z0-9\-_\.]+", re.IGNORECASE), r"\1[REDACTED]"),
    (re.compile(r"\beyJ[A-Za-z0-9\-_]+\.[A-Za-z0-9\-_]+\.[A-Za-z0-9\-_]+\b"), "[REDACTED_JWT]"),
    (
        re.compile(r"(Authorization|Cookie|Set-Cookie)\s*[:=]\s*[^\r\n]+", re.IGNORECASE),
        r"\1: [REDACTED]",
    ),
    (
        re.compile(
            r"https?://[^\s\"']*(?:fcm\.googleapis\.com|updates\.push\.services\.mozilla\.com|notify\.windows\.com|web\.push\.apple\.com|/push/)[^\s\"']*",
            re.IGNORECASE,
        ),
        "[REDACTED_PUSH_ENDPOINT]",
    ),
    (
        re.compile(r"(password|refresh_token|access_token|token|p256dh|auth|endpoint)\s*[:=]\s*[^\s,;]+", re.IGNORECASE),
        r"\1=[REDACTED]",
    ),
]


def redact_sensitive_text(text: str) -> str:
    """Redact tokens, passwords, and push keys from log strings."""
    result = text
    for pattern, replacement in _REDACT_PATTERNS:
        result = pattern.sub(replacement, result)
    return result


class RedactingFilter(logging.Filter):
    """Logging filter that strips secrets and tokens from log records."""

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = redact_sensitive_text(record.msg)
        if record.args:
            if isinstance(record.args, dict):
                record.args = {
                    k: redact_sensitive_text(v) if isinstance(v, str) else v
                    for k, v in record.args.items()
                }
            elif isinstance(record.args, tuple):
                record.args = tuple(
                    redact_sensitive_text(a) if isinstance(a, str) else a
                    for a in record.args
                )
        return True
