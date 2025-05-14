"""
Interview router for IntelliPrep.
Handles interview flow endpoints: start, answer, and finish.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from datetime import datetime

from ..database import get_db, SessionStatus
from ..models.models import User, InterviewSession, Resume, Question, Answer
from .schemas import (
    InterviewStart, InterviewStartResponse, 
    InterviewAnswer, InterviewAnswerResponse,
    InterviewFinish, InterviewFinishResponse
)
from .qa_logic import ask_next_question
from ..auth.service import get_current_user
from ..feedback.service import generate_feedback

router = APIRouter()

@router.get("/user")
async def get_user_interviews(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get all interview sessions for the current user
    
    Args:
        db: Database session
        current_user: Authenticated user
        
    Returns:
        List of interview sessions with basic details
    """
    # Query all interview sessions for the user
    result = await db.execute(
        select(InterviewSession)
        .where(InterviewSession.user_id == current_user.id)
        .order_by(InterviewSession.started_at.desc())
    )
    
    sessions = result.scalars().all()
    
    # Format the response
    formatted_sessions = []
    for session in sessions:
        # Get the resume name if available
        resume_name = None
        if session.resume_id:
            resume_result = await db.execute(
                select(Resume.filename).where(Resume.id == session.resume_id)
            )
            resume_name = resume_result.scalar_one_or_none()
        
        # Get question count
        question_result = await db.execute(
            select(Question).where(Question.session_id == session.id)
        )
        questions = question_result.scalars().all()
        
        formatted_sessions.append({
            "id": session.id,
            "role": session.role,
            "company": session.company,
            "status": session.status,
            "started_at": session.started_at,
            "finished_at": session.finished_at,
            "resume": resume_name,
            "question_count": len(questions)
        })
    
    return formatted_sessions

@router.get("/{session_id}")
async def get_interview_session(
    session_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get interview session details by ID
    
    Args:
        session_id: Interview session ID
        db: Database session
        current_user: Authenticated user
        
    Returns:
        Interview session details including rounds, questions, etc.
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
    
    # Get questions for this session
    result = await db.execute(
        select(Question)
        .where(Question.session_id == session_id)
        .order_by(Question.turn.asc())
    )
    questions = result.scalars().all()
    
    # Format the response
    return {
        "id": session.id,
        "role": session.role,
        "company": session.company,
        "status": session.status,
        "started_at": session.started_at,
        "finished_at": session.finished_at,
        "resume_id": session.resume_id,
        "rounds": session.rounds,
        "tts_enabled": session.tts_enabled,
        "current_question": questions[0].text if questions else None,
        "question_count": len(questions)
    }

@router.post("/start", response_model=InterviewStartResponse)
async def start_interview(
    interview_data: InterviewStart,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Start a new interview session
    
    Args:
        interview_data: Role, company, resume ID, and settings
        db: Database session
        current_user: Authenticated user
        
    Returns:
        Session ID and first question
    """
    # Verify resume exists and belongs to user
    result = await db.execute(
        select(Resume).where(
            Resume.id == interview_data.resume_id,
            Resume.user_id == current_user.id
        )
    )
    resume = result.scalars().first()
    
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )
    
    # Create new interview session
    session = InterviewSession(
        user_id=current_user.id,
        resume_id=interview_data.resume_id,
        role=interview_data.role,
        company=interview_data.company,
        rounds=interview_data.rounds,
        tts_enabled=interview_data.tts,
        status=SessionStatus.STARTED
    )
    
    db.add(session)
    await db.commit()
    await db.refresh(session)
    
    # Generate first question
    question_text = await ask_next_question(db, session)
    
    # Save question to database
    question = Question(
        session_id=session.id,
        turn=1,
        text=question_text
    )
    
    db.add(question)
    await db.commit()
    
    # Update session status
    session.status = SessionStatus.IN_PROGRESS
    await db.commit()
    
    return {
        "session_id": session.id,
        "first_question_text": question_text
    }

@router.post("/answer", response_model=InterviewAnswerResponse)
async def submit_answer(
    answer_data: InterviewAnswer,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Submit an answer and get the next question
    
    Args:
        answer_data: Session ID and answer text/audio
        db: Database session
        current_user: Authenticated user
        
    Returns:
        Next question or completion status
    """
    # Verify session exists and belongs to user
    result = await db.execute(
        select(InterviewSession).where(
            InterviewSession.id == answer_data.session_id,
            InterviewSession.user_id == current_user.id
        )
    )
    session = result.scalars().first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview session not found"
        )
    
    # Get the latest question without an answer
    result = await db.execute(
        select(Question)
        .where(Question.session_id == session.id)
        .order_by(Question.turn.desc())
    )
    latest_question = result.scalars().first()
    
    if not latest_question:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No pending question found"
        )
    
    # Ensure answer is provided
    if not answer_data.answer_text and not answer_data.answer_audio:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Answer text or audio must be provided"
        )
    
    # Save the answer
    answer = Answer(
        question_id=latest_question.id,
        text=answer_data.answer_text,
        audio_path=answer_data.answer_audio
    )
    
    db.add(answer)
    await db.commit()
    
    # Check if we've reached the maximum number of rounds
    result = await db.execute(
        select(Question)
        .where(Question.session_id == session.id)
    )
    question_count = len(result.scalars().all())
    
    if question_count >= session.rounds:
        # End the interview if we've reached the maximum rounds
        session.status = SessionStatus.COMPLETED
        await db.commit()
        
        return {
            "next_question_text": None,
            "session_status": session.status
        }
    
    # Generate next question
    next_question_text = await ask_next_question(db, session, answer_data.answer_text)
    
    # Save next question
    next_question = Question(
        session_id=session.id,
        turn=latest_question.turn + 1,
        text=next_question_text
    )
    
    db.add(next_question)
    await db.commit()
    
    return {
        "next_question_text": next_question_text,
        "session_status": session.status
    }

@router.post("/finish", response_model=InterviewFinishResponse)
async def finish_interview(
    finish_data: InterviewFinish,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Finish an interview and generate feedback
    
    Args:
        finish_data: Session ID
        db: Database session
        current_user: Authenticated user
        
    Returns:
        Feedback report ID
    """
    # Verify session exists and belongs to user
    result = await db.execute(
        select(InterviewSession).where(
            InterviewSession.id == finish_data.session_id,
            InterviewSession.user_id == current_user.id
        )
    )
    session = result.scalars().first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview session not found"
        )
    
    # Update session status and end time
    session.status = SessionStatus.COMPLETED
    session.finished_at = datetime.utcnow()
    await db.commit()
    
    # Generate feedback (this will be async in a real implementation)
    feedback_id = await generate_feedback(db, finish_data.session_id)
    
    # Update session status
    session.status = SessionStatus.FEEDBACK_GENERATED
    await db.commit()
    
    return {
        "feedback_report_id": feedback_id
    }
