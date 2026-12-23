"""Token authentication and rate limiting shared by the bot's HTTP controllers."""

import hashlib
import hmac
from collections.abc import Mapping

from src.application.rate_limiting import RateLimiter, RateLimitRequest, RateLimitResult

_ALLOW_RATE_LIMIT_RESULT = RateLimitResult(allowed=True, scope="disabled")


def presented_token(headers: Mapping[str, str] | None) -> str | None:
    """Read the token from `X-Bot-Token` or `Authorization: Bearer`."""
    if not headers:
        return None
    header_token = headers.get("X-Bot-Token")
    if header_token:
        return str(header_token)

    authorization = headers.get("Authorization")
    if not authorization:
        return None
    scheme, _, value = str(authorization).partition(" ")
    if scheme.lower() != "bearer" or not value:
        return None
    return value


def is_authorized(token: str | None, expected_token: str | None) -> bool:
    """Return whether the presented token satisfies the configured one, if any."""
    if not expected_token:
        return True
    if not token:
        return False
    # Compare bytes: compare_digest raises on non-ASCII str, and header values
    # keep undecodable bytes as surrogates.
    return hmac.compare_digest(
        token.encode("utf-8", "surrogateescape"),
        expected_token.encode("utf-8", "surrogateescape"),
    )


def token_fingerprint(token: str) -> str:
    """Return a short hash that identifies a token in rate limit scopes."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()[:12]


def check_rate_limit(
    rate_limiter: RateLimiter | None,
    *,
    scope: str,
    limit: int,
    window_seconds: float,
) -> RateLimitResult:
    """Count one request against `scope`; without a limiter every request is allowed."""
    if rate_limiter is None:
        return _ALLOW_RATE_LIMIT_RESULT
    return rate_limiter.check(RateLimitRequest(scope=scope, limit=limit, window_seconds=window_seconds))
