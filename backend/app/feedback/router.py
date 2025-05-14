"""
Feedback router for IntelliPrep.
Handles report retrieval endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import os

from ..database import get_db
from ..models.models import User, InterviewSession
from .service import get_report_path
from ..auth.service import get_current_user

router = APIRouter()

@router.get("/{session_id}/transcript")
async def get_transcript(
    session_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get interview transcript as downloadable file
    
    Args:
        session_id: Interview session ID
        db: Database session
        current_user: Authenticated user
        
    Returns:
        Transcript file download
    """
    # Verify session exists and belongs to user
    result = await db.execute(
        select(InterviewSession).where(
            InterviewSession.id == session_id,
            InterviewSession.user_id == current_user.id
        )
    )
    session = result.scalars().first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview session not found"
        )
    
    # Get transcript file path
    file_path = await get_report_path(session_id, "transcript")
    
    # If transcript file doesn't exist, generate it on-the-fly
    if not file_path or not os.path.exists(file_path):
        from ..interview.qa_logic import build_transcript
        from .service import save_to_file
        import uuid
        
        try:
            # Build transcript
            transcript_text = await build_transcript(db, session_id)
            
            # Save transcript to file
            feedback_id = str(uuid.uuid4())
            file_path = await save_to_file(session_id, feedback_id, "transcript.txt", transcript_text)
            print(f"Generated transcript on-the-fly for session {session_id}")
            
            if not os.path.exists(file_path):
                raise Exception("Failed to generate transcript file")
                
        except Exception as e:
            print(f"Error generating transcript on-the-fly: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error generating transcript: {str(e)}"
            )
    
    return FileResponse(
        file_path, 
        media_type="text/plain", 
        filename=f"interview_{session_id}_transcript.txt"
    )

@router.get("/{session_id}/feedback")
async def get_feedback(
    session_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get interview feedback as downloadable file
    
    Args:
        session_id: Interview session ID
        db: Database session
        current_user: Authenticated user
        
    Returns:
        Feedback file download
    """
    # Verify session exists and belongs to user
    result = await db.execute(
        select(InterviewSession).where(
            InterviewSession.id == session_id,
            InterviewSession.user_id == current_user.id
        )
    )
    session = result.scalars().first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview session not found"
        )
    
    # Get feedback file path
    file_path = await get_report_path(session_id, "feedback")
    
    # If feedback file doesn't exist, generate it on-the-fly
    if not file_path or not os.path.exists(file_path):
        from .service import generate_feedback
        
        # Generate feedback now
        try:
            feedback_id = await generate_feedback(db, session_id)
            print(f"Generated feedback on-the-fly for session {session_id}, ID: {feedback_id}")
            
            # Get the path to the newly generated file
            file_path = await get_report_path(session_id, "feedback")
            
            if not file_path or not os.path.exists(file_path):
                raise Exception("Failed to generate feedback file")
                
        except Exception as e:
            print(f"Error generating feedback on-the-fly: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error generating feedback: {str(e)}"
            )
    
    return FileResponse(
        file_path, 
        media_type="text/plain", 
        filename=f"interview_{session_id}_feedback.txt"
    )
