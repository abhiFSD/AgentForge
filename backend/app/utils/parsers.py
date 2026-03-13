"""File parsers for text extraction"""
import io
import logging
from typing import Optional, Tuple
from PyPDF2 import PdfReader
import chardet

logger = logging.getLogger(__name__)


class FileParserError(Exception):
    """Custom exception for file parsing errors"""
    pass


class PDFParser:
    """PDF text extraction"""
    
    @staticmethod
    def extract_text(file_content: bytes) -> Tuple[str, dict]:
        """
        Extract text from PDF file
        
        Args:
            file_content: PDF file as bytes
            
        Returns:
            Tuple of (extracted_text, metadata)
            
        Raises:
            FileParserError: If PDF parsing fails
        """
        try:
            pdf_file = io.BytesIO(file_content)
            reader = PdfReader(pdf_file)
            
            # Extract metadata
            metadata = {
                'page_count': len(reader.pages),
                'title': reader.metadata.get('/Title', '') if reader.metadata else '',
                'author': reader.metadata.get('/Author', '') if reader.metadata else '',
            }
            
            # Extract text from all pages
            text_parts = []
            for i, page in enumerate(reader.pages):
                page_text = page.extract_text()
                if page_text.strip():
                    # Add page marker for chunking
                    text_parts.append(f"[Page {i+1}]\n{page_text}")
            
            full_text = "\n\n".join(text_parts)
            
            if not full_text.strip():
                raise FileParserError("No text content found in PDF")
            
            logger.info(f"Extracted {len(full_text)} characters from {metadata['page_count']} pages")
            return full_text, metadata
            
        except Exception as e:
            logger.error(f"PDF parsing error: {e}")
            raise FileParserError(f"Failed to parse PDF: {str(e)}")
    
    @staticmethod
    def extract_text_from_pages(
        file_content: bytes,
        start_page: int = 1,
        end_page: Optional[int] = None
    ) -> str:
        """
        Extract text from specific page range
        
        Args:
            file_content: PDF file as bytes
            start_page: Starting page (1-indexed)
            end_page: Ending page (inclusive, None for all)
            
        Returns:
            Extracted text
        """
        try:
            pdf_file = io.BytesIO(file_content)
            reader = PdfReader(pdf_file)
            
            total_pages = len(reader.pages)
            end = end_page if end_page else total_pages
            
            # Convert to 0-indexed
            start_idx = max(0, start_page - 1)
            end_idx = min(total_pages, end)
            
            text_parts = []
            for i in range(start_idx, end_idx):
                page_text = reader.pages[i].extract_text()
                if page_text.strip():
                    text_parts.append(f"[Page {i+1}]\n{page_text}")
            
            return "\n\n".join(text_parts)
            
        except Exception as e:
            logger.error(f"PDF page extraction error: {e}")
            raise FileParserError(f"Failed to extract pages: {str(e)}")


class TextParser:
    """Plain text and markdown file parsing"""
    
    @staticmethod
    def extract_text(file_content: bytes) -> Tuple[str, dict]:
        """
        Extract text from text file with encoding detection
        
        Args:
            file_content: Text file as bytes
            
        Returns:
            Tuple of (text_content, metadata)
            
        Raises:
            FileParserError: If text parsing fails
        """
        try:
            # Detect encoding
            detected = chardet.detect(file_content)
            encoding = detected.get('encoding', 'utf-8')
            confidence = detected.get('confidence', 0)
            
            logger.info(f"Detected encoding: {encoding} (confidence: {confidence})")
            
            # Try detected encoding first
            try:
                text = file_content.decode(encoding)
            except (UnicodeDecodeError, LookupError):
                # Fallback to utf-8
                logger.warning(f"Failed to decode with {encoding}, trying utf-8")
                text = file_content.decode('utf-8', errors='replace')
            
            metadata = {
                'encoding': encoding,
                'char_count': len(text),
                'line_count': text.count('\n') + 1
            }
            
            return text, metadata
            
        except Exception as e:
            logger.error(f"Text parsing error: {e}")
            raise FileParserError(f"Failed to parse text file: {str(e)}")


class CSVParser:
    """CSV file parsing (future implementation)"""
    
    @staticmethod
    def extract_text(file_content: bytes) -> Tuple[str, dict]:
        """
        Extract text representation from CSV
        
        Args:
            file_content: CSV file as bytes
            
        Returns:
            Tuple of (text_content, metadata)
        """
        # TODO: Implement CSV parsing with pandas
        # For now, treat as text
        return TextParser.extract_text(file_content)


def parse_file(file_content: bytes, file_type: str) -> Tuple[str, dict]:
    """
    Parse file based on type
    
    Args:
        file_content: File content as bytes
        file_type: File type (pdf, txt, md, csv, etc.)
        
    Returns:
        Tuple of (extracted_text, metadata)
        
    Raises:
        FileParserError: If parsing fails or type unsupported
    """
    file_type = file_type.lower()
    
    if file_type == 'pdf':
        return PDFParser.extract_text(file_content)
    elif file_type in ['txt', 'md', 'markdown']:
        return TextParser.extract_text(file_content)
    elif file_type == 'csv':
        return CSVParser.extract_text(file_content)
    else:
        raise FileParserError(f"Unsupported file type: {file_type}")
