"""Document-level orchestration for VERIDOC analysis."""
from pathlib import Path

from .analysis import analyze_forensics
from .analysis.evidence import aggregate_evidence
from .ai.reasoning import generate_ai_review
from .risk import calculate_risk
from .consistency import analyze_consistency
from .extraction import extract_text
from .fields import extract_fields, get_primary_fields
from .ingestion import validate_document


def _run_forensics_safely(file_path: str) -> dict:
    """Keep an unexpected orchestration error from discarding extracted content."""
    try:
        return analyze_forensics(file_path)
    except Exception as error:
        return {"status": "error", "error": str(error)}


def process_document(file_path: str) -> dict:
    """Validate, extract, identify fields, and collect forensic observations.

    Forensic checks are isolated from text extraction: a secondary analysis
    failure is returned in its own status and does not discard extracted text.
    """
    path = Path(file_path)
    ingestion = validate_document(file_path)
    if not ingestion["valid"]:
        return {"success": False, "stage": "ingestion", "document": ingestion,
                "extraction": None, "fields": None, "consistency": None,
                "forensics": None, "error": ingestion["error"]}

    extraction = extract_text(file_path)
    if not extraction["success"]:
        return {"success": False, "stage": "extraction", "document": ingestion,
                "extraction": extraction, "fields": None, "consistency": None,
                "forensics": None, "error": extraction["error"]}

    fields = extract_fields(extraction["text"])
    consistency = analyze_consistency(fields)
    forensics = _run_forensics_safely(file_path)
    evidence = aggregate_evidence(forensics, consistency)
    risk_assessment = calculate_risk(evidence)
    ai_review = generate_ai_review(evidence, risk_assessment, forensics.get("ela"))
    return {
        "success": True,
        "stage": "complete",
        "document": {"filename": path.name, "file_type": ingestion["file_type"]},
        "extraction": {
            "method": extraction["method"], "page_count": extraction["page_count"],
            "text": extraction["text"], "pages": extraction["pages"],
        },
        "fields": {"all_detected": fields, "primary": get_primary_fields(fields)},
        "consistency": consistency,
        "forensics": forensics,
        "evidence": evidence,
        "risk_assessment": risk_assessment,
        "ai_review": ai_review,
        "error": None,
    }
