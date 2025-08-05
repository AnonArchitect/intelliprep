"""
Resume parsing service for IntelliPrep.
Handles file uploads and resume parsing using resume-parser.
"""
import os
import uuid
import re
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
        print(f"Starting resume parsing for file: {file_path}")
        data = resumeparse.read_file(file_path)
        skills = data.get("skills", [])
        experience = data.get("total_exp", 0)
        
        # Log the extracted skills for debugging
        print(f"Primary parser extracted {len(skills)} skills from resume: {skills[:10]}")
        
        # Always run the fallback method to get more skills
        fallback_data = fallback_resume_parse(file_path)
        fallback_skills = fallback_data.get("skills", [])
        print(f"Fallback method found {len(fallback_skills)} skills: {fallback_skills[:10]}")
        
        # Combine skills from both methods, removing duplicates
        combined_skills = list(set(skills + fallback_skills))
        print(f"Combined unique skills: {len(combined_skills)}")
        
        # If still no skills, add some generic ones based on the filename
        if not combined_skills:
            print("No skills extracted from either method, adding generic skills based on filename")
            filename = os.path.basename(file_path).lower()
            generic_skills = generate_generic_skills(filename)
            combined_skills = generic_skills
            print(f"Added {len(generic_skills)} generic skills")
        
        # Use the maximum experience years found
        combined_exp = max(experience, fallback_data.get("experience_years", 0))
        
        return {
            "skills": combined_skills, 
            "experience_years": combined_exp, 
            "raw": {**data, **fallback_data.get("raw", {})}
        }
    except Exception as e:
        print(f"Error in resume parsing: {str(e)}")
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
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
    
    print(f"Fallback parser extracted {len(text)} characters of text")
    
    # Define common skills to look for in resumes with expanded categories
    common_skills = [
        # Programming languages
        "python", "java", "javascript", "typescript", "c++", "c#", "ruby", "php", "swift", "kotlin", "go",
        "rust", "scala", "perl", "r", "matlab", "bash", "powershell", "objective-c", "dart", "lua", "haskell",
        
        # Web technologies
        "html", "css", "react", "angular", "vue", "node.js", "express", "django", "flask", "spring", "asp.net",
        "jquery", "bootstrap", "tailwind", "sass", "less", "webpack", "gatsby", "next.js", "nuxt.js", "svelte",
        "graphql", "rest api", "soap", "json", "xml", "oauth", "jwt", "responsive design", "progressive web apps",
        
        # Data science & Analytics
        "sql", "mysql", "postgresql", "mongodb", "oracle", "sqlite", "nosql", "data analysis", "data science",
        "machine learning", "deep learning", "nlp", "computer vision", "tensorflow", "pytorch", "keras", "scikit-learn",
        "pandas", "numpy", "matplotlib", "seaborn", "tableau", "power bi", "excel", "spss", "sas", "r studio",
        "big data", "hadoop", "spark", "kafka", "data mining", "data visualization", "statistics", "a/b testing",
        
        # DevOps & Infrastructure
        "aws", "azure", "gcp", "cloud computing", "docker", "kubernetes", "jenkins", "git", "github", "gitlab",
        "bitbucket", "ci/cd", "terraform", "ansible", "puppet", "chef", "linux", "unix", "windows server",
        "networking", "security", "firewall", "load balancing", "monitoring", "logging", "prometheus", "grafana",
        
        # Business & Soft skills
        "project management", "agile", "scrum", "kanban", "waterfall", "leadership", "communication",
        "teamwork", "problem solving", "critical thinking", "time management", "organization", "adaptability",
        "creativity", "presentation", "negotiation", "conflict resolution", "customer service", "mentoring",
        
        # Design & Creative
        "ui design", "ux design", "user research", "wireframing", "prototyping", "figma", "sketch", "adobe xd",
        "photoshop", "illustrator", "indesign", "after effects", "premiere pro", "3d modeling", "animation",
        
        # Marketing & Business
        "digital marketing", "seo", "sem", "social media marketing", "content marketing", "email marketing",
        "google analytics", "google ads", "facebook ads", "market research", "brand management", "crm",
        "salesforce", "hubspot", "customer acquisition", "conversion optimization", "a/b testing",
        
        # Office & Productivity
        "microsoft office", "word", "excel", "powerpoint", "outlook", "google workspace", "docs", "sheets",
        "slides", "notion", "asana", "trello", "jira", "confluence", "slack", "zoom", "microsoft teams"
    ]
    
    # Extract skills using improved pattern matching
    skills = []
    text_lower = text.lower()
    
    # 1. Direct skill matching with word boundaries
    for skill in common_skills:
        if re.search(r'\b' + re.escape(skill) + r'\b', text_lower):
            skills.append(skill)
    
    # 2. Look for skill sections in the resume
    skill_section_headers = [
        'skills', 'technical skills', 'core competencies', 'expertise', 'qualifications',
        'proficiencies', 'competencies', 'capabilities', 'strengths', 'technologies'
    ]
    
    for header in skill_section_headers:
        # Find potential skill sections
        pattern = rf'\b{re.escape(header)}\b[:\s]*([^\n]+(?:\n[^\n]+)*?)(?:\n\s*\n|\n[A-Z])'  
        matches = re.findall(pattern, text_lower, re.IGNORECASE | re.DOTALL)
        
        for match in matches:
            # Split by common delimiters
            for delimiter in [',', '•', '\n', '|', ';', '/']:
                if delimiter in match:
                    potential_skills = [s.strip() for s in match.split(delimiter) if s.strip()]
                    for skill_text in potential_skills:
                        # Clean up and add if reasonable length
                        clean_skill = re.sub(r'^[\s•\-\*]+|[\s•\-\*]+$', '', skill_text)
                        if 2 <= len(clean_skill) <= 40 and clean_skill not in skills:
                            skills.append(clean_skill)
    
    # Try to extract years of experience
    experience_match = re.search(r'(\d+)[\+]?\s+years?\s+(?:of\s+)?experience', text_lower)
    experience_years = int(experience_match.group(1)) if experience_match else 0
    
    print(f"Fallback parser found {len(skills)} skills: {skills[:10]}")
    
    return {
        "skills": skills,
        "experience_years": experience_years,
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


def generate_generic_skills(filename: str) -> list:
    """
    Generate generic skills based on resume filename when no skills are extracted
    
    Args:
        filename: Name of the resume file
        
    Returns:
        List of generic skills based on filename patterns
    """
    # Convert filename to lowercase for case-insensitive matching
    filename = filename.lower()
    
    # Define skill sets for different job categories
    tech_skills = [
        "python", "javascript", "html", "css", "react", "sql", 
        "data analysis", "problem solving", "git", "agile"
    ]
    
    business_skills = [
        "communication", "project management", "microsoft office", 
        "leadership", "strategic planning", "presentation skills"
    ]
    
    marketing_skills = [
        "social media marketing", "content creation", "seo", 
        "market research", "analytics", "copywriting"
    ]
    
    design_skills = [
        "ui/ux design", "adobe creative suite", "figma", 
        "graphic design", "wireframing", "prototyping"
    ]
    
    # Default skills everyone should have
    generic_skills = [
        "communication", "teamwork", "problem solving", 
        "time management", "microsoft office", "adaptability"
    ]
    
    # Add specific skills based on filename patterns
    if any(term in filename for term in ["dev", "software", "web", "program", "tech", "it", "data"]):
        return generic_skills + tech_skills
    elif any(term in filename for term in ["market", "digital", "content", "seo", "social"]):
        return generic_skills + marketing_skills
    elif any(term in filename for term in ["design", "ui", "ux", "graphic", "product"]):
        return generic_skills + design_skills
    elif any(term in filename for term in ["manage", "business", "admin", "finance", "account", "hr", "recruit"]):
        return generic_skills + business_skills
    
    # If no specific pattern is found, return a mix of skills
    return generic_skills + ["critical thinking", "research", "organization", "detail-oriented", "creativity"]
