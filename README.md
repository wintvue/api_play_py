# URL Shortener API

High-performance URL shortener built with FastAPI and PostgreSQL.

## Features

- Create short URLs
- Redirect to original URLs
- Track click statistics
- Health check endpoint
- Connection pooling for high throughput

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up PostgreSQL database:
```bash
createdb url_shortener
```

3. Configure environment:
```bash
cp .env.example .env
# Edit .env with your database credentials
```

4. Run the server:
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

## API Endpoints

- `POST /shorten` - Create a short URL
- `GET /{short_code}` - Redirect to original URL
- `GET /{short_code}/stats` - Get URL statistics
- `GET /health` - Health check

## Performance Tuning for 1M RPS

- Increase `DB_POOL_SIZE` based on your PostgreSQL capacity
- Run multiple uvicorn workers: `--workers $(nproc)`
- Use a connection pooler like PgBouncer
- Add connection pooling middleware
- Consider partitioning the urls table by date
