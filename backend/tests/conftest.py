"""
Test configuration for IntelliPrep backend.
"""
import os
import pytest
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from httpx import AsyncClient

from app import app
from app.database import Base, get_db
from app.models.models import User
from app.auth.service import get_password_hash

# Use in-memory SQLite for testing
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

# Create test engine and session
engine = create_async_engine(TEST_DATABASE_URL, echo=False)
TestingSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

# Test user credentials
TEST_USER_EMAIL = "test@example.com"
TEST_USER_PASSWORD = "testpassword"


async def init_test_db():
    """Initialize test database with tables and test data"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Create test user
    async with TestingSessionLocal() as session:
        test_user = User(
            email=TEST_USER_EMAIL,
            hashed_password=get_password_hash(TEST_USER_PASSWORD)
        )
        session.add(test_user)
        await session.commit()


async def override_get_db():
    """Override get_db dependency for tests"""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        await db.close()


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for pytest-asyncio"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def test_db():
    """Set up test database"""
    await init_test_db()
    yield
    # Clean up (drop all tables)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
def client(test_db):
    """Create test client with database dependency override"""
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client
    app.dependency_overrides = {}


@pytest.fixture
async def async_client(test_db):
    """Create async test client with database dependency override"""
    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client
    app.dependency_overrides = {}
