"""
Database configuration and session management for IntelliPrep.
"""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
import enum
import os

# Database URL configuration
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./intelliprep.db")

# Create async engine and session
engine = create_async_engine(DATABASE_URL, echo=True)
async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
Base = declarative_base()

# Interview session status enum
class SessionStatus(str, enum.Enum):
    """Enum for interview session status tracking"""
    STARTED = "started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FEEDBACK_GENERATED = "feedback_generated"

async def get_db():
    """Dependency for getting async DB session"""
    db = async_session()
    try:
        yield db
    finally:
        await db.close()

async def init_db():
    """Initialize the database with tables"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
