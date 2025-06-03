"""
Feedback generation service for IntelliPrep.
Handles generating interview feedback using OpenAI API.
"""
import os
import uuid
from typing import Optional
import openai
from sqlalchemy.ext.asyncio import AsyncSession

from ..interview.qa_logic import build_transcript
from ..config import settings

# Set OpenAI API key from settings
openai.api_key = settings.OPENAI_API_KEY

async def generate_feedback(db: AsyncSession, session_id: int) -> str:
    """
    Generate feedback for an interview session
    
    Args:
        db: Database session
        session_id: Interview session ID
        
    Returns:
        Feedback report ID (UUID string)
    """
    # Build transcript from Q&A
    transcript = await build_transcript(db, session_id)
    
    # Generate feedback using OpenAI
    feedback_text = await generate_feedback_from_transcript(transcript)
    
    # Save feedback to file
    feedback_id = str(uuid.uuid4())
    await save_to_file(session_id, feedback_id, "feedback.txt", feedback_text)
    
    # Also save transcript
    await save_to_file(session_id, feedback_id, "transcript.txt", transcript)
    
    return feedback_id

async def generate_feedback_from_transcript(transcript: str) -> str:
    """
    Generate feedback from interview transcript using OpenAI
    
    Args:
        transcript: Interview transcript text
        
    Returns:
        Generated feedback text
    """
    # Check if OpenAI API key is set
    if not settings.OPENAI_API_KEY or settings.OPENAI_API_KEY == "your_openai_api_key_here":
        # Return a default feedback if no API key is available
        return generate_default_feedback(transcript)
    # Interview Agent Role - Evaluate further for effectiveness and further definition
    feedback_prompt = f"""
    You are an expert interviewer, interview coach, recruiter and hiring manager. Provide constructive feedback on the following Q&A transcript and its relevancy to the resume, job description, job title and company provided by the user.
    Highlight strengths, areas for improvement, and give example model answers where relevant (ideally leveraging the 'STAR method' for behavioral questions).

    Transcript:
    {transcript}
    """
    
    try:
        response = openai.chat.completions.create(
            model=settings.GPT_MODEL,
            messages=[{"role": "user", "content": feedback_prompt}],
            temperature=0.3
        )
        return response.choices[0].message.content
    except Exception as e:
        # Log error and return fallback feedback
        print(f"Error generating feedback: {e}")
        return "Unable to generate detailed feedback. Please try again later."

def generate_default_feedback(transcript: str) -> str:
    """
    Generate default feedback when OpenAI API is not available
    
    Args:
        transcript: Interview transcript text
        
    Returns:
        Default feedback text
    """
    # Count the number of questions and answers
    qa_pairs = transcript.count("Interviewer:")
    
    # Extract some basic information from the transcript
    lines = transcript.split("\n")
    role = ""
    company = ""
    
    for line in lines[:10]:  # Check first 10 lines for context
        if "Role:" in line:
            role = line.split("Role:")[1].strip()
        if "Company:" in line:
            company = line.split("Company:")[1].strip()
    
    # Generate a generic but helpful feedback
    feedback = f"""# Interview Feedback Report

## Overview
This feedback is based on your mock interview for the {role} position at {company}.

## Strengths
- You completed a {qa_pairs}-question interview, demonstrating your ability to engage with the interviewer.
- You provided detailed responses to technical and behavioral questions.

## Areas for Improvement
- Continue practicing concise answers that highlight your specific achievements.
- Use the STAR method (Situation, Task, Action, Result) for behavioral questions.
- Prepare more specific examples from your past experience.

## Next Steps
- Review your answers and practice articulating your experiences more clearly.
- Research more about {company} and tailor your responses to their values and needs.
- Practice with more mock interviews to build confidence.

Thank you for using IntelliPrep! This is a default feedback generated without AI analysis. For more personalized feedback, please ensure your OpenAI API key is configured correctly.
"""
    
    return feedback

async def save_to_file(session_id: int, feedback_id: str, filename: str, content: str) -> str:
    """
    Save content to a file in the reports directory
    
    Args:
        session_id: Interview session ID
        feedback_id: Feedback report ID
        filename: Name of the file
        content: Content to save
        
    Returns:
        Path to the saved file
    """
    # Create directory for this session if it doesn't exist
    session_dir = os.path.join(settings.REPORT_DIR, str(session_id))
    os.makedirs(session_dir, exist_ok=True)
    
    # Save file
    file_path = os.path.join(session_dir, filename)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)
    
    return file_path

async def get_report_path(session_id: int, report_type: str) -> Optional[str]:
    """
    Get path to a report file
    
    Args:
        session_id: Interview session ID
        report_type: Type of report ("transcript" or "feedback")
        
    Returns:
        Path to the report file or None if not found
    """
    session_dir = os.path.join(settings.REPORT_DIR, str(session_id))
    
    if report_type == "transcript":
        file_path = os.path.join(session_dir, "transcript.txt")
    elif report_type == "feedback":
        file_path = os.path.join(session_dir, "feedback.txt")
    else:
        return None
    
    if os.path.exists(file_path):
        return file_path
    
    return None
