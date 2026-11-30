"""Evidence-oriented consistency checks for extracted document fields."""

from typing import Dict, List

REQUIRED_FIELDS = ("name", "certificate_id", "issuer", "date")


def check_field_consistency(fields: Dict[str, List[str]]) -> list:
    """Find fields containing multiple distinct extracted values."""
    findings = []
    for field_name, values in fields.items():
        unique_values = list(dict.fromkeys(values))
        if len(unique_values) > 1:
            findings.append({
                "type": f"{field_name}_inconsistency",
                "severity": "high",
                "field": field_name,
                "values": unique_values,
                "evidence": (
                    f"Multiple different {field_name.replace('_', ' ')} values "
                    f"were detected: {', '.join(unique_values)}."
                ),
            })
    return findings


def check_required_fields(fields: Dict[str, List[str]]) -> list:
    """Report expected fields that could not be extracted."""
    findings = []
    for field_name in REQUIRED_FIELDS:
        if not fields.get(field_name):
            findings.append({
                "type": "missing_field",
                "severity": "medium",
                "field": field_name,
                "values": [],
                "evidence": f"No {field_name.replace('_', ' ')} could be extracted.",
            })
    return findings


def analyze_consistency(fields: Dict[str, List[str]]) -> dict:
    """Run conflict and missing-field checks and summarize the observations."""
    if not isinstance(fields, dict):
        raise TypeError("fields must be a dictionary")
    findings = check_field_consistency(fields) + check_required_fields(fields)
    high = sum(item["severity"] == "high" for item in findings)
    medium = sum(item["severity"] == "medium" for item in findings)
    return {
        "consistent": high == 0,
        "findings": findings,
        "summary": {"total_findings": len(findings), "high": high, "medium": medium},
    }
