"""Consistency checks for values extracted from document text."""

from typing import Dict, List


REQUIRED_FIELDS = ("name", "certificate_id", "issuer", "date")


def check_field_consistency(fields: Dict[str, List[str]]) -> list:
    """Report fields for which extraction found more than one distinct value."""
    findings = []

    for field_name, values in fields.items():
        if not values:
            continue

        # Preserve source order while removing duplicate occurrences.
        unique_values = list(dict.fromkeys(values))
        if len(unique_values) > 1:
            findings.append(
                {
                    "type": f"{field_name}_inconsistency",
                    "severity": "high",
                    "field": field_name,
                    "values": unique_values,
                    "evidence": (
                        f"Multiple different {field_name.replace('_', ' ')} "
                        f"values were detected: {', '.join(unique_values)}."
                    ),
                }
            )

    return findings


def check_required_fields(fields: Dict[str, List[str]]) -> list:
    """
    Report expected fields that were not extracted.

    Missing fields are coverage observations. They may reflect document
    layout, OCR, or labeling differences and should not be treated as proof
    of document manipulation.
    """
    findings = []

    for field_name in REQUIRED_FIELDS:
        if not fields.get(field_name):
            findings.append(
                {
                    "type": "missing_field",
                    "severity": "medium",
                    "field": field_name,
                    "values": [],
                    "evidence": (
                        f"No {field_name.replace('_', ' ')} could be "
                        "extracted from the document."
                    ),
                }
            )

    return findings


def analyze_consistency(fields: Dict[str, List[str]]) -> dict:
    """Run conflict and required-field checks and return a summary."""
    if not isinstance(fields, dict):
        raise TypeError("fields must be a dictionary")

    findings = check_field_consistency(fields)
    findings.extend(check_required_fields(fields))

    high_count = sum(1 for finding in findings if finding["severity"] == "high")
    medium_count = sum(
        1 for finding in findings if finding["severity"] == "medium"
    )

    return {
        "consistent": high_count == 0,
        "findings": findings,
        "summary": {
            "total_findings": len(findings),
            "high": high_count,
            "medium": medium_count,
        },
    }
