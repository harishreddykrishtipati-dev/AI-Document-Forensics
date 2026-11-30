"""Rule-based extraction of common fields from document text."""

import re
from typing import Dict, List


_FIELD_PATTERNS = {
    "name": (
        r"(?:full\s+name|name)\s*[:\-]\s*"
        r"([A-Za-z][A-Za-z .'-]{1,80})"
    ),
    "certificate_id": (
        r"(?:certificate\s*(?:id|no|number))\s*[:\-]\s*"
        r"([A-Za-z0-9][A-Za-z0-9_/\-]{2,50})"
    ),
    "issuer": (
        r"(?:issuer|issued\s+by|institution|university|organization)"
        r"\s*[:\-]\s*([A-Za-z0-9][A-Za-z0-9 .,&'()-]{2,100})"
    ),
    "course": (
        r"(?:course|program|degree)\s*[:\-]\s*"
        r"([A-Za-z0-9][A-Za-z0-9 .,&'()/\-]{2,100})"
    ),
    "date": (
        r"\b(\d{1,2}[/.\-]\d{1,2}[/.\-]\d{2,4}"
        r"|\d{4}[/.\-]\d{1,2}[/.\-]\d{1,2})\b"
    ),
}


def clean_value(value: str) -> str:
    """Collapse whitespace and trim common label/value separators."""
    return re.sub(r"\s+", " ", value).strip(" :,-")


def extract_all_matches(pattern: str, text: str) -> List[str]:
    """Return all non-empty matches for a single-capture regex pattern."""
    matches = re.findall(pattern, text, flags=re.IGNORECASE)
    return [clean_value(match) for match in matches if clean_value(match)]


def extract_fields(text: str) -> Dict[str, List[str]]:
    """
    Extract candidate values while preserving every occurrence.

    Keeping repeated values allows the consistency stage to compare them
    instead of silently selecting only the first detected value.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")

    return {
        field_name: extract_all_matches(pattern, text)
        for field_name, pattern in _FIELD_PATTERNS.items()
    }


def get_primary_fields(fields: Dict[str, List[str]]) -> dict:
    """Return the first detected value for display, or None when absent."""
    return {
        field_name: values[0] if values else None
        for field_name, values in fields.items()
    }
