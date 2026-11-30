"""End-to-end pipeline for the Member 1 Document Intelligence layer."""

from pathlib import Path

from .consistency import analyze_consistency
from .extraction import extract_text
from .fields import extract_fields, get_primary_fields
from .ingestion import validate_document


def process_document(file_path: str) -> dict:
    """
    Validate a document, extract its text, identify key fields, and check them.

    The result keeps each stage separate so callers can report precisely where
    processing failed and reviewers can inspect the extracted evidence.
    """
    path = Path(file_path)
    ingestion_result = validate_document(file_path)

    if not ingestion_result["valid"]:
        return {
            "success": False,
            "stage": "ingestion",
            "document": ingestion_result,
            "extraction": None,
            "fields": None,
            "consistency": None,
            "error": ingestion_result["error"],
        }

    extraction_result = extract_text(file_path)
    if not extraction_result["success"]:
        return {
            "success": False,
            "stage": "extraction",
            "document": ingestion_result,
            "extraction": extraction_result,
            "fields": None,
            "consistency": None,
            "error": extraction_result["error"],
        }

    extracted_text = extraction_result["text"]
    fields = extract_fields(extracted_text)
    primary_fields = get_primary_fields(fields)
    consistency_result = analyze_consistency(fields)

    return {
        "success": True,
        "stage": "complete",
        "document": {
            "filename": path.name,
            "file_type": ingestion_result["file_type"],
        },
        "extraction": {
            "method": extraction_result["method"],
            "page_count": extraction_result["page_count"],
            "text": extracted_text,
            "pages": extraction_result["pages"],
        },
        "fields": {
            "all_detected": fields,
            "primary": primary_fields,
        },
        "consistency": consistency_result,
    }
