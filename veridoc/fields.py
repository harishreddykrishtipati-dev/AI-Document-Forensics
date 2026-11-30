"""Rule-based extraction of common fields from document text."""

import re
from typing import Dict, List

_FIELD_PATTERNS = {
    "name": r"(?:full\s+name|name)\s*[:\-]\s*([A-Za-z][A-Za-z .'-]{1,80})",
    "certificate_id": r"(?:certificate\s*(?:id|no|number))\s*[:\-]\s*([A-Za-z0-9][A-Za-z0-9_/\-]{2,50})",
    "issuer": r"(?:issuer|issued\s+by|institution|university|organization)\s*[:\-]\s*([A-Za-z0-9][A-Za-z0-9 .,&'()-]{2,100})",
    "course": r"(?:course|program|degree)\s*[:\-]\s*([A-Za-z0-9][A-Za-z0-9 .,&'()/\-]{2,100})",
    "date": r"\b(\d{1,2}[/.\-]\d{1,2}[/.\-]\d{2,4}|\d{4}[/.\-]\d{1,2}[/.\-]\d{1,2})\b",
}


def _clean(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip(" :,-")


def extract_fields(text: str) -> Dict[str, List[str]]:
    """Collect all matching values, preserving duplicates and source order."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    result = {}
    for field_name, pattern in _FIELD_PATTERNS.items():
        values = re.findall(pattern, text, flags=re.IGNORECASE)
        result[field_name] = [_clean(value) for value in values if _clean(value)]
    return result


def get_primary_fields(fields: Dict[str, List[str]]) -> dict:
    """Return the first extracted value for display, or None when absent."""
    return {name: values[0] if values else None for name, values in fields.items()}
