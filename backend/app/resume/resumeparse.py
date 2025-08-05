"""
Custom implementation of resumeparse module for IntelliPrep.
This provides a simplified version of the resume-parser functionality.
"""
import os
import re
import fitz  # PyMuPDF for PDF extraction
import docx  # python-docx for DOCX extraction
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

def parse_text(text: str) -> Dict[str, Any]:
    """
    Parse resume text and extract information
    
    Args:
        text: Resume text content
        
    Returns:
        Dictionary with parsed resume data
    """
    # Print the first 200 chars of text for debugging
    print(f"Processing resume text: {text[:200]}...")
    
    # Initialize skills list
    skills = []
    # Multi-industry skill dictionary organized by domains
    industry_skills = {
        "technology": [
            # Programming languages
            "python", "java", "javascript", "typescript", "c\\+\\+", "c#", "ruby", "php", "swift", "kotlin", "go", "rust", "scala", "perl", "shell", "bash", "powershell", "assembly", "fortran",
            # Web technologies
            "html", "css", "sass", "less", "react", "angular", "vue", "node.js", "express", "django", "flask", "spring", "asp.net", "laravel", "symfony", "rails", "seo", "wordpress", "drupal", "shopify", "webflow",
            # Data science & Analytics
            "sql", "mysql", "postgresql", "mongodb", "oracle", "data analysis", "machine learning", "deep learning", "data mining", "natural language processing", "computer vision",
            "tensorflow", "pytorch", "pandas", "numpy", "scikit-learn", "r", "tableau", "power bi", "hadoop", "spark", "big data", "etl", "bi", "data warehouse", "data modeling", "data visualization", "statistics", 
            # DevOps & Infrastructure
            "aws", "azure", "gcp", "cloud computing", "docker", "kubernetes", "jenkins", "git", "ci/cd", "terraform", "ansible", "puppet", "chef", "networking", "linux", "unix", "windows server", "vmware", "virtualization"
        ],
        "business": [
            # Management
            "strategic planning", "business development", "operations management", "process improvement", "business analysis", "change management", "risk management", "performance management", 
            # Finance
            "financial analysis", "budgeting", "forecasting", "accounting", "financial reporting", "financial planning", "investment", "portfolio management", "cash flow", "profit and loss", "balance sheet", "sap", "quickbooks", "excel",
            # Marketing
            "digital marketing", "content marketing", "seo", "sem", "social media marketing", "email marketing", "market research", "brand management", "customer acquisition", "google analytics", "facebook ads", "google ads", "hubspot", "mailchimp", "hootsuite",
            # Sales
            "sales management", "account management", "business development", "lead generation", "negotiation", "crm", "customer relationship management", "salesforce", "hubspot", "cold calling", "consultative selling", "client retention"
        ],
        "healthcare": [
            "patient care", "electronic medical records", "emr", "epic", "cerner", "meditech", "healthcare management", "clinical research", "medical coding", "billing", "hipaa", "icd-10", "cpt", "medical terminology", 
            "nursing", "physician", "pharmacology", "clinical trials", "patient advocacy", "telemedicine", "healthcare compliance", "care coordination", "public health", "disease management", "patient education"
        ],
        "legal": [
            "legal research", "legal writing", "contracts", "litigation", "case management", "intellectual property", "patent", "trademark", "copyright", "compliance", "regulatory affairs", "arbitration", "mediation", "legal ethics", "legal analysis", "westlaw", "lexisnexis"
        ],
        "creative": [
            "graphic design", "web design", "ux/ui design", "user experience", "adobe creative suite", "photoshop", "illustrator", "indesign", "after effects", "sketch", "figma", "invision", "copywriting", "content creation", "video production", "photography", "animation", "3d modeling", "storyboarding"
        ],
        "education": [
            "curriculum development", "instructional design", "teaching", "assessment", "educational technology", "classroom management", "student engagement", "special education", "e-learning", "lms", "blackboard", "canvas", "moodle", "research methodology", "academic advising"
        ],
        "engineering": [
            "mechanical engineering", "electrical engineering", "civil engineering", "structural engineering", "chemical engineering", "industrial engineering", "manufacturing", "quality assurance", "quality control", "six sigma", "lean", "cad", "autocad", "solidworks", "revit", "catia", "3d modeling"
        ],
        "human_resources": [
            "talent acquisition", "recruiting", "onboarding", "training and development", "employee relations", "compensation and benefits", "performance evaluation", "hris", "workday", "adp", "succession planning", "workplace culture", "diversity and inclusion", "employee engagement"
        ],
        "soft_skills": [
            "leadership", "communication", "teamwork", "problem solving", "critical thinking", "decision making", "time management", "project management", "conflict resolution", "adaptability", "creativity", "emotional intelligence", "interpersonal skills", "presentation", "public speaking", "negotiation", "customer service"
        ],
        "certifications": [
            "pmp", "cpa", "mba", "cfa", "cissp", "ceh", "aws certified", "google certified", "microsoft certified", "cisco certified", "itil", "six sigma", "scrum master", "agile", "lean", "capm", "shrm", "phr", "sphr"
        ],
        "languages": [
            "bilingual", "multilingual", "spanish", "french", "german", "mandarin", "cantonese", "japanese", "korean", "arabic", "hindi", "russian", "portuguese", "italian"
        ]
    }
    
    # Extract skills using a more dynamic approach
    skills = []
    
    # 1. First check for pre-defined skills across multiple industries
    for category, category_skills in industry_skills.items():
        for skill in category_skills:
            if re.search(r'\b' + re.escape(skill) + r'\b', text.lower()):
                # Add the skill if not already in the list
                if skill not in skills:
                    skills.append(skill)
    
    # 2. Look for skill sections in the resume with expanded pattern matching
    section_headers = [
        'skills', 'expertise', 'proficiencies', 'competencies', 'qualifications', 'capabilities', 
        'strengths', 'areas of expertise', 'core competencies', 'technical skills', 'professional skills',
        'specialties', 'specializations', 'technical expertise', 'professional expertise',
        # Industry-specific skill sections
        'technical competencies', 'clinical skills', 'research skills', 'teaching abilities',
        'management skills', 'design skills', 'creative abilities', 'legal expertise',
        'languages', 'certifications', 'tools', 'software', 'technologies'
    ]
    
    # Create a more sophisticated regex pattern for skill sections
    section_pattern = r'(?:' + '|'.join(section_headers) + r')\s*(?::|\n)\s*(.*?)(?:\n\n|\n[A-Z][^\n]*?:|$)'
    skill_section_matches = re.findall(section_pattern, text.lower(), re.DOTALL | re.MULTILINE)
    
    # 2a. Process explicitly listed skill sections
    if skill_section_matches:
        for section in skill_section_matches:
            # First check for bullet points and structured lists
            bullet_pattern = r'(?:•|\*|\-|\+|\d+\.|\u2022|\u2023|\u25E6|\u2043|\u2219)\s*([^•\*\-\+\d][^\n]*?)(?=\s*(?:•|\*|\-|\+|\d+\.|\u2022|\u2023|\u25E6|\u2043|\u2219|$|\n))'
            bullet_matches = re.findall(bullet_pattern, section)
            
            if bullet_matches:
                for skill_text in bullet_matches:
                    process_skill_text(skill_text, skills)
            else:
                # If no bullet structure, try common delimiters
                for delimiter in [',', '•', '\n', '|', ';', '/']:
                    if delimiter in section:
                        potential_skills = [s.strip() for s in section.split(delimiter)]
                        for skill_text in potential_skills:
                            process_skill_text(skill_text, skills)
    
    # 2b. Look for skills mentioned in context (common patterns used in resumes)
    contextual_patterns = [
        r'proficient (?:in|with)\s+([^.,;:\n]*)',
        r'experienced (?:in|with)\s+([^.,;:\n]*)',
        r'knowledge of\s+([^.,;:\n]*)',
        r'familiar with\s+([^.,;:\n]*)',
        r'expertise in\s+([^.,;:\n]*)',
        r'specializing in\s+([^.,;:\n]*)',
        r'certified in\s+([^.,;:\n]*)',
        r'trained in\s+([^.,;:\n]*)',
        r'background in\s+([^.,;:\n]*)',
        r'focused on\s+([^.,;:\n]*)',
        r'specialize in\s+([^.,;:\n]*)',
    ]
    
    for pattern in contextual_patterns:
        matches = re.findall(pattern, text.lower())
        for match in matches:
            process_skill_text(match, skills)
            
    # 2c. N-gram analysis for multi-word skills not explicitly listed
    # This helps catch phrases that commonly appear together as skills
    words = re.findall(r'\b[\w\-\']+\b', text.lower())
    n_grams = []
    
    # Generate potential 2-grams and 3-grams from text
    for i in range(len(words) - 1):
        n_grams.append(words[i] + ' ' + words[i + 1])
        if i < len(words) - 2:
            n_grams.append(words[i] + ' ' + words[i + 1] + ' ' + words[i + 2])
    
    # Add common compound professional terms to supplement industry_skills
    compound_skills = [
        # General professional compound terms
        'problem solving', 'critical thinking', 'analytical thinking', 'detail oriented',
        'results driven', 'self motivated', 'team player', 'fast learner',
        # Business 
        'strategic planning', 'resource allocation', 'performance review',
        'market segmentation', 'business intelligence', 'competitive analysis',
        # Healthcare
        'patient assessment', 'case management', 'clinical documentation',
        'treatment planning', 'medical ethics', 'patient advocacy',
        # Legal
        'contract negotiation', 'legal compliance', 'regulatory interpretation',
        'case preparation', 'legal documentation', 'litigation support',
        # Education
        'classroom management', 'student assessment', 'curriculum planning',
        'learning outcomes', 'individualized education', 'educational technology',
        # Manufacturing/Engineering
        'quality control', 'process improvement', 'safety protocols',
        'equipment maintenance', 'technical documentation', 'design review',
        # Creative
        'brand strategy', 'creative direction', 'concept development',
        'visual storytelling', 'design thinking', 'user testing',
        # Fields that might not be in the original list
        'customer relations', 'public speaking', 'conflict resolution',
        'inventory management', 'supply chain', 'logistics planning',
        'grant writing', 'fundraising', 'donor relations',
        'crisis management', 'emergency response', 'risk assessment',
        'food preparation', 'menu planning', 'event coordination',
        'retail merchandising', 'sales forecasting', 'customer retention'
    ]
    
    for ngram in n_grams:
        if ngram.lower() in compound_skills and ngram not in skills:
            skills.append(ngram)
            
    # Extract experience years (look for patterns like "X years of experience")
    experience_match = re.search(r'(\d+)[\+]?\s+years?\s+(?:of\s+)?experience', text.lower())
    total_exp = int(experience_match.group(1)) if experience_match else 0
    
    # Additional skill extraction from skill sections
    skill_section_headers = [
        'skills', 'technical skills', 'core competencies', 'expertise', 'qualifications',
        'proficiencies', 'competencies', 'capabilities', 'strengths', 'technologies'
    ]
    
    # Extract skills from sections that explicitly list skills
    for header in skill_section_headers:
        # Find potential skill sections using regex
        pattern = rf'\b{re.escape(header)}\b[:\s]*([^\n]+(?:\n[^\n]+)*?)(?:\n\s*\n|\n[A-Z]|$)'
        matches = re.findall(pattern, text.lower(), re.IGNORECASE | re.DOTALL)
        
        for match in matches:
            print(f"Found skill section with header '{header}': {match[:100]}...")
            # Split by common delimiters
            for delimiter in [',', '•', '\n', '|', ';', '/', '\\']:
                if delimiter in match:
                    potential_skills = [s.strip() for s in match.split(delimiter) if s.strip()]
                    for skill_text in potential_skills:
                        # Clean up and add if reasonable length
                        clean_skill = re.sub(r'^[\s•\-\*]+|[\s•\-\*\.]+$', '', skill_text)
                        if 2 <= len(clean_skill) <= 40 and clean_skill not in skills:
                            skills.append(clean_skill)
                            print(f"Added skill from section: '{clean_skill}'")
    
    # Add common skills found in the text that might not be in explicit skill sections
    common_skills = [
        "python", "java", "javascript", "typescript", "c++", "c#", "ruby", "php", "swift", "kotlin", "go",
        "html", "css", "react", "angular", "vue", "node.js", "express", "django", "flask", "spring", "asp.net",
        "sql", "mysql", "postgresql", "mongodb", "oracle", "data analysis", "machine learning", "tensorflow", "pytorch",
        "aws", "azure", "gcp", "docker", "kubernetes", "jenkins", "git", "ci/cd", "terraform",
        "project management", "agile", "scrum", "leadership", "communication", "teamwork", "problem solving"
    ]
    
    for skill in common_skills:
        if re.search(r'\b' + re.escape(skill) + r'\b', text.lower()) and skill not in skills:
            skills.append(skill)
            print(f"Added common skill found in text: '{skill}'")
    
    # If we still have no skills, extract any capitalized phrases that might be technologies or skills
    if not skills:
        tech_phrases = re.findall(r'\b([A-Z][a-z]+(?:\s[A-Z][a-z]+){0,2})\b', text)
        for phrase in tech_phrases:
            if 2 <= len(phrase) <= 30 and phrase.lower() not in skills:
                skills.append(phrase.lower())
                print(f"Added potential skill from capitalized phrase: '{phrase.lower()}'")
    
    # Ensure we have at least some basic skills if nothing else was found
    if not skills:
        print("No skills found, adding default skills based on text content")
        default_skills = ["communication", "problem solving", "teamwork", "time management"]
        for skill in default_skills:
            if skill not in skills:
                skills.append(skill)
    
    # Log the extracted skills for debugging
    print(f"Extracted {len(skills)} skills from resume text")
    if skills:
        print(f"Sample skills: {skills[:10]}")
    
    # Return parsed data
    return {
        "name": extract_name(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "skills": skills,
        "total_exp": total_exp,
        "education": extract_education(text),
        "designation": extract_designation(text),
        # Add additional metadata about the skill sources to help with interview preparation
        "skill_categories": get_skill_categories(skills)
    }

def process_skill_text(skill_text: str, skills_list: list):
    """Process and extract valid skills from text
    
    Args:
        skill_text: The text that might contain a skill
        skills_list: List of skills to append to
    """
    # Skip empty strings
    if not skill_text or len(skill_text.strip()) < 2:
        return
        
    skill_text = skill_text.strip().lower()
    print(f"Processing potential skill: '{skill_text}'")
    
    # Handle common skill prefix/suffix patterns
    prefix_patterns = ['proficient in ', 'experienced with ', 'knowledge of ', 'familiar with ', 'skilled in ', 'expertise in ', 'specializing in ']
    for prefix in prefix_patterns:
        if skill_text.startswith(prefix):
            skill_text = skill_text[len(prefix):]
            print(f"  Removed prefix, now: '{skill_text}'")
            break
    
    # Remove ending punctuation and common suffixes
    skill_text = re.sub(r'[.,;:\)\(]$', '', skill_text)
    
    # Skip common filler terms that aren't actual skills
    filler_terms = ['years experience', 'years of experience', 'responsible for', 'duties included', 'etc', 
                    'proficient', 'advanced', 'intermediate', 'beginner', 'expert', 'basic']
    if any(filler == skill_text for filler in filler_terms):
        print(f"  Skipping filler term: '{skill_text}'")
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
                print(f"  Added skill (removed proficiency): '{clean_skill}'")
        # Handle skills with years of experience
        elif re.search(r'\d+\+?\s+years?', skill_text):
            # Extract the skill without the years mention
            clean_skill = re.sub(r'\s+\(\d+\+?\s+years?.*?\)|\s+\d+\+?\s+years?.*?$', '', skill_text)
            if 2 <= len(clean_skill) <= 40 and clean_skill not in skills_list:
                skills_list.append(clean_skill)
                print(f"  Added skill (removed years): '{clean_skill}'")
        # Standard case
        elif (' ' in skill_text or len(skill_text) >= 3) and not re.search(r'^[a-z]$', skill_text):
            # Avoid single letters and check for common resume fillers to exclude
            if not any(filler in skill_text for filler in filler_terms):
                skills_list.append(skill_text)
                print(f"  Added standard skill: '{skill_text}'")
        else:
            print(f"  Rejected skill (too short or single letter): '{skill_text}'")
    else:
        if len(skill_text) < 2 or len(skill_text) > 40:
            print(f"  Rejected skill (length constraint): '{skill_text}'")
        elif skill_text in skills_list:
            print(f"  Rejected skill (duplicate): '{skill_text}'")
        else:
            print(f"  Rejected skill (unknown reason): '{skill_text}'")
            
    # No return statement - this function only modifies the skills_list in place

def get_skill_categories(skills: List[str]) -> Dict[str, List[str]]:
    """
    Categorize skills by industry/domain to provide better context for interviews
    
    Args:
        skills: List of extracted skills
        
    Returns:
        Dictionary mapping categories to lists of skills in those categories
    """
    # Define industry domains and their keywords for classification
    domains = {
        "technical": {
            "programming": ["python", "java", "javascript", "typescript", "c++", "c#", "ruby", "php", "swift", "kotlin", "go"],
            "web_development": ["html", "css", "react", "angular", "vue", "node.js", "frontend", "backend", "full stack"],
            "data_science": ["machine learning", "data analysis", "sql", "tensorflow", "pytorch", "pandas", "numpy", "r", "statistics", "big data"],
            "devops": ["aws", "azure", "gcp", "docker", "kubernetes", "jenkins", "ci/cd", "terraform"]
        },
        "business": {
            "management": ["project management", "leadership", "strategic planning", "team management", "operations management"],
            "finance": ["financial analysis", "accounting", "budgeting", "forecasting", "financial reporting"],
            "marketing": ["digital marketing", "content marketing", "seo", "social media marketing", "market research"],
            "sales": ["sales management", "business development", "account management", "lead generation", "negotiation"]
        },
        "healthcare": ["patient care", "medical", "clinical", "healthcare", "nursing", "physician", "emr", "epic", "cerner"],
        "legal": ["legal research", "contracts", "litigation", "compliance", "intellectual property", "legal writing"],
        "creative": ["design", "graphic design", "ux/ui", "user experience", "photoshop", "illustrator", "copywriting", "content creation"],
        "education": ["teaching", "curriculum", "instructional design", "educational technology", "academic"],
        "soft_skills": ["communication", "teamwork", "problem solving", "critical thinking", "time management", "adaptability"]
    }
    
    # Map skills to their categories
    categorized_skills = {}
    
    for skill in skills:
        skill_lower = skill.lower()
        categorized = False
        
        # Check main categories first
        for category, keywords in domains.items():
            if isinstance(keywords, list):
                if any(keyword in skill_lower for keyword in keywords):
                    if category not in categorized_skills:
                        categorized_skills[category] = []
                    categorized_skills[category].append(skill)
                    categorized = True
                    break
            else:  # It's a dictionary of subcategories
                for subcategory, subkeywords in keywords.items():
                    if any(keyword in skill_lower for keyword in subkeywords):
                        category_key = f"{category}_{subcategory}"
                        if category_key not in categorized_skills:
                            categorized_skills[category_key] = []
                        categorized_skills[category_key].append(skill)
                        categorized = True
                        break
                if categorized:
                    break
                    
        # If not categorized, put in "other"
        if not categorized:
            if "other" not in categorized_skills:
                categorized_skills["other"] = []
            categorized_skills["other"].append(skill)
    
    return categorized_skills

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

def extract_name(text: str):
    # Extract name from resume text"""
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

def extract_education(text: str) -> List[Dict[str, str]]:
    """Extract structured education information from resume text
    
    Args:
        text: Resume text content
        
    Returns:
        List of education entries with degree, institution, field, and year information
    """
    # Find the education section
    education_section = ""
    education_headers = ["education", "academic background", "academic history", "educational qualifications", "academic qualifications", "academic credentials"]
    
    # First try to isolate the education section
    for header in education_headers:
        pattern = re.compile(f"(?:{header})\s*:?\s*(.+?)(?:\n\n\s*[A-Z][A-Za-z\s]+:?\s*|$)", re.IGNORECASE | re.DOTALL)
        match = pattern.search(text)
        if match:
            education_section = match.group(1)
            break
    
    # If no distinct section found, use the whole text
    if not education_section:
        education_section = text
    
    # Global education keywords
    degree_keywords = [
        # US/UK/Canada
        "bachelor", "b.a.", "b.s.", "b.sc.", "b.eng.", "b.e.", "b.tech.", 
        "master", "m.a.", "m.s.", "m.sc.", "m.eng.", "m.tech.", "mba", "m.b.a.", 
        "phd", "ph.d.", "doctorate", "doctor of", "postdoc", "postdoctoral",
        # Global degree variations
        "diploma", "certificate", "associate", "a.a.", "a.s.", "a.sc.",
        "undergraduate", "graduate", "postgraduate", "degree", "honours", "honors",
        # European/Global variations
        "licenciatura", "laurea", "diplôme", "diplom", "magister", "maestría", "staatsexamen",
        # Indian
        "b.tech", "m.tech", "b.com", "m.com",
        # Professional degrees
        "j.d.", "m.d.", "ll.b.", "ll.m.", "d.d.s", "pharmd", "d.v.m."
    ]
    
    institution_keywords = ["university", "college", "institute", "school", "academy", "polytechnic"]
    field_keywords = ["computer science", "business", "engineering", "medicine", "law", "arts", "science", "economics", "finance", "psychology", "education", "nursing"]
    
    # Extract education entries
    education_entries = []
    
    # Try to find education entries using date/year pattern first
    # This helps identify entire education blocks
    date_patterns = [
        r'((?:19|20)\d{2})(?:\s*-\s*(?:present|current|now|(?:19|20)\d{2}))?',  # Years like 2010, 2010-2014, 2010-present
        r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4}\s*(?:-|–|to)\s*(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|Present|Current)[a-z]*\s*\d{0,4}'  # Month Year - Month Year format
    ]
    
    # Split by common education entry separators
    education_blocks = re.split(r'\n\n|\n(?=[A-Z])', education_section)
    
    for block in education_blocks:
        # Check if this block contains education information
        has_education_keywords = any(keyword in block.lower() for keyword in degree_keywords) or \
                                any(keyword in block.lower() for keyword in institution_keywords)
        
        if has_education_keywords:
            degree = ""
            institution = ""
            field = ""
            year = ""
            
            # Extract degree
            for keyword in degree_keywords:
                pattern = re.compile(f"({keyword}[^.,\n]*)", re.IGNORECASE)
                match = pattern.search(block)
                if match:
                    degree = match.group(1).strip()
                    break
            
            # Extract institution
            for keyword in institution_keywords:
                pattern = re.compile(f"([^.,\n]*{keyword}[^.,\n]*)", re.IGNORECASE)
                match = pattern.search(block)
                if match:
                    institution = match.group(1).strip()
                    break
            
            # Extract field of study
            for keyword in field_keywords:
                if keyword in block.lower():
                    field = keyword
                    break
                    
            # Extract year
            for pattern in date_patterns:
                match = re.search(pattern, block)
                if match:
                    year = match.group(0).strip()
                    break
            
            # Only add if we have at least degree or institution
            if degree or institution:
                education_entries.append({
                    "degree": degree,
                    "institution": institution,
                    "field": field,
                    "year": year,
                    "raw": block.strip()  # Include the raw text for fallback
                })
    
    # If no structured entries found, fall back to the simple approach
    if not education_entries:
        for line in education_section.split('\n'):
            if any(keyword in line.lower() for keyword in degree_keywords) or \
               any(keyword in line.lower() for keyword in institution_keywords):
                education_entries.append({
                    "degree": "",
                    "institution": "", 
                    "field": "",
                    "year": "",
                    "raw": line.strip()
                })
    
    return education_entries

