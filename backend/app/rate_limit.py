import hashlib
from redis.asyncio import Redis

class LoginRateLimitExceeded(Exception):
    def __init__(self, retry_after: int):
        self.retry_after = retry_after
        super().__init__("Login rate limit exceeded")

def login_rate_limit_key(identity: str) -> str:
    digest = hashlib.sha256(identity.encode("utf-8")).hexdigest()
    return f"ressai:auth:login:{digest}"

async def enforce_login_rate_limit(
    redis: Redis,
    identity: str,
    *,
    max_attempts: int = 10,
    window_seconds: int = 900,
) -> None:
    key = login_rate_limit_key(identity)
    attempts = await redis.incr(key)
    if attempts == 1:
        await redis.expire(key, window_seconds)
    if attempts > max_attempts:
        ttl = await redis.ttl(key)
        raise LoginRateLimitExceeded(max(1, ttl))
