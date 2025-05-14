"""
Script to create an admin user for IntelliPrep.
"""
import asyncio
import sys
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import engine, Base, get_db
from app.models.models import User
from app.auth.service import get_password_hash, get_user_by_email

async def create_admin_user(email: str, password: str):
    """
    Create an admin user with the specified email and password
    
    Args:
        email: Admin email
        password: Admin password
    """
    # Get database session
    async with engine.begin() as conn:
        # Create tables if they don't exist
        await conn.run_sync(Base.metadata.create_all)
    
    # Get a database session
    db_generator = get_db()
    db: AsyncSession = await anext(db_generator)
    
    try:
        # Check if user already exists
        existing_user = await get_user_by_email(db, email)
        if existing_user:
            print(f"User with email {email} already exists.")
            return
        
        # Create new user
        hashed_password = get_password_hash(password)
        new_user = User(email=email, hashed_password=hashed_password)
        
        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)
        
        print(f"Admin user created successfully with email: {email}")
    
    except Exception as e:
        print(f"Error creating admin user: {e}")
    finally:
        await db.close()

if __name__ == "__main__":
    # Default credentials
    admin_email = "admin@example.com"
    admin_password = "password123"
    
    # Allow command line arguments to override defaults
    if len(sys.argv) > 1:
        admin_email = sys.argv[1]
    if len(sys.argv) > 2:
        admin_password = sys.argv[2]
    
    # Create the admin user
    asyncio.run(create_admin_user(admin_email, admin_password))
