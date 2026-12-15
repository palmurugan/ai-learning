from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker, create_async_engine

from support_rag.core.config import get_settings


def create_engine(url: str | None = None) -> AsyncEngine:
    return create_async_engine(url or get_settings().database_url)


engine = create_engine()
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)
