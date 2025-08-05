"""
ResumeParser: Core parsing functionality for extracting information from resumes.
"""
import os
import re
import fitz  # PyMuPDF for PDF extraction
import docx  # python-docx for DOCX extraction
from typing import Dict, List, Any, Optional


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
        text = extract_text_from_pdf(file_path)
    elif file_extension == '.docx':
        text = extract_text_from_docx(file_path)
    elif file_extension == '.txt':
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
    else:
        text = ""
    
    # Log the extracted text length for debugging
    print(f"Extracted {len(text)} characters from {file_path}")
    
    # Parse the text
    return parse_text(text)


def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract text from PDF file
    
    Args:
        file_path: Path to the PDF file
        
    Returns:
        Extracted text content
    """
    try:
        # Open the PDF file
        doc = fitz.open(file_path)
        text = ""
        
        # Extract text from each page
        for page in doc:
            text += page.get_text()
        
        return text
    except Exception as e:
        print(f"Error extracting text from PDF: {e}")
        return ""


def extract_text_from_docx(file_path: str) -> str:
    """
    Extract text from DOCX file
    
    Args:
        file_path: Path to the DOCX file
        
    Returns:
        Extracted text content
    """
    try:
        # Open the DOCX file
        doc = docx.Document(file_path)
        text = ""
        
        # Extract text from paragraphs
        for para in doc.paragraphs:
            text += para.text + "\n"
        
        # Extract text from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    text += cell.text + " "
                text += "\n"
        
        return text
    except Exception as e:
        print(f"Error extracting text from DOCX: {e}")
        return ""


def extract_name(text: str) -> str:
    """
    Extract name from resume text
    
    Args:
        text: Resume text content
        
    Returns:
        Extracted name or empty string if not found
    """
    # Look for name at the beginning of the resume
    lines = text.split('\n')
    for line in lines[:10]:  # Check first 10 lines
        line = line.strip()
        if line and len(line) < 40 and not re.search(r'@|http|www|\d{3,}', line):
            return line
    return ""


def extract_email(text: str) -> str:
    """
    Extract email from resume text
    
    Args:
        text: Resume text content
        
    Returns:
        Extracted email or empty string if not found
    """
    email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)
    return email_match.group(0) if email_match else ""


def extract_phone(text: str) -> str:
    """
    Extract phone number from resume text
    
    Args:
        text: Resume text content
        
    Returns:
        Extracted phone number or empty string if not found
    """
    phone_match = re.search(r'(\+\d{1,3}[-\.\s]?)?(\(?\d{3}\)?[-\.\s]?)?\d{3}[-\.\s]?\d{4}', text)
    return phone_match.group(0) if phone_match else ""


def process_skill_text(skill_text: str, skills_list: list) -> None:
    """
    Process and extract valid skills from text
    
    Args:
        skill_text: The text that might contain a skill
        skills_list: List of skills to append to
    """
    # Skip empty strings
    if not skill_text or len(skill_text.strip()) < 2:
        return
    
    skill_text = skill_text.strip().lower()
    
    # Handle common skill prefix/suffix patterns
    prefix_patterns = ['proficient in ', 'experienced with ', 'knowledge of ', 'familiar with ', 'skilled in ', 'expertise in ', 'specializing in ']
    for prefix in prefix_patterns:
        if skill_text.startswith(prefix):
            skill_text = skill_text[len(prefix):]
            break
    
    # Remove ending punctuation and common suffixes
    skill_text = re.sub(r'[.,;:\)\(]$', '', skill_text)
    
    # Skip common filler terms that aren't actual skills
    filler_terms = ['years experience', 'years of experience', 'responsible for', 'duties included', 'etc', 
                    'proficient', 'advanced', 'intermediate', 'beginner', 'expert', 'basic']
    if any(filler == skill_text for filler in filler_terms):
        return
    
    # Don't include very long text segments or very short abbreviations as skills
    if 2 <= len(skill_text) <= 40 and skill_text not in skills_list:
        # Special handling for skills with proficiency levels
        proficiency_match = re.match(r'(.+?)(?:\s+[-–—]\s+|\s+\(|:\s+)(beginner|intermediate|advanced|expert|basic|proficient|fluent|native|elementary|limited|professional)', skill_text)
        if proficiency_match:
            # Just take the skill part without the proficiency level
            clean_skill = proficiency_match.group(1).strip()
            if clean_skill and len(clean_skill) >= 2 and clean_skill not in skills_list:
                skills_list.append(clean_skill)
        # Handle skills with years of experience
        elif re.search(r'\d+\+?\s+years?', skill_text):
            # Extract the skill without the years mention
            clean_skill = re.sub(r'\s+\(\d+\+?\s+years?.*?\)|\s+\d+\+?\s+years?.*?$', '', skill_text)
            if 2 <= len(clean_skill) <= 40 and clean_skill not in skills_list:
                skills_list.append(clean_skill)
        # Standard case
        elif (' ' in skill_text or len(skill_text) >= 3) and not re.search(r'^[a-z]$', skill_text):
            # Avoid single letters and check for common resume fillers to exclude
            if not any(filler in skill_text for filler in filler_terms):
                skills_list.append(skill_text)
    
    # No return statement - this function only modifies the skills_list in place


def parse_text(text: str) -> Dict[str, Any]:
    """
    Parse resume text and extract comprehensive information including skills, education, and more.
    
    Args:
        text: Resume plain-text content
    
    Returns:
        Dictionary with extracted data (name, email, phone, skills, education, etc.)
    """
    result: Dict[str, Any] = {
        'name': '',
        'email': '',
        'phone': '',
        'skills': [],
        'total_exp': 0,
        'education': [],
        'designation': '',
        'skill_categories': {}
    }

    # Basic contact extraction
    result['name'] = extract_name(text)
    result['email'] = extract_email(text)
    result['phone'] = extract_phone(text)

    # --- Skills ------------------------------------------------------------
    for line in text.split('\n'):
        process_skill_text(line, result['skills'])

    # --- Total years of experience ----------------------------------------
    exp_match = re.search(r'(\d+)[\+]?\s+years?\s+(?:of\s+)?experience', text.lower())
    if exp_match:
        result['total_exp'] = int(exp_match.group(1))

    # --- Education ---------------------------------------------------------
    result['education'] = extract_education(text)

    # --- Current / target designation -------------------------------------
    result['designation'] = extract_designation(text)

    # --- Skill categories --------------------------------------------------
    result['skill_categories'] = get_skill_categories(result['skills'])

    return result


def get_skill_categories(skills: List[str]) -> Dict[str, List[str]]:
    """Group skills into broad domains for easier downstream usage."""
    domains: Dict[str, List[str]] = {
        'programming': ['python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'go', 'ruby', 'php', 'swift'],
        'web': ['html', 'css', 'react', 'angular', 'vue', 'node', 'django', 'flask', 'spring'],
        'data_science': ['machine learning', 'data analysis', 'tensorflow', 'pytorch', 'pandas', 'numpy', 'sql'],
        'devops': ['docker', 'kubernetes', 'aws', 'azure', 'gcp', 'jenkins', 'terraform', 'ci/cd'],
        'business': ['project management', 'leadership', 'strategic planning', 'finance', 'marketing', 'sales'],
        'soft': ['communication', 'teamwork', 'problem solving', 'critical thinking', 'time management']
    }

    categorized: Dict[str, List[str]] = {}
    for skill in skills:
        placed = False
        for domain, keywords in domains.items():
            if any(k in skill.lower() for k in keywords):
                categorized.setdefault(domain, []).append(skill)
                placed = True
                break
        if not placed:
            categorized.setdefault('other', []).append(skill)
    return categorized


def extract_education(text: str) -> List[Dict[str, str]]:
    """Very simple structured education extractor (degree + institution + year)."""
    degree_keywords = [
        'bachelor', 'master', 'phd', 'mba', 'b.sc', 'm.sc', 'b.tech', 'm.tech',
        'associate', 'diploma', 'certificate', 'doctor', 'doctorate'
    ]
    year_pattern = r'(19|20)\d{2}'

    entries: List[Dict[str, str]] = []
    blocks = text.split('\n')
    for line in blocks:
        lower = line.lower()
        if any(k in lower for k in degree_keywords):
            year_match = re.search(year_pattern, lower)
            entries.append({
                'raw': line.strip(),
                'year': year_match.group(0) if year_match else '',
            })
    return entries


def extract_designation(text: str) -> str:
    """Return the first recognised job title appearing near the top of the resume."""
    job_titles = [
        'software engineer', 'developer', 'data scientist', 'project manager', 'product manager',
        'business analyst', 'consultant', 'teacher', 'nurse', 'designer', 'marketing manager'
    ]
    for line in text.split('\n')[:20]:
        l = line.lower()
        for title in job_titles:
            if title in l:
                return line.strip()
    return ''
