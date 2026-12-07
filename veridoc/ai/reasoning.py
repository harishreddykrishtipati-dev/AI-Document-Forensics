"""Optional Gemma-compatible interpretation of minimized forensic evidence."""

import json
import os


_DEFAULT_MODEL = "gemma-4-31b-it"


def _build_payload(evidence: dict, risk_assessment: dict, ela: dict | None) -> dict:
    """Exclude source text, extracted field values, file paths, and raw documents."""
    findings = []
    for item in evidence.get("findings", []):
        if not isinstance(item, dict):
            continue
        findings.append({
            "source": item.get("source"),
            "type": item.get("type"),
            "severity": item.get("severity"),
            "title": item.get("title"),
        })

    ela_summary = {"status": "not_available", "image_count": 0, "metrics": []}
    if isinstance(ela, dict):
        ela_summary["status"] = ela.get("status", "unknown")
        ela_summary["image_count"] = ela.get("image_count", 0)
        for item in ela.get("images", []):
            if isinstance(item, dict) and item.get("status") == "complete":
                ela_summary["metrics"].append({
                    "source_format": item.get("source_format"),
                    "mean_error": item.get("mean_error"),
                    "p95_error": item.get("p95_error"),
                    "pixels_above_threshold_percent": item.get("pixels_above_threshold_percent"),
                })

    return {
        "evidence_summary": evidence.get("summary", {}),
        "findings": findings,
        "risk": {
            "score": risk_assessment.get("score"),
            "level": risk_assessment.get("level"),
            "confidence": risk_assessment.get("confidence"),
            "severity_counts": risk_assessment.get("severity_counts", {}),
        },
        "ela": ela_summary,
    }


def _parse_response(response_text: str) -> dict:
    """Parse a JSON object, tolerating a surrounding Markdown code fence."""
    text = (response_text or "").strip()
    fence = chr(96) * 3
    if text.startswith(fence):
        lines = text.splitlines()
        if len(lines) >= 3 and lines[-1].strip() == fence:
            text = "\n".join(lines[1:-1]).strip()
    parsed = json.loads(text)
    if not isinstance(parsed, dict):
        raise ValueError("AI response must be a JSON object")
    summary = parsed.get("summary")
    observations = parsed.get("observations", [])
    review_steps = parsed.get("review_steps", [])
    limitations = parsed.get("limitations", [])
    if not isinstance(summary, str) or not summary.strip():
        raise ValueError("AI response is missing a valid summary")
    for name, values in (
        ("observations", observations),
        ("review_steps", review_steps),
        ("limitations", limitations),
    ):
        if not isinstance(values, list) or not all(isinstance(value, str) for value in values):
            raise ValueError(f"AI response {name} must be a list of strings")
    return {
        "summary": summary.strip(),
        "observations": observations[:8],
        "review_steps": review_steps[:8],
        "limitations": limitations[:8],
    }

def generate_ai_review(
    evidence: dict,
    risk_assessment: dict,
    ela: dict | None = None,
    api_key: str | None = None,
    model: str | None = None,
    client=None,
) -> dict:
    """Ask a configured Google GenAI model to explain evidence without verdicts.

    Only aggregate counts, finding categories, severities, and ELA metrics are
    sent. Original documents, extracted text, field values, and file paths are
    deliberately excluded from the request.
    """
    if not isinstance(evidence, dict) or not isinstance(risk_assessment, dict):
        raise TypeError("evidence and risk_assessment must be dictionaries")

    api_key = api_key or os.getenv("GEMINI_API_KEY")
    model = model or os.getenv("VERIDOC_AI_MODEL") or _DEFAULT_MODEL
    if client is None and not api_key:
        return {
            "status": "skipped",
            "provider": "Google GenAI",
            "model": model,
            "summary": None,
            "observations": [],
            "review_steps": [],
            "limitations": ["AI review is disabled because GEMINI_API_KEY is not configured."],
            "error": None,
        }

    payload = _build_payload(evidence, risk_assessment, ela)
    prompt = (
        "You are an assistant supporting a human document-forensics reviewer. "
        "Interpret only the supplied structured evidence. Do not declare a document "
        "genuine, forged, authentic, or fake. Do not infer facts absent from the data. "
        "Explain that ELA differences can be caused by normal recompression and image "
        "content. Distinguish observations from hypotheses, mention uncertainty, and "
        "suggest practical manual review steps. Return only a JSON object with exactly "
        "these fields: summary (string), observations (array of strings), "
        "review_steps (array of strings), limitations (array of strings).\n\n"
        "Structured evidence:\n" + json.dumps(payload, ensure_ascii=False)
    )

    try:
        if client is None:
            from google import genai
            client = genai.Client(api_key=api_key)
        response = client.models.generate_content(model=model, contents=prompt)
        parsed = _parse_response(getattr(response, "text", "") or "")
        return {
            "status": "complete",
            "provider": "Google GenAI",
            "model": model,
            **parsed,
            "data_scope": "Minimized evidence summaries only; no document or extracted source text sent.",
            "error": None,
        }
    except Exception as error:
        return {
            "status": "error",
            "provider": "Google GenAI",
            "model": model,
            "summary": None,
            "observations": [],
            "review_steps": [],
            "limitations": ["AI output is optional and must be reviewed by a human."],
            "error": str(error),
        }
