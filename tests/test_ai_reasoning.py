import json
from types import SimpleNamespace

from veridoc.ai.reasoning import generate_ai_review


class FakeModels:
    def __init__(self, text):
        self.text = text
        self.calls = []

    def generate_content(self, **kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(text=self.text)


class FakeClient:
    def __init__(self, text):
        self.models = FakeModels(text)


def _inputs():
    evidence = {
        "summary": {"total_findings": 1, "by_severity": {"high": 1}, "unavailable_sources": 0},
        "findings": [{
            "id": "contains-private-excerpt",
            "source": "consistency",
            "type": "name_inconsistency",
            "severity": "high",
            "title": "Name observation",
            "description": "Private Name: Alice Example",
            "details": {"values": ["Alice Example", "Bob Example"]},
        }],
    }
    risk = {
        "score": 25, "level": "moderate", "confidence": "good",
        "severity_counts": {"high": 1},
    }
    ela = {
        "status": "complete", "image_count": 1,
        "images": [{
            "status": "complete", "source_format": "JPEG",
            "mean_error": 4.2, "p95_error": 18,
            "pixels_above_threshold_percent": 1.5,
        }],
    }
    return evidence, risk, ela


def test_ai_review_skips_cleanly_without_api_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    evidence, risk, ela = _inputs()

    result = generate_ai_review(evidence, risk, ela)

    assert result["status"] == "skipped"
    assert result["summary"] is None
    assert result["model"] == "gemma-4-31b-it"
    assert "not configured" in result["limitations"][0]


def test_ai_review_sends_minimized_evidence_and_parses_json():
    evidence, risk, ela = _inputs()
    response = {
        "summary": "One content conflict requires review.",
        "observations": ["A high-severity consistency finding is present."],
        "review_steps": ["Compare the relevant source fields."],
        "limitations": ["The score is not a probability."],
    }
    client = FakeClient(json.dumps(response))

    result = generate_ai_review(evidence, risk, ela, client=client, model="gemma-test")

    assert result["status"] == "complete"
    assert result["model"] == "gemma-test"
    assert result["summary"] == response["summary"]
    assert result["review_steps"] == response["review_steps"]
    prompt = client.models.calls[0]["contents"]
    assert "Alice Example" not in prompt
    assert "Bob Example" not in prompt
    assert "Private Name" not in prompt
    assert "contains-private-excerpt" not in prompt
    assert "name_inconsistency" in prompt
    assert "no document or extracted source text sent" in result["data_scope"].lower()


def test_ai_review_returns_structured_error_for_invalid_model_output():
    client = FakeClient("This is not JSON")

    result = generate_ai_review({"findings": [], "summary": {}}, {}, client=client)

    assert result["status"] == "error"
    assert result["summary"] is None
    assert result["error"]


def test_ai_review_rejects_non_dictionary_inputs():
    import pytest

    with pytest.raises(TypeError, match="must be dictionaries"):
        generate_ai_review([], {})


def test_ai_review_accepts_json_inside_markdown_fence():
    fenced = "```json\n{\"summary\":\"Review the evidence.\",\"observations\":[],\"review_steps\":[],\"limitations\":[]}\n```"
    client = FakeClient(fenced)

    result = generate_ai_review({"findings": [], "summary": {}}, {}, client=client)

    assert result["status"] == "complete"
    assert result["summary"] == "Review the evidence."
