"""Document-level orchestration for the initial VERIDOC analysis pipeline."""

from pathlib import Path

from .consistency import analyze_consistency
from .extraction import extract_text
from .fields import extract_fields, get_primary_fields
from .ingestion import validate_document


def process_document(file_path: str) -> dict:
    """
    Validate, extract, identify common fields, and assess consistency.

    Returns stage-specific errors and preserves page-level extraction methods
    so downstream review can distinguish PDF text from OCR observations.
    """
    path = Path(file_path)
    ingestion = validate_document(file_path)
    if not ingestion["valid"]:
        return {"success": False, "stage": "ingestion", "document": ingestion,
                "extraction": None, "fields": None, "consistency": None,
                "error": ingestion["error"]}

    extraction = extract_text(file_path)
    if not extraction["success"]:
        return {"success": False, "stage": "extraction", "document": ingestion,
                "extraction": extraction, "fields": None, "consistency": None,
                "error": extraction["error"]}

    fields = extract_fields(extraction["text"])
    return {
        "success": True,
        "stage": "complete",
        "document": {"filename": path.name, "file_type": ingestion["file_type"]},
        "extraction": {
            "method": extraction["method"],
            "page_count": extraction["page_count"],
            "text": extraction["text"],
            "pages": extraction["pages"],
        },
        "fields": {"all_detected": fields, "primary": get_primary_fields(fields)},
        "consistency": analyze_consistency(fields),
    }
