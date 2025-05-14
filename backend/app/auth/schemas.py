"""
Pydantic schemas for authentication endpoints.
"""
from pydantic import BaseModel, EmailStr

class UserCreate(BaseModel):
    """Schema for user registration"""
    email: EmailStr
    password: str
    recaptcha_token: str

class UserLogin(BaseModel):
    """Schema for user login"""
    email: EmailStr
    password: str
    recaptcha_token: str

class Token(BaseModel):
    """Schema for JWT token response"""
    access_token: str
    token_type: str

class TokenData(BaseModel):
    """Schema for JWT token payload data"""
    email: str | None = None
    user_id: int | None = None
