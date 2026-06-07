import string
import random
from database import database
from models import urls
from redis_client import cache_url, get_cached_url, delete_cached_url
from sqlalchemy import select, update, insert
from sqlalchemy.exc import IntegrityError


def generate_short_code(length: int = 7) -> str:
    chars = string.ascii_letters + string.digits
    return "".join(random.choices(chars, k=length))


async def create_url_entry(original_url: str, short_code_length: int = 7) -> dict:
    short_code = generate_short_code(short_code_length)

    query = insert(urls).values(short_code=short_code, original_url=original_url).returning(urls)

    try:
        result = await database.fetch_one(query)
        entry = dict(result)
        await cache_url(entry["short_code"], entry)
        return entry
    except IntegrityError:
        return await create_url_entry(original_url, short_code_length)


async def get_url_by_short_code(short_code: str) -> dict | None:
    cached = await get_cached_url(short_code)
    if cached:
        return cached

    query = select(urls).where(urls.c.short_code == short_code)
    result = await database.fetch_one(query)
    if result:
        entry = dict(result)
        await cache_url(entry["short_code"], entry)
        return entry
    return None


async def increment_clicks(short_code: str):
    query = update(urls).where(urls.c.short_code == short_code).values(clicks=urls.c.clicks + 1)
    await database.execute(query)
    await delete_cached_url(short_code)
