"""
Pydantic schemas for interview endpoints.
"""
from pydantic import BaseModel
from typing import Optional, List
from ..database import SessionStatus

class InterviewStart(BaseModel):
    """Schema for starting a new interview"""
    role: str
    company: str
    resume_id: int
    rounds: int = 5
    tts: bool = False

class InterviewStartResponse(BaseModel):
    """Schema for interview start response"""
    session_id: int
    first_question_text: str

class InterviewAnswer(BaseModel):
    """Schema for submitting an answer"""
    session_id: int
    answer_text: Optional[str] = None
    answer_audio: Optional[str] = None  # Base64 encoded audio or file path

class InterviewAnswerResponse(BaseModel):
    """Schema for answer response with next question"""
    next_question_text: Optional[str] = None
    session_status: SessionStatus

class InterviewFinish(BaseModel):
    """Schema for finishing an interview"""
    session_id: int

class InterviewFinishResponse(BaseModel):
    """Schema for interview finish response"""
    feedback_report_id: str
