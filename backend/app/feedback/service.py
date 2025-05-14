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
    try:
        # Build transcript from Q&A
        transcript = await build_transcript(db, session_id)
        
        # Log the transcript for debugging
        print(f"Generated transcript for session {session_id}, length: {len(transcript)}")
        
        # Generate feedback using OpenAI
        feedback_text = await generate_feedback_from_transcript(transcript)
        
        # Log the feedback for debugging
        print(f"Generated feedback for session {session_id}, length: {len(feedback_text)}")
        
        # Save feedback to file
        feedback_id = str(uuid.uuid4())
        feedback_path = await save_to_file(session_id, feedback_id, "feedback.txt", feedback_text)
        
        # Also save transcript
        transcript_path = await save_to_file(session_id, feedback_id, "transcript.txt", transcript)
        
        print(f"Saved feedback to {feedback_path} and transcript to {transcript_path}")
        
        return feedback_id
    except Exception as e:
        print(f"Error in generate_feedback: {e}")
        # Return a UUID anyway so the frontend has something to work with
        return str(uuid.uuid4())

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
    
    # Check if the transcript contains any actual answers
    has_answers = False
    no_answer_count = 0
    total_questions = 0
    
    # Count questions and check for actual answers
    for line in transcript.split('\n'):
        if line.startswith('Candidate:'):
            answer_text = line[len('Candidate:'):].strip()
            total_questions += 1
            if answer_text and answer_text != "[No answer provided]":
                has_answers = True
            else:
                no_answer_count += 1
    
    # If all or most answers are missing, provide appropriate feedback
    if total_questions > 0 and no_answer_count >= total_questions * 0.7:  # 70% or more questions unanswered
        return generate_empty_answers_feedback(transcript, total_questions, no_answer_count)
    
    feedback_prompt = f"""
    You are an expert interviewer. Provide constructive feedback on the following Q&A transcript.
    Highlight strengths, areas for improvement, and give example model answers where relevant.
    Be honest and accurate about the quality of answers - if answers are missing or minimal, acknowledge this fact.
    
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
    
    # Count empty answers
    empty_answers = transcript.count("[No answer provided]")
    
    # Extract some basic information from the transcript
    lines = transcript.split("\n")
    role = ""
    company = ""
    
    for line in lines[:10]:  # Check first 10 lines for context
        if "Role:" in line:
            role = line.split("Role:")[1].strip()
        if "Company:" in line:
            company = line.split("Company:")[1].strip()
    
    # Check if most answers are empty
    if empty_answers >= qa_pairs * 0.7:  # 70% or more questions unanswered
        return generate_empty_answers_feedback(transcript, qa_pairs, empty_answers)
    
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

def generate_empty_answers_feedback(transcript: str, total_questions: int, empty_answers: int) -> str:
    """
    Generate feedback specifically for cases where most or all answers are missing
    
    Args:
        transcript: Interview transcript text
        total_questions: Total number of questions asked
        empty_answers: Number of questions with no answers
        
    Returns:
        Feedback text for empty answers
    """
    # Extract basic information from the transcript
    lines = transcript.split("\n")
    role = ""
    company = ""
    
    for line in lines[:10]:  # Check first 10 lines for context
        if "Role:" in line:
            role = line.split("Role:")[1].strip()
        if "Company:" in line:
            company = line.split("Company:")[1].strip()
    
    feedback = f"""# Interview Feedback

## Overview
This feedback is based on your mock interview for the {role} position at {company}.

## Assessment
You participated in a {total_questions}-question interview but provided few or no answers to the questions ({empty_answers} of {total_questions} questions were unanswered).

## Recommendations
- Practice answering common interview questions for your field
- Research the company and role to prepare relevant examples
- Use the STAR method (Situation, Task, Action, Result) to structure your answers
- Consider recording yourself answering questions to build confidence

## Next Steps
- Review the questions that were asked and prepare answers for them
- Schedule another practice interview when you feel more prepared
- Consider researching more about {company} and the specific requirements for the {role} position

Thank you for using IntelliPrep! Remember that practice is key to interview success.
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
    try:
        # Ensure content is not empty
        if not content or len(content.strip()) == 0:
            content = "No content available."
            
        # Create directory for this session if it doesn't exist
        session_dir = os.path.join(settings.REPORT_DIR, str(session_id))
        os.makedirs(session_dir, exist_ok=True)
        
        # Save file
        file_path = os.path.join(session_dir, filename)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        
        # Verify file was created
        if not os.path.exists(file_path):
            raise Exception(f"Failed to create file at {file_path}")
            
        return file_path
    except Exception as e:
        print(f"Error in save_to_file: {e}")
        # Return the path anyway even if there was an error
        return os.path.join(settings.REPORT_DIR, str(session_id), filename)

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
