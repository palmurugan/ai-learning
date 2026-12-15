from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase

from support_rag.core.config import get_settings


class Base(DeclarativeBase):
    metadata = MetaData(schema=get_settings().db_schema)
