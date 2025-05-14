"""
Custom implementation of resumeparse module for IntelliPrep.
This provides a simplified version of the resume-parser functionality.
"""
import os
import re
from typing import Dict, List, Any

def read_file(file_path: str) -> Dict[str, Any]:
    """
    Parse resume file and extract information
    
    Args:
        file_path: Path to the resume file
        
    Returns:
        Dictionary with parsed resume data
    """
    # Determine file type
    file_extension = os.path.splitext(file_path)[1].lower()
    
    # Extract text based on file type
    if file_extension == '.pdf':
        from . import service
        text = service.extract_text_from_pdf(file_path)
    elif file_extension == '.docx':
        from . import service
        text = service.extract_text_from_docx(file_path)
    elif file_extension == '.txt':
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
    else:
        text = ""
    
    # Parse the text
    return parse_text(text)

def parse_text(text: str) -> Dict[str, Any]:
    """
    Parse resume text and extract information
    
    Args:
        text: Resume text content
        
    Returns:
        Dictionary with parsed resume data
    """
    # Common skills to look for
    common_skills = [
        # Programming languages
        "python", "java", "javascript", "typescript", "c\\+\\+", "c#", "ruby", "php", "swift", "kotlin", "go",
        # Web technologies
        "html", "css", "react", "angular", "vue", "node.js", "express", "django", "flask", "spring", "asp.net",
        # Data science
        "sql", "mysql", "postgresql", "mongodb", "data analysis", "machine learning", "deep learning", 
        "tensorflow", "pytorch", "pandas", "numpy", "scikit-learn", "r", "tableau", "power bi",
        # DevOps
        "aws", "azure", "gcp", "docker", "kubernetes", "jenkins", "git", "ci/cd", "terraform",
        # Soft skills
        "leadership", "communication", "teamwork", "problem solving", "critical thinking", 
        "project management", "time management", "agile", "scrum"
    ]
    
    # Extract skills
    skills = []
    for skill in common_skills:
        if re.search(r'\b' + skill + r'\b', text.lower()):
            # Clean up the skill name (remove regex escapes)
            clean_skill = skill.replace("\\", "")
            skills.append(clean_skill)
    
    # Extract experience years (look for patterns like "X years of experience")
    experience_match = re.search(r'(\d+)[\+]?\s+years?\s+(?:of\s+)?experience', text.lower())
    total_exp = int(experience_match.group(1)) if experience_match else 0
    
    # Return parsed data
    return {
        "name": extract_name(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "skills": skills,
        "total_exp": total_exp,
        "education": extract_education(text),
        "designation": extract_designation(text)
    }

def extract_name(text: str) -> str:
    """Extract name from resume text"""
    # Look for name at the beginning of the resume
    lines = text.split('\n')
    for line in lines[:10]:  # Check first 10 lines
        line = line.strip()
        if line and len(line) < 40 and not re.search(r'@|http|www|\d{3,}', line):
            return line
    return ""

def extract_email(text: str) -> str:
    """Extract email from resume text"""
    email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)
    return email_match.group(0) if email_match else ""

def extract_phone(text: str) -> str:
    """Extract phone number from resume text"""
    phone_match = re.search(r'(\+\d{1,3}[-\.\s]?)?(\(?\d{3}\)?[-\.\s]?)?\d{3}[-\.\s]?\d{4}', text)
    return phone_match.group(0) if phone_match else ""

def extract_education(text: str) -> List[str]:
    """Extract education information from resume text"""
    education = []
    edu_keywords = ["bachelor", "master", "phd", "degree", "diploma", "university", "college"]
    
    lines = text.split('\n')
    for line in lines:
        if any(keyword in line.lower() for keyword in edu_keywords):
            education.append(line.strip())
    
    return education

def extract_designation(text: str) -> str:
    """Extract job title/designation from resume text"""
    job_titles = [
        "software engineer", "developer", "data scientist", "project manager", 
        "product manager", "analyst", "designer", "architect", "director",
        "lead", "senior", "junior", "intern", "consultant"
    ]
    
    lines = text.split('\n')
    for line in lines[:15]:  # Check first 15 lines
        line_lower = line.lower()
        for title in job_titles:
            if title in line_lower:
                return line.strip()
    
    return ""
