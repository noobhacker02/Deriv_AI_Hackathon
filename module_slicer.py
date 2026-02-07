"""
Module 1: The Slicer
Extracts ALL text from PDF (skips cover/index pages automatically)
NO safe zones needed - processes entire document
"""

import pdfplumber
import logging
import re

logger = logging.getLogger(__name__)


def extract_text_from_pdf(pdf_path: str, skip_first_pages: int = 3) -> str:
    """
    Extract all text from PDF, skipping cover/index pages
    
    Args:
        pdf_path: Path to PDF file
        skip_first_pages: Number of initial pages to skip (default 3)
    
    Returns:
        All extracted text as single string
    """
    try:
        all_text = []
        
        with pdfplumber.open(pdf_path) as pdf:
            total_pages = len(pdf.pages)
            logger.info(f"PDF has {total_pages} pages")
            
            # Auto-detect where actual content starts
            start_page = find_content_start(pdf)
            if start_page is None:
                start_page = skip_first_pages
            
            logger.info(f"Starting extraction from page {start_page + 1}")
            
            # Extract from start_page to end
            for page_num in range(start_page, total_pages):
                try:
                    page = pdf.pages[page_num]
                    text = page.extract_text()
                    
                    if text and len(text.strip()) > 50:  # Skip near-empty pages
                        all_text.append(text)
                        
                except Exception as e:
                    logger.warning(f"Error on page {page_num + 1}: {e}")
                    continue
            
            if not all_text:
                logger.error("No text extracted from PDF")
                return ""
            
            combined_text = "\n\n".join(all_text)
            logger.info(f"Extracted {len(combined_text)} characters from {len(all_text)} pages")
            return combined_text
            
    except FileNotFoundError:
        logger.error(f"PDF file not found: {pdf_path}")
        return ""
    except Exception as e:
        logger.error(f"Failed to extract PDF: {e}")
        return ""


def find_content_start(pdf) -> int:
    """
    Auto-detect where actual rule content starts
    Looks for patterns like "COB X.Y.Z" or "SECTION"
    
    Returns page index (0-based) or None if not found
    """
    patterns = [
        r'(COB|GEN|GLO|A)\s+\d+\.\d+\.\d+',  # Rule IDs
        r'SECTION\s+\d+',  # Section headers
        r'CHAPTER\s+\d+',  # Chapter headers
    ]
    
    for i, page in enumerate(pdf.pages[:10]):  # Check first 10 pages only
        try:
            text = page.extract_text() or ""
            
            # Check for rule patterns
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    logger.info(f"Content detected at page {i + 1}")
                    return i
        except:
            continue
    
    return None  # Will default to skip_first_pages


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Test
    print("PDF Slicer - extracts entire PDF, auto-skips covers")
    print("Usage: extract_text_from_pdf('path/to/file.pdf')")
