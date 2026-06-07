import json
import datetime
import redis.asyncio as redis
from config import get_settings

settings = get_settings()

redis_client: redis.Redis | None = None


def _serialize(value):
    if isinstance(value, datetime.datetime):
        return value.isoformat()
    raise TypeError(f"Object of type {value.__class__.__name__} is not JSON serializable")


async def init_redis() -> redis.Redis:
    global redis_client
    redis_client = redis.from_url(
        f"{settings.REDIS_URL}/{settings.REDIS_DB}",
        decode_responses=True,
    )
    return redis_client


async def close_redis():
    global redis_client
    if redis_client:
        await redis_client.close()
        redis_client = None


async def get_redis() -> redis.Redis:
    if redis_client is None:
        return await init_redis()
    return redis_client


async def cache_url(short_code: str, url_data: dict, ttl: int | None = None):
    r = await get_redis()
    await r.setex(
        f"url:{short_code}",
        ttl or settings.REDIS_SHORT_TTL,
        json.dumps(url_data, default=_serialize),
    )


async def get_cached_url(short_code: str) -> dict | None:
    r = await get_redis()
    data = await r.get(f"url:{short_code}")
    return json.loads(data) if data else None


async def delete_cached_url(short_code: str):
    r = await get_redis()
    await r.delete(f"url:{short_code}")


async def store_redis_url(short_code: str, original_url: str, ttl: int | None = None):
    r = await get_redis()
    await r.setex(
        f"redis_url:{short_code}",
        ttl or settings.REDIS_SHORT_TTL,
        original_url,
    )


async def get_redis_url(short_code: str) -> str | None:
    r = await get_redis()
    return await r.get(f"redis_url:{short_code}")
