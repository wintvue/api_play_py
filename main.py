from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl
from database import database
from models import metadata, urls
from url_service import create_url_entry, get_url_by_short_code, increment_clicks
from config import get_settings
import sqlalchemy

settings = get_settings()


class ShortenRequest(BaseModel):
    url: HttpUrl


class ShortenResponse(BaseModel):
    short_code: str
    short_url: str
    original_url: str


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
    yield
    await database.disconnect()


app = FastAPI(title="URL Shortener API", description="High-performance URL shortener", lifespan=lifespan)


@app.post("/shorten", response_model=ShortenResponse)
async def shorten_url(request: ShortenRequest):
    result = await create_url_entry(str(request.url), settings.SHORT_CODE_LENGTH)
    return {
        "short_code": result["short_code"],
        "short_url": f"{settings.BASE_URL}/{result['short_code']}",
        "original_url": result["original_url"],
    }


@app.get("/{short_code}")
async def redirect_url(short_code: str):
    url_entry = await get_url_by_short_code(short_code)
    if not url_entry:
        raise HTTPException(status_code=404, detail="URL not found")

    await increment_clicks(short_code)
    return RedirectResponse(url=url_entry["original_url"])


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


@app.get("/health")
async def health_check():
    try:
        await database.fetch_one("SELECT 1")
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "database": str(e)}
