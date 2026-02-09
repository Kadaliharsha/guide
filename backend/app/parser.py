"""
Resume parsing module for PDF and DOCX files.
"""
import os
from pathlib import Path
from typing import Optional
import pdfplumber
from docx import Document


def parse_pdf(file_path: str) -> Optional[str]:
    """
    Extract text from a PDF file using pdfplumber.
    
    Args:
        file_path: Path to the PDF file
        
    Returns:
        Extracted text or None if parsing fails
    """
    try:
        text = ""
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text.strip()
    except Exception as e:
        print(f"Error parsing PDF {file_path}: {e}")
        return None


def parse_docx(file_path: str) -> Optional[str]:
    """
    Extract text from a DOCX file using python-docx.
    
    Args:
        file_path: Path to the DOCX file
        
    Returns:
        Extracted text or None if parsing fails
    """
    try:
        doc = Document(file_path)
        text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
        return text.strip()
    except Exception as e:
        print(f"Error parsing DOCX {file_path}: {e}")
        return None


def parse_resume(file_path: str) -> Optional[str]:
    """
    Parse a resume file (PDF or DOCX) and extract text.
    
    Args:
        file_path: Path to the resume file
        
    Returns:
        Extracted text or None if parsing fails
    """
    path = Path(file_path)
    extension = path.suffix.lower()
    
    if extension == '.pdf':
        return parse_pdf(file_path)
    elif extension in ['.docx', '.doc']:
        return parse_docx(file_path)
    else:
        print(f"Unsupported file format: {extension}")
        return None


def scan_resumes_folder(folder_path: str) -> list[tuple[str, str]]:
    """
    Scan a folder for resume files and return list of (file_path, filename) tuples.
    
    Args:
        folder_path: Path to folder containing resumes
        
    Returns:
        List of tuples (file_path, filename)
    """
    resumes = []
    folder = Path(folder_path)
    
    if not folder.exists():
        print(f"Resume folder not found: {folder_path}")
        return resumes
    
    # Supported extensions
    extensions = ['.pdf', '.docx', '.doc']
    
    for file_path in folder.iterdir():
        if file_path.is_file() and file_path.suffix.lower() in extensions:
            resumes.append((str(file_path), file_path.name))
    
    return resumes

