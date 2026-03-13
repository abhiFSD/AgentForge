"""
PDF Extract Tool
Extract text and tables from PDF files.
"""

import io
from typing import Dict, Any, Optional
from pypdf import PdfReader
import boto3

from app.tools.registry import register_tool, ToolParameter


@register_tool(
    name="pdf_extract",
    description="Extract text content from a PDF file. Returns the full text or specific pages.",
    parameters=[
        ToolParameter(
            name="file_id",
            type="string",
            description="UUID of the file to extract text from",
            required=True
        ),
        ToolParameter(
            name="pages",
            type="string",
            description="Page range to extract (e.g., '1-5', '1,3,5', or 'all'). Default: 'all'",
            required=False,
            default="all"
        )
    ],
    category="core"
)
async def pdf_extract_handler(arguments: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Extract text from PDF file
    
    Args:
        arguments: Tool arguments (file_id, pages)
        context: Additional context (db session, s3 client, user_id)
    
    Returns:
        Dict with extracted text and metadata
    """
    from app.models.file import File
    
    file_id = arguments.get("file_id")
    pages_str = arguments.get("pages", "all")
    
    if not context:
        raise ValueError("Context required for PDF extraction")
    
    db = context.get("db")
    s3_client = context.get("s3_client")
    user_id = context.get("user_id")
    
    if not db or not s3_client or not user_id:
        raise ValueError("Missing required context: db, s3_client, user_id")
    
    # Get file from database
    file = db.query(File).filter(File.id == file_id).first()
    if not file:
        raise ValueError(f"File {file_id} not found")
    
    # Check file type
    if file.file_type not in ["pdf", "application/pdf"]:
        raise ValueError(f"File is not a PDF (type: {file.file_type})")
    
    # Download file from S3
    try:
        s3_response = s3_client.get_object(
            Bucket=context.get("s3_bucket"),
            Key=file.s3_key
        )
        pdf_bytes = s3_response['Body'].read()
    except Exception as e:
        raise ValueError(f"Failed to download file from S3: {str(e)}")
    
    # Parse PDF
    try:
        pdf_file = io.BytesIO(pdf_bytes)
        reader = PdfReader(pdf_file)
        total_pages = len(reader.pages)
        
        # Parse page range
        if pages_str.lower() == "all":
            page_indices = list(range(total_pages))
        else:
            page_indices = parse_page_range(pages_str, total_pages)
        
        # Extract text from specified pages
        extracted_text = []
        for i in page_indices:
            if i < total_pages:
                page = reader.pages[i]
                text = page.extract_text()
                extracted_text.append(f"--- Page {i + 1} ---\n{text}")
        
        full_text = "\n\n".join(extracted_text)
        
        return {
            "text": full_text,
            "total_pages": total_pages,
            "extracted_pages": len(page_indices),
            "file_name": file.name
        }
    
    except Exception as e:
        raise ValueError(f"Failed to extract text from PDF: {str(e)}")


def parse_page_range(pages_str: str, total_pages: int) -> list:
    """
    Parse page range string into list of page indices
    
    Examples:
        "1-5" -> [0, 1, 2, 3, 4]
        "1,3,5" -> [0, 2, 4]
        "1-3,7" -> [0, 1, 2, 6]
    """
    indices = []
    parts = pages_str.split(",")
    
    for part in parts:
        part = part.strip()
        if "-" in part:
            # Range
            start, end = part.split("-")
            start_idx = int(start) - 1  # Convert to 0-indexed
            end_idx = int(end) - 1
            indices.extend(range(start_idx, end_idx + 1))
        else:
            # Single page
            indices.append(int(part) - 1)  # Convert to 0-indexed
    
    # Filter out invalid indices
    indices = [i for i in indices if 0 <= i < total_pages]
    
    # Remove duplicates and sort
    return sorted(list(set(indices)))
