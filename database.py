from databases import Database
from config import get_settings

settings = get_settings()

database = Database(
    settings.DATABASE_URL,
    pool_size=settings.DB_POOL_SIZE,
    max_inactive_connection_lifetime=300,
)
