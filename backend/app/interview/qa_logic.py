"""
Interview question generation logic using OpenAI API.
"""
import os
from typing import Optional, Dict, Any, List, Tuple
import openai
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from ..models.models import InterviewSession, Resume, Question
from ..config import settings

# Set OpenAI API key from settings
openai.api_key = settings.OPENAI_API_KEY

async def get_resume_summary(db: AsyncSession, resume_id: int) -> str:
    """
    Get a summary of the resume for use in prompts
    
    Args:
        db: Database session
        resume_id: ID of the resume
        
    Returns:
        String summary of resume skills and experience
    """
    result = await db.execute(select(Resume).where(Resume.id == resume_id))
    resume = result.scalars().first()
    
    if not resume:
        return "No resume information available."
    
    extracted_data = resume.extracted_json
    skills = extracted_data.get("skills", [])
    experience = extracted_data.get("experience_years", "Unknown")
    
    summary = f"Skills: {', '.join(skills[:10])}. "  # Limit to 10 skills
    summary += f"Experience: {experience} years. "
    
    # Add any additional resume data that might be useful
    raw_data = extracted_data.get("raw", {})
    if isinstance(raw_data, dict):
        if "designation" in raw_data:
            summary += f"Previous role: {raw_data['designation']}. "
        if "education" in raw_data:
            summary += f"Education: {raw_data['education']}. "
    
    return summary

async def get_company_summary(company: str) -> str:
    """
    Generate a brief company summary for context
    
    Args:
        company: Company name
        
    Returns:
        String summary of company (placeholder)
    """
    # In a real implementation, this could call an API or database
    # For MVP, we'll use a placeholder
    return f"{company} is a company looking for talented professionals."

async def ask_next_question(
    db: AsyncSession, 
    session: InterviewSession, 
    last_answer: Optional[str] = None
) -> str:
    """
    Generate the next interview question based on context
    
    Args:
        db: Database session
        session: Current interview session
        last_answer: Previous answer text (if any)
        
    Returns:
        Generated question text
    """
    # Get resume summary for context
    resume_summary = await get_resume_summary(db, session.resume_id)
    
    # Get company information
    company_summary = await get_company_summary(session.company)
    
    # Construct prompt parts
    prompt_parts = [
        {"role": "system", "content": f"You are a recruiter interviewing for {session.role} at {session.company}."},
        {"role": "system", "content": "Ask concise, professional questions; one per turn."},
        {"role": "user", "content": f"Candidate resume summary: {resume_summary}"},
        {"role": "user", "content": f"Company facts: {company_summary}"},
    ]
    
    if last_answer:
        prompt_parts.append({"role": "user", "content": f"Candidate answered: {last_answer}"})
        prompt_parts.append({"role": "system", "content": "Acknowledge briefly, then ask next question."})
    else:
        prompt_parts.append({"role": "system", "content": "Begin interview. Ask first question only."})
    
    # Call OpenAI API
    try:
        response = openai.chat.completions.create(
            model=settings.GPT_MODEL,
            messages=prompt_parts,
            temperature=0.7
        )
        return response.choices[0].message.content
    except Exception as e:
        # Log error and return fallback question
        print(f"Error generating question: {e}")
        if last_answer:
            return "Thank you for that answer. Can you tell me about a challenging project you worked on?"
        else:
            return "Tell me about your background and experience related to this role."

async def build_transcript(db: AsyncSession, session_id: int) -> str:
    """
    Build a transcript of the interview Q&A
    
    Args:
        db: Database session
        session_id: Interview session ID
        
    Returns:
        Formatted transcript text
    """
    try:
        # Get session details
        session_result = await db.execute(
            select(InterviewSession).where(InterviewSession.id == session_id)
        )
        session = session_result.scalars().first()
        
        if not session:
            return "Error: Interview session not found."
        
        # Get resume details if available
        resume_name = "Not specified"
        if session.resume_id:
            resume_result = await db.execute(
                select(Resume.filename).where(Resume.id == session.resume_id)
            )
            resume_name = resume_result.scalar_one_or_none() or "Not specified"
        
        # Add session metadata
        transcript = [
            f"# Interview Transcript",
            f"Role: {session.role}",
            f"Company: {session.company}",
            f"Resume: {resume_name}",
            f"Date: {session.started_at.strftime('%Y-%m-%d %H:%M') if session.started_at else 'Not recorded'}",
            f"\n## Questions and Answers\n"
        ]
        
        # Directly query both questions and their corresponding answers
        from sqlalchemy import select, outerjoin
        from ..models.models import Question, Answer
        
        # First, get all questions for this session
        result = await db.execute(
            select(Question)
            .where(Question.session_id == session_id)
            .order_by(Question.turn)
        )
        questions = result.scalars().all()
        
        # For each question, explicitly query its answer
        for question in questions:
            answer_result = await db.execute(
                select(Answer)
                .where(Answer.question_id == question.id)
            )
            answer = answer_result.scalars().first()
            # Manually set the answer relationship
            question.answer = answer
        
        # No questions found
        if not questions:
            transcript.append("No questions or answers recorded for this interview.")
            return "\n".join(transcript)
        
        # Add Q&A pairs
        for i, q in enumerate(questions, 1):
            transcript.append(f"### Question {i}")
            transcript.append(f"Interviewer: {q.text}")
            
            # Get answer for this question
            answer_text = "[No answer provided]"
            if hasattr(q, 'answer') and q.answer:
                # Debug log to help diagnose issues
                print(f"Answer for question {q.id}: {q.answer.id if q.answer else 'None'}, text: {q.answer.text if q.answer else 'None'}")
                if q.answer.text:
                    answer_text = q.answer.text
            
            transcript.append(f"Candidate: {answer_text}\n")
        
        return "\n".join(transcript)
        
    except Exception as e:
        # Provide a fallback transcript in case of errors
        return f"Error building transcript: {str(e)}\n\nPlease try again or contact support if the issue persists."
