# ResumeXtract - Resume Parser and Data Extractor

A powerful Python library for extracting structured information from resumes in various formats (PDF, DOCX, and TXT).

## Features

- **Multi-format Support**: Parse resumes from PDF, DOCX, and TXT files
- **Comprehensive Extraction**: Extract key information including:
  - Contact details (name, email, phone)
  - Skills with intelligent categorization
  - Education history
  - Work experience and job titles
  - Years of experience
- **Intelligent Skill Categorization**: Automatically categorizes skills into domains like:
  - Technical (Programming, Web Development, Data Science, DevOps)
  - Business (Management, Finance, Marketing, Sales)
  - Healthcare
  - Legal
  - Creative
  - Education
  - Soft Skills
- **Smart Text Processing**: Uses regex patterns and contextual analysis to identify skills and information even when not explicitly labeled

## Installation

```bash
pip install resume-parser
```

## Dependencies

- PyMuPDF (fitz): For PDF extraction
- python-docx: For DOCX extraction
- re: For regular expression pattern matching

## Usage

### Basic Usage

```python
from resumeparser import read_file

# Parse a resume file
resume_data = read_file("path/to/resume.pdf")

# Access extracted information
print(f"Name: {resume_data['name']}")
print(f"Email: {resume_data['email']}")
print(f"Phone: {resume_data['phone']}")
print(f"Skills: {resume_data['skills']}")
print(f"Total Experience: {resume_data['total_exp']} years")
print(f"Education: {resume_data['education']}")
print(f"Job Title: {resume_data['designation']}")
```

### Skill Categories

The parser automatically categorizes skills into relevant domains:

```python
# Get categorized skills
skill_categories = resume_data['skill_categories']

# Access skills by category
for category, skills in skill_categories.items():
    print(f"{category}: {', '.join(skills)}")
```

## How It Works

ResumeParser uses a combination of techniques to extract information:

1. **Text Extraction**: Converts PDF/DOCX/TXT files to plain text
2. **Pattern Matching**: Uses regular expressions to identify common resume patterns
3. **Contextual Analysis**: Analyzes text surrounding potential skills and information
4. **Industry Knowledge**: Leverages predefined industry-specific terms and patterns
5. **N-gram Analysis**: Identifies multi-word skills and phrases

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.
