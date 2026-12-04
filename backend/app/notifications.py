import logging
from typing import Any
from redis.asyncio import Redis
from app.core import settings
from app.websocket import publish_user_event

logger = logging.getLogger(__name__)

async def notify_user(user_id: str, event: dict[str, Any]) -> None:
    redis = Redis.from_url(settings.redis_url, decode_responses=True)
    try:
        await publish_user_event(redis, user_id, event)
    except Exception:
        # Persistence/audit has already committed; notification failure must not undo it.
        logger.warning("Realtime notification could not be delivered for user %s", user_id, exc_info=True)
    finally:
        await redis.aclose()
