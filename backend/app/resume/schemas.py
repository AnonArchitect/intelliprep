"""
Pydantic schemas for resume endpoints.
"""
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime

class ResumeUploadResponse(BaseModel):
    """Schema for resume upload response"""
    resume_id: int
    skills: List[str]
    experience: Dict[str, Any]

class ResumeResponse(BaseModel):
    """Schema for resume details response"""
    id: int
    filename: str
    skills: List[str]
    experience: Dict[str, Any]
    uploaded_at: datetime

    class Config:
        from_attributes = True
