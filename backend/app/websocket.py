import asyncio
import json
from typing import Any
from fastapi import WebSocket, WebSocketDisconnect
from redis.asyncio import Redis
from app.core import settings
from app.db import SessionLocal
from app.models import User
from app.security import decode_access_token

def user_event_channel(user_id: str) -> str:
    return f"ressai:user:{user_id}"

async def publish_user_event(redis: Redis, user_id: str, event: dict[str, Any]) -> None:
    payload = json.dumps(event, separators=(",", ":"), ensure_ascii=False)
    if len(payload.encode("utf-8")) > 65536:
        raise ValueError("Evento WebSocket troppo grande.")
    await redis.publish(user_event_channel(user_id), payload)

async def stream_user_events(websocket: WebSocket) -> None:
    origin = websocket.headers.get("origin")
    if origin and origin not in settings.cors_origins:
        await websocket.close(code=1008)
        return

    # Native clients use the Authorization header. Browsers cannot set custom
    # WebSocket headers, so the PWA sends the short-lived access token as the
    # second negotiated subprotocol. It is never placed in the URL.
    protocols = websocket.scope.get("subprotocols", [])
    token = ""
    accepted_protocol = None
    if "ressai-auth" in protocols:
        auth_index = protocols.index("ressai-auth")
        if auth_index + 1 < len(protocols):
            token = protocols[auth_index + 1]
            accepted_protocol = "ressai-auth"
    if not token:
        authorization = websocket.headers.get("authorization", "")
        scheme, _, header_token = authorization.partition(" ")
        if scheme.lower() == "bearer":
            token = header_token

    if not token:
        await websocket.close(code=4401)
        return
    try:
        payload = decode_access_token(token)
    except Exception:
        await websocket.close(code=4401)
        return
    async with SessionLocal() as session:
        user = await session.get(User, payload.get("sub"))
        if user is None or not user.is_active or payload.get("ver") != user.token_version:
            await websocket.close(code=4401)
            return
        user_id = user.id

    await websocket.accept(subprotocol=accepted_protocol)
    redis = Redis.from_url(settings.redis_url, decode_responses=True)
    pubsub = redis.pubsub()
    sender: asyncio.Task | None = None
    try:
        await redis.ping()
        await pubsub.subscribe(user_event_channel(user_id))

        async def forward_events() -> None:
            async for message in pubsub.listen():
                if message.get("type") == "message":
                    await websocket.send_text(message["data"])

        sender = asyncio.create_task(forward_events())

        async def validate_live_session() -> bool:
            try:
                current_payload = decode_access_token(token)
            except Exception:
                await websocket.close(code=4401)
                return False
            async with SessionLocal() as check_session:
                current_user = await check_session.get(User, user_id)
                if (
                    current_user is None
                    or not current_user.is_active
                    or current_payload.get("ver") != current_user.token_version
                ):
                    await websocket.close(code=4401)
                    return False
            return True

        while True:
            try:
                message = await asyncio.wait_for(websocket.receive(), timeout=45)
            except asyncio.TimeoutError:
                if not await validate_live_session():
                    break
                continue
            if message["type"] == "websocket.disconnect":
                break
            incoming = message.get("text")
            if incoming == "ping":
                if not await validate_live_session():
                    break
                await websocket.send_text(json.dumps({"type": "pong"}))
            elif incoming is not None:
                await websocket.close(code=1008)
                break
    except WebSocketDisconnect:
        pass
    except Exception:
        try:
            await websocket.close(code=1013)
        except Exception:
            pass
    finally:
        if sender is not None:
            sender.cancel()
            await asyncio.gather(sender, return_exceptions=True)
        await pubsub.aclose()
        await redis.aclose()