def extract_designation(text: str) -> str:
    """Extract job title/designation from resume text"""
    # Multi-industry job titles
    industry_job_titles = {
        "technology": [
            "software engineer", "developer", "programmer", "web developer", "full stack", "frontend", "backend",
            "devops engineer", "site reliability engineer", "data scientist", "data engineer", "data analyst",
            "database administrator", "system administrator", "network engineer", "security engineer", "cloud architect",
            "solutions architect", "technical lead", "cto", "chief technology officer", "it director", "it manager"
        ],
        "business": [
            "business analyst", "project manager", "product manager", "program manager", "account manager",
            "sales manager", "marketing manager", "digital marketer", "content strategist", "seo specialist",
            "operations manager", "business development", "consultant", "financial analyst", "accountant",
            "controller", "cfo", "chief financial officer", "ceo", "chief executive officer", "coo",
            "chief operations officer", "director"
        ],
        "healthcare": [
            "physician", "doctor", "nurse", "registered nurse", "nurse practitioner", "physician assistant",
            "medical assistant", "healthcare administrator", "medical director", "therapist", "physical therapist",
            "occupational therapist", "speech therapist", "clinical researcher", "public health", "pharmacist",
            "pharmacy technician", "medical technologist", "radiologist", "technician", "medical coder"
        ],
        "legal": [
            "attorney", "lawyer", "legal counsel", "general counsel", "paralegal", "legal assistant",
            "legal secretary", "compliance officer", "regulatory affairs", "contract specialist", "legal advisor",
            "legal consultant", "judge", "law clerk", "legal researcher", "patent attorney", "litigation specialist"
        ],
        "education": [
            "teacher", "professor", "instructor", "lecturer", "educator", "principal", "dean", "counselor",
            "academic advisor", "curriculum developer", "instructional designer", "education administrator",
            "researcher", "teaching assistant", "adjunct", "superintendent", "education coordinator"
        ],
        "creative": [
            "designer", "graphic designer", "ux designer", "ui designer", "web designer", "creative director",
            "art director", "artist", "photographer", "videographer", "video editor", "copywriter",
            "content writer", "editor", "journalist", "social media manager", "social media specialist",
            "animator", "3d artist", "game designer", "game developer", "content creator"
        ],
        "engineering": [
            "engineer", "mechanical engineer", "electrical engineer", "civil engineer", "structural engineer",
            "chemical engineer", "industrial engineer", "manufacturing engineer", "quality engineer",
            "process engineer", "project engineer", "engineering manager", "technical director",
            "cad designer", "drafter", "architect", "surveyor", "construction manager", "environmental engineer"
        ],
        "general": [
            "manager", "director", "specialist", "coordinator", "assistant", "supervisor", "administrator",
            "analyst", "consultant", "head of", "lead", "chief", "senior", "junior", "principal", "associate",
            "vice president", "vp", "president", "founder", "co-founder", "owner", "partner", "intern", "trainee"
        ]
    }
    
    # Flatten the job titles list
    job_titles = []
    for category, titles in industry_job_titles.items():
        job_titles.extend(titles)
    
    # Look for job titles in the first 20 lines (likely to contain header/profile info)
    lines = text.split('\n')
    for line in lines[:20]:  
        line_lower = line.lower()
        for title in job_titles:
            if title in line_lower:
                return line.strip()
    
    # Secondary approach: Look for common job title patterns
    job_patterns = [
        r'\b(?:current|present)\s+(?:position|role|title):\s*(.*?)(?:\n|$)',
        r'\b(?:position|role|title):\s*(.*?)(?:\n|$)',
        r'\b(?:career|professional)\s+(?:objective|summary):\s*(.*?)(?:\n|$)',
        r'^\s*([A-Z][A-Za-z\s\&\-\'\,\.]+)\s*$'  # Capitalized lines that might be job titles
    ]
    
    for pattern in job_patterns:
        matches = re.findall(pattern, text, re.MULTILINE | re.IGNORECASE)
        if matches:
            # Return the first substantive match
            for match in matches:
                if len(match.strip()) > 3 and len(match.strip()) < 50:
                    return match.strip()
    
    return ""
