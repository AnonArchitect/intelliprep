"""
ResumeParser: A Python library for extracting structured information from resumes.
"""

from .parser import read_file, extract_text_from_pdf, extract_text_from_docx

__version__ = '0.1.0'
__all__ = ['read_file', 'extract_text_from_pdf', 'extract_text_from_docx']
