"""
Document text extractor for ASPICE PDF/text files.
"""

import io
import os
from typing import Optional


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """
    Extract text from a PDF file using PyMuPDF (fitz).
    Falls back to pypdf if fitz is not available.
    """
    try:
        import fitz  # PyMuPDF

        doc = fitz.open(stream=file_bytes, filetype="pdf")
        text_parts = []
        for page in doc:
            text_parts.append(page.get_text())
        doc.close()
        return "\n".join(text_parts)

    except ImportError:
        pass

    try:
        from pypdf import PdfReader

        reader = PdfReader(io.BytesIO(file_bytes))
        text_parts = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                text_parts.append(text)
        return "\n".join(text_parts)

    except ImportError:
        raise ImportError(
            "No PDF library found. Install PyMuPDF: pip install pymupdf\n"
            "Or pypdf: pip install pypdf"
        )


def extract_text_from_txt(file_bytes: bytes) -> str:
    """Extract text from a plain text file."""
    return file_bytes.decode("utf-8", errors="replace")


def extract_document_text(uploaded_file) -> str:
    """
    Extract text from an uploaded Streamlit file object.
    Supports PDF and TXT.
    """
    file_bytes = uploaded_file.read()
    filename = uploaded_file.name.lower()

    if filename.endswith(".pdf"):
        return extract_text_from_pdf(file_bytes)
    elif filename.endswith((".txt", ".md")):
        return extract_text_from_txt(file_bytes)
    else:
        raise ValueError(f"Unsupported file type: {filename}. Please upload PDF or TXT.")


def get_aspice_processes() -> list[dict]:
    """
    Returns a list of known ASPICE 4.0 processes for the selector.
    """
    return [
        # System Engineering
        {"id": "SYS.1", "name": "Requirements Elicitation", "category": "System Engineering"},
        {"id": "SYS.2", "name": "System Requirements Analysis", "category": "System Engineering"},
        {"id": "SYS.3", "name": "System Architectural Design", "category": "System Engineering"},
        {"id": "SYS.4", "name": "System Integration and Integration Test", "category": "System Engineering"},
        {"id": "SYS.5", "name": "System Qualification Test", "category": "System Engineering"},
        # Software Engineering
        {"id": "SWE.1", "name": "Software Requirements Analysis", "category": "Software Engineering"},
        {"id": "SWE.2", "name": "Software Architectural Design", "category": "Software Engineering"},
        {"id": "SWE.3", "name": "Software Detailed Design and Unit Construction", "category": "Software Engineering"},
        {"id": "SWE.4", "name": "Software Unit Verification", "category": "Software Engineering"},
        {"id": "SWE.5", "name": "Software Integration and Integration Test", "category": "Software Engineering"},
        {"id": "SWE.6", "name": "Software Qualification Test", "category": "Software Engineering"},
        # Support Processes
        {"id": "SUP.1", "name": "Quality Assurance", "category": "Support"},
        {"id": "SUP.2", "name": "Verification", "category": "Support"},
        {"id": "SUP.4", "name": "Joint Review", "category": "Support"},
        {"id": "SUP.7", "name": "Documentation", "category": "Support"},
        {"id": "SUP.8", "name": "Configuration Management", "category": "Support"},
        {"id": "SUP.9", "name": "Problem Resolution Management", "category": "Support"},
        {"id": "SUP.10", "name": "Change Request Management", "category": "Support"},
        # Management Processes
        {"id": "MAN.3", "name": "Project Management", "category": "Management"},
        {"id": "MAN.5", "name": "Risk Management", "category": "Management"},
        {"id": "MAN.6", "name": "Measurement", "category": "Management"},
        # Acquisition
        {"id": "ACQ.4", "name": "Supplier Monitoring", "category": "Acquisition"},
        # Process Improvement
        {"id": "PIM.3", "name": "Process Improvement", "category": "Process Improvement"},
    ]
