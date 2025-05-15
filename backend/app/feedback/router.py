"""
Feedback router for IntelliPrep.
Handles report retrieval endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
import os

from ..database import get_db, SessionStatus
from ..models.models import User, InterviewSession
from .service import get_report_path, generate_feedback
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
    
    # If transcript doesn't exist, try to generate it on demand
    if not file_path or not os.path.exists(file_path):
        # Check if session is completed
        if session.status not in [SessionStatus.COMPLETED, SessionStatus.FEEDBACK_GENERATED]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Interview is not completed yet"
            )
        
        # Generate feedback (which also generates transcript)
        try:
            feedback_id = await generate_feedback(db, session_id)
            
            # Update session status
            session.status = SessionStatus.FEEDBACK_GENERATED
            await db.commit()
            
            # Get the newly generated transcript file path
            file_path = await get_report_path(session_id, "transcript")
            
            if not file_path or not os.path.exists(file_path):
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to generate transcript"
                )
        except Exception as e:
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
    
    # If feedback doesn't exist, try to generate it on demand
    if not file_path or not os.path.exists(file_path):
        # Check if session is completed
        if session.status not in [SessionStatus.COMPLETED, SessionStatus.FEEDBACK_GENERATED]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Interview is not completed yet"
            )
        
        # Generate feedback
        try:
            feedback_id = await generate_feedback(db, session_id)
            
            # Update session status
            session.status = SessionStatus.FEEDBACK_GENERATED
            await db.commit()
            
            # Get the newly generated feedback file path
            file_path = await get_report_path(session_id, "feedback")
            
            if not file_path or not os.path.exists(file_path):
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to generate feedback"
                )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error generating feedback: {str(e)}"
            )
    
    return FileResponse(
        file_path, 
        media_type="text/plain", 
        filename=f"interview_{session_id}_feedback.txt"
    )

@router.post("/{session_id}/generate")
async def generate_report(
    session_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Generate feedback and transcript for an interview session
    
    Args:
        session_id: Interview session ID
        db: Database session
        current_user: Authenticated user
        
    Returns:
        Success message with feedback ID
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
    
    # Check if session is completed
    if session.status not in [SessionStatus.COMPLETED, SessionStatus.FEEDBACK_GENERATED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Interview is not completed yet"
        )
    
    # Generate feedback
    try:
        feedback_id = await generate_feedback(db, session_id)
        
        # Update session status
        session.status = SessionStatus.FEEDBACK_GENERATED
        await db.commit()
        
        return {
            "status": "success",
            "message": "Feedback and transcript generated successfully",
            "feedback_id": feedback_id
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating feedback: {str(e)}"
        )
