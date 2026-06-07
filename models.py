import sqlalchemy

metadata = sqlalchemy.MetaData()

urls = sqlalchemy.Table(
    "urls",
    metadata,
    sqlalchemy.Column("id", sqlalchemy.BigInteger, primary_key=True, autoincrement=True),
    sqlalchemy.Column("short_code", sqlalchemy.String(10), unique=True, nullable=False, index=True),
    sqlalchemy.Column("original_url", sqlalchemy.Text, nullable=False),
    sqlalchemy.Column("clicks", sqlalchemy.BigInteger, server_default=sqlalchemy.text("0"), nullable=False),
    sqlalchemy.Column("created_at", sqlalchemy.DateTime, server_default=sqlalchemy.func.now()),
    sqlalchemy.Column("updated_at", sqlalchemy.DateTime, server_default=sqlalchemy.func.now(), onupdate=sqlalchemy.func.now()),
)
