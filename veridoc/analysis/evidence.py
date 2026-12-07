"""Normalize independent analyzer outputs into a traceable evidence register."""

from collections import Counter


_SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}


def _finding_id(source: str, kind: str, key: str) -> str:
    """Create a deterministic identifier without depending on list position."""
    normalized = "-".join(
        part for part in "".join(
            character.lower() if character.isalnum() else " "
            for character in f"{source} {kind} {key}"
        ).split()
    )
    return normalized


def aggregate_evidence(forensics: dict, consistency: dict | None = None) -> dict:
    """Build a reviewable evidence register from existing analyzer results.

    Only explicit consistency conflicts and formatting review cues become
    findings. Missing metadata, image placements, and analyzer failures are
    reported as context or unavailable sources, never as proof of tampering.
    """
    if not isinstance(forensics, dict):
        raise TypeError("forensics must be a dictionary")
    if consistency is not None and not isinstance(consistency, dict):
        raise TypeError("consistency must be a dictionary or None")

    findings = []
    unavailable_sources = []

    if consistency is not None:
        for item in consistency.get("findings", []):
            if not isinstance(item, dict):
                continue
            source = "consistency"
            kind = str(item.get("type") or "consistency_observation")
            field = str(item.get("field") or "document")
            severity = str(item.get("severity") or "info").lower()
            if severity not in _SEVERITY_ORDER:
                severity = "info"
            findings.append({
                "id": _finding_id(source, kind, field),
                "source": source,
                "type": kind,
                "severity": severity,
                "title": f"{field.replace('_', ' ').title()} observation",
                "description": str(item.get("evidence") or "A consistency observation requires review."),
                "details": {
                    "field": field,
                    "values": item.get("values", []),
                },
                "interpretation": "This is a content-level observation and should be checked against the source document.",
            })

    formatting = forensics.get("formatting")
    if isinstance(formatting, dict):
        if formatting.get("status") == "error":
            unavailable_sources.append({
                "source": "formatting",
                "reason": formatting.get("error") or "Formatting analysis failed.",
            })
        for index, item in enumerate(formatting.get("anomalies", [])):
            if not isinstance(item, dict):
                continue
            page = item.get("page", "unknown")
            excerpt = str(item.get("text_excerpt") or "")
            findings.append({
                "id": _finding_id("formatting", "uncommon_style", f"{page} {excerpt}"),
                "source": "formatting",
                "type": "uncommon_text_style",
                "severity": "low",
                "title": "Uncommon text style",
                "description": str(item.get("reason") or "A text style differs from the document's dominant style."),
                "details": {
                    "page": page,
                    "text_excerpt": excerpt,
                    "font": item.get("font"),
                    "font_size": item.get("size"),
                },
                "interpretation": "Formatting differences may be intentional, such as headings or emphasis; inspect the cited text in context.",
            })

    for source in ("fingerprint", "metadata", "formatting", "visual", "ela"):
        stage = forensics.get(source)
        if isinstance(stage, dict) and stage.get("status") == "error":
            if not any(item["source"] == source for item in unavailable_sources):
                unavailable_sources.append({
                    "source": source,
                    "reason": stage.get("error") or "Analysis stage failed.",
                })
        elif stage is None:
            unavailable_sources.append({
                "source": source,
                "reason": "No result was returned for this analysis stage.",
            })

    findings.sort(key=lambda item: (
        _SEVERITY_ORDER.get(item["severity"], 99), item["source"], item["id"]
    ))
    counts = Counter(item["severity"] for item in findings)
    return {
        "status": "partial" if unavailable_sources else "complete",
        "findings": findings,
        "summary": {
            "total_findings": len(findings),
            "by_severity": {
                severity: counts.get(severity, 0)
                for severity in ("critical", "high", "medium", "low", "info")
            },
            "unavailable_sources": len(unavailable_sources),
        },
        "unavailable_sources": unavailable_sources,
        "review_note": (
            "Evidence items are indicators for human review, not a determination of authenticity. "
            "No single observation proves tampering."
        ),
    }
