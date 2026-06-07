from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl
from database import database
from models import metadata
from url_service import create_url_entry, get_url_by_short_code, increment_clicks
from redis_client import init_redis, close_redis, store_redis_url, get_redis_url
from config import get_settings
import sqlalchemy

settings = get_settings()


class ShortenRequest(BaseModel):
    url: HttpUrl


class ShortenResponse(BaseModel):
    short_code: str
    short_url: str
    original_url: str


class RedisShortenResponse(BaseModel):
    short_code: str
    short_url: str
    original_url: str
    ttl: int


class UrlStats(BaseModel):
    short_code: str
    original_url: str
    clicks: int
    created_at: str


@asynccontextmanager
async def lifespan(app: FastAPI):
    engine = sqlalchemy.create_engine(settings.DATABASE_URL.replace("+asyncpg", ""))
    metadata.create_all(engine)
    await database.connect()
    await init_redis()
    yield
    await database.disconnect()
    await close_redis()


app = FastAPI(
    title="URL Shortener API",
    description="High-performance URL shortener",
    lifespan=lifespan,
)


@app.get("/health")
async def health_check():
    health = {"status": "healthy", "database": "connected", "redis": "connected"}
    try:
        await database.fetch_one("SELECT 1")
    except Exception as e:
        health["database"] = f"disconnected: {str(e)}"
        health["status"] = "unhealthy"
    try:
        redis = await init_redis()
        await redis.ping()
    except Exception as e:
        health["redis"] = f"disconnected: {str(e)}"
        health["status"] = "unhealthy"
    return health


@app.post("/shorten", response_model=ShortenResponse)
async def shorten_url(request: ShortenRequest):
    result = await create_url_entry(str(request.url), settings.SHORT_CODE_LENGTH)
    return {
        "short_code": result["short_code"],
        "short_url": f"{settings.BASE_URL}/{result['short_code']}",
        "original_url": result["original_url"],
    }


@app.post("/shorten/redis", response_model=RedisShortenResponse)
async def shorten_url_redis(request: ShortenRequest):
    from url_service import generate_short_code

    short_code = generate_short_code(settings.SHORT_CODE_LENGTH)
    original_url = str(request.url)
    await store_redis_url(short_code, original_url, settings.REDIS_SHORT_TTL)
    return {
        "short_code": short_code,
        "short_url": f"{settings.BASE_URL}/{short_code}",
        "original_url": original_url,
        "ttl": settings.REDIS_SHORT_TTL,
    }


@app.get("/redis/{short_code}")
async def redirect_url_redis(short_code: str):
    original_url = await get_redis_url(short_code)
    if not original_url:
        raise HTTPException(status_code=404, detail="URL not found in Redis")
    return RedirectResponse(url=original_url)


@app.get("/{short_code}/stats", response_model=UrlStats)
async def get_url_stats(short_code: str):
    url_entry = await get_url_by_short_code(short_code)
    if not url_entry:
        raise HTTPException(status_code=404, detail="URL not found")

    return {
        "short_code": url_entry["short_code"],
        "original_url": url_entry["original_url"],
        "clicks": url_entry["clicks"],
        "created_at": str(url_entry["created_at"]),
    }


@app.get("/{short_code}")
async def redirect_url(short_code: str):
    url_entry = await get_url_by_short_code(short_code)
    if not url_entry:
        raise HTTPException(status_code=404, detail="URL not found")

    await increment_clicks(short_code)
    return RedirectResponse(url=url_entry["original_url"])
