"""
Resume parsing service for IntelliPrep.
Handles file uploads and resume parsing using resume-parser.
"""
import os
import uuid
from fastapi import UploadFile
from . import resumeparse  # Import local resumeparse module
import docx
import fitz  # PyMuPDF
from ..config import settings

async def save_upload_file(upload_file: UploadFile) -> str:
    """
    Save an uploaded file and return the path
    
    Args:
        upload_file: The uploaded file object
        
    Returns:
        Path to the saved file
    """
    file_extension = os.path.splitext(upload_file.filename)[1].lower()
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(settings.RESUME_DIR, unique_filename)
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    
    # Save the file
    with open(file_path, "wb") as buffer:
        content = await upload_file.read()
        buffer.write(content)
        
    return file_path

def parse_resume(file_path: str) -> dict:
    """
    Parse resume file and extract skills and experience
    
    Args:
        file_path: Path to the resume file
        
    Returns:
        Dictionary with parsed resume data
    """
    try:
        # Use resume-parser library to extract data
        data = resumeparse.read_file(file_path)
        skills = data.get("skills", [])
        experience = data.get("total_exp", 0)
        
        return {
            "skills": skills, 
            "experience_years": experience, 
            "raw": data
        }
    except Exception as e:
        # Fallback to basic extraction if resumeparse fails
        return fallback_resume_parse(file_path)

def fallback_resume_parse(file_path: str) -> dict:
    """
    Basic fallback extraction if resumeparse fails
    
    Args:
        file_path: Path to the resume file
        
    Returns:
        Dictionary with basic parsed data
    """
    extension = os.path.splitext(file_path)[1].lower()
    text = ""
    
    if extension == ".pdf":
        text = extract_text_from_pdf(file_path)
    elif extension == ".docx":
        text = extract_text_from_docx(file_path)
    elif extension == ".txt":
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()
    
    # Very basic extraction - in real app would use NLP/regex
    # This is a simplified implementation
    skills = []
    experience = {"years": "Unknown"}
    
    return {
        "skills": skills,
        "experience_years": "Unknown",
        "raw": {"text": text}
    }

def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract text from PDF file
    
    Args:
        file_path: Path to the PDF file
        
    Returns:
        Extracted text content
    """
    text = ""
    try:
        with fitz.open(file_path) as doc:
            for page in doc:
                text += page.get_text()
    except Exception as e:
        print(f"Error extracting text from PDF: {e}")
    return text

def extract_text_from_docx(file_path: str) -> str:
    """
    Extract text from DOCX file
    
    Args:
        file_path: Path to the DOCX file
        
    Returns:
        Extracted text content
    """
    text = ""
    try:
        doc = docx.Document(file_path)
        for para in doc.paragraphs:
            text += para.text + "\n"
    except Exception as e:
        print(f"Error extracting text from DOCX: {e}")
    return text
