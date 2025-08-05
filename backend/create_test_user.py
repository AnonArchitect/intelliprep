"""
Script to create a test user in the IntelliPrep database.
"""
import asyncio
import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.models.models import Base, User
from app.auth.service import get_password_hash
from app.config import settings

# Test user credentials
TEST_EMAIL = "admin@example.com"
TEST_PASSWORD = "password123"

async def create_test_user():
    """Create a test user in the database"""
    # Create database engine and session
    engine = create_async_engine(settings.DATABASE_URL)
    
    # Create tables if they don't exist
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Create session
    async_session = sessionmaker(
        engine, expire_on_commit=False, class_=AsyncSession
    )
    
    # Create test user
    async with async_session() as session:
        # Check if user already exists
        from sqlalchemy import text
        result = await session.execute(
            text("SELECT id FROM users WHERE email = :email"),
            {"email": TEST_EMAIL}
        )
        user = result.first()
        
        if user:
            # Update existing user's password
            from sqlalchemy import text
            hashed_password = get_password_hash(TEST_PASSWORD)
            await session.execute(
                text("UPDATE users SET hashed_password = :hashed_password WHERE email = :email"),
                {"hashed_password": hashed_password, "email": TEST_EMAIL}
            )
            await session.commit()
            print(f"Updated password for existing user {TEST_EMAIL}")
            return
        
        # Create new user
        hashed_password = get_password_hash(TEST_PASSWORD)
        new_user = User(email=TEST_EMAIL, hashed_password=hashed_password)
        
        session.add(new_user)
        await session.commit()
        
        print(f"Created test user: {TEST_EMAIL} with password: {TEST_PASSWORD}")

if __name__ == "__main__":
    asyncio.run(create_test_user())
