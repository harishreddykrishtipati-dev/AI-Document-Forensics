"""Explainable, rule-based screening score derived from the evidence register."""

from collections import Counter


_SEVERITY_WEIGHTS = {
    "critical": 40,
    "high": 25,
    "medium": 12,
    "low": 4,
    "info": 1,
}


def calculate_risk(evidence: dict) -> dict:
    """Calculate a capped screening score; this is not a probability of fraud."""
    if not isinstance(evidence, dict):
        raise TypeError("evidence must be a dictionary")
    findings = evidence.get("findings", [])
    if not isinstance(findings, list):
        raise TypeError("evidence.findings must be a list")

    factors = []
    counts = Counter()
    raw_score = 0
    for finding in findings:
        if not isinstance(finding, dict):
            continue
        severity = str(finding.get("severity") or "info").lower()
        weight = _SEVERITY_WEIGHTS.get(severity, 0)
        if weight == 0:
            continue
        counts[severity] += 1
        raw_score += weight
        factors.append({
            "finding_id": finding.get("id"),
            "source": finding.get("source"),
            "severity": severity,
            "weight": weight,
            "contribution": weight,
        })

    score = min(100, raw_score)
    if score >= 70:
        level = "high"
    elif score >= 40:
        level = "elevated"
    elif score >= 20:
        level = "moderate"
    else:
        level = "low"

    unavailable = int(evidence.get("summary", {}).get("unavailable_sources", 0) or 0)
    confidence = "good" if unavailable == 0 else "moderate" if unavailable == 1 else "limited"
    return {
        "status": "complete",
        "score": score,
        "level": level,
        "confidence": confidence,
        "finding_count": len(factors),
        "severity_counts": {
            severity: counts.get(severity, 0)
            for severity in ("critical", "high", "medium", "low", "info")
        },
        "factors": factors,
        "unavailable_sources": unavailable,
        "method": "severity_weighted_evidence_sum_capped_at_100",
        "interpretation": (
            "This is a configurable screening score based on recorded observations, "
            "not a calibrated probability or a determination of authenticity. "
            "A low score does not establish that a document is genuine."
        ),
    }
