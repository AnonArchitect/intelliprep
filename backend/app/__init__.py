"""
Main FastAPI application for IntelliPrep.
"""
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
import os

from .database import init_db
from .config import settings

# Create FastAPI app
app = FastAPI(
    title="IntelliPrep API",
    description="AI Interview Coach API",
    version="0.1.0"
)

# Configure CORS - more permissive for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins in development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import routers
from .auth.router import router as auth_router
from .resume.router import router as resume_router
from .interview.router import router as interview_router
from .voice.router import router as voice_router
from .feedback.router import router as feedback_router

# Include routers with API versioning
api_prefix = "/api/v1"
app.include_router(auth_router, prefix=f"{api_prefix}/auth", tags=["Authentication"])
app.include_router(resume_router, prefix=f"{api_prefix}/resume", tags=["Resume Management"])
app.include_router(interview_router, prefix=f"{api_prefix}/interview", tags=["Interview"])
app.include_router(voice_router, prefix=f"{api_prefix}/audio", tags=["Audio Processing"])
app.include_router(feedback_router, prefix=f"{api_prefix}/report", tags=["Reports"])

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    await init_db()

@app.get("/", tags=["Health"])
async def root():
    """API health check endpoint"""
    return {
        "message": "Welcome to IntelliPrep API",
        "status": "healthy",
        "version": "0.1.0"
    }
