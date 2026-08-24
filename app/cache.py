import json

from app.redis import redis_client


ROUTE_CACHE_TTL = 300


async def get_cached_route(message: str):
    key = f"route:{message.strip().lower()}"

    value = await redis_client.get(key)

    if value is None:
        return None

    return json.loads(value)


async def cache_route(message: str, decision: dict):
    key = f"route:{message.strip().lower()}"

    await redis_client.set(
        key,
        json.dumps(decision),
        ex=ROUTE_CACHE_TTL,
    )