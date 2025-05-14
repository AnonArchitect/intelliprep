"""
Resume router for IntelliPrep.
Handles resume upload and retrieval endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
import json

from ..database import get_db
from ..models.models import User, Resume
from .schemas import ResumeUploadResponse, ResumeResponse
from .service import save_upload_file, parse_resume
from ..auth.service import get_current_user

router = APIRouter()

@router.post("/upload", response_model=ResumeUploadResponse)
async def upload_resume(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Upload and parse a resume file
    
    Args:
        file: Resume file (PDF, DOCX, or TXT)
        db: Database session
        current_user: Authenticated user
        
    Returns:
        Parsed resume data and ID
    """
    # Validate file type
    allowed_extensions = [".pdf", ".docx", ".txt"]
    file_ext = "." + file.filename.split(".")[-1].lower()
    
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type not supported. Allowed types: {', '.join(allowed_extensions)}"
        )
    
    # Save the uploaded file
    file_path = await save_upload_file(file)
    
    # Parse the resume
    parsed_data = parse_resume(file_path)
    
    # Save to database
    resume = Resume(
        user_id=current_user.id,
        filename=file.filename,
        extracted_json=parsed_data
    )
    
    db.add(resume)
    await db.commit()
    await db.refresh(resume)
    
    # Return parsed data
    return {
        "resume_id": resume.id,
        "skills": parsed_data.get("skills", []),
        "experience": parsed_data.get("raw", {})
    }

@router.get("/{resume_id}", response_model=ResumeResponse)
async def get_resume(
    resume_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get resume details by ID
    
    Args:
        resume_id: ID of the resume to retrieve
        db: Database session
        current_user: Authenticated user
        
    Returns:
        Resume details
    """
    # Query the resume
    result = await db.execute(
        select(Resume).where(
            Resume.id == resume_id,
            Resume.user_id == current_user.id
        )
    )
    resume = result.scalars().first()
    
    # Check if resume exists and belongs to user
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )
    
    # Extract data from JSON
    extracted_data = resume.extracted_json
    
    return {
        "id": resume.id,
        "filename": resume.filename,
        "skills": extracted_data.get("skills", []),
        "experience": extracted_data.get("raw", {}),
        "uploaded_at": resume.uploaded_at
    }
