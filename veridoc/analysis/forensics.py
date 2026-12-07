"""Run independent forensic observations and preserve per-stage failures."""

from .ela import analyze_ela
from .fingerprint import generate_sha256
from .formatting import analyze_formatting
from .metadata import extract_metadata
from .visual import analyze_visuals


def analyze_forensics(file_path: str) -> dict:
    """Aggregate hash, metadata, formatting, visual, and ELA observations.

    Each stage is isolated so a malformed PDF metadata block, for example,
    does not prevent the remaining checks from returning useful results.
    """
    result = {}
    try:
        result["fingerprint"] = {
            "status": "complete", "algorithm": "SHA-256",
            "value": generate_sha256(file_path), "error": None,
        }
    except Exception as error:
        result["fingerprint"] = {
            "status": "error", "algorithm": "SHA-256",
            "value": None, "error": str(error),
        }

    for key, analyzer in (
        ("metadata", extract_metadata),
        ("formatting", analyze_formatting),
        ("visual", analyze_visuals),
        ("ela", analyze_ela),
    ):
        try:
            result[key] = analyzer(file_path)
        except Exception as error:
            result[key] = {"status": "error", "error": str(error)}

    result["review_note"] = (
        "These are technical observations for human review. No single result proves tampering."
    )
    return result
