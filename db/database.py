from contextlib import asynccontextmanager
import os
from typing import AsyncGenerator
from dotenv import load_dotenv
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import declarative_base

load_dotenv()

Base = declarative_base()


class Database:
    def __init__(self):
        self.DATABASE_URL = os.getenv("DATABASE_URL")
        self._engine = None
        self._async_session_maker = None

    def connect(self):
        """Initialize database engine"""
        if self._engine:
            return

        self._engine = create_async_engine(self.DATABASE_URL, echo=True)
        self._async_session_maker = async_sessionmaker(
            self._engine, expire_on_commit=False
        )

    async def disconnect(self):
        if self._engine:
            await self._engine.dispose()
            self._engine = None
            self._async_session_maker = None

    @property
    def session_maker(self) -> async_sessionmaker:
        """Property to access the session maker."""
        if not self._async_session_maker:
            raise RuntimeError("Database not connected.")
        return self._async_session_maker


db = Database()
db.connect()


@asynccontextmanager
async def get_session() -> AsyncGenerator[AsyncSession, None]:
    session: AsyncSession
    async with db.session_maker() as session:
        try:
            yield session
            await session.commit()
        except SQLAlchemyError:
            print("Database error, rolling back transaction.")
            await session.rollback()
            raise
