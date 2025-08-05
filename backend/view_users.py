"""
Script to view all users in the IntelliPrep database.
"""
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text
from app.config import settings

async def view_users():
    """View all users in the database"""
    # Create database engine and session
    engine = create_async_engine(settings.DATABASE_URL)
    
    # Create session
    async_session = sessionmaker(
        engine, expire_on_commit=False, class_=AsyncSession
    )
    
    # Query users
    async with async_session() as session:
        result = await session.execute(text("SELECT id, email, hashed_password FROM users"))
        users = result.fetchall()
        
        if not users:
            print("No users found in the database.")
            return
        
        print(f"Found {len(users)} users:")
        for user in users:
            print(f"ID: {user[0]}, Email: {user[1]}, Password Hash: {user[2][:20]}...")

if __name__ == "__main__":
    asyncio.run(view_users())
