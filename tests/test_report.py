from datetime import datetime, timezone

import pymupdf as fitz
import pytest

from veridoc.report import build_pdf_report, report_download_name


def sample_result():
    return {
        "success": True,
        "document": {"filename": "sample <certificate>.pdf", "file_type": "pdf"},
        "extraction": {"text": "PRIVATE EXTRACTED TEXT MUST NOT APPEAR", "pages": []},
        "risk_assessment": {
            "score": 29,
            "level": "moderate",
            "confidence": "good",
            "severity_counts": {
                "critical": 0, "high": 1, "medium": 0, "low": 1, "info": 0,
            },
            "interpretation": "A screening heuristic, not a calibrated probability.",
        },
        "evidence": {
            "findings": [
                {
                    "id": "finding-1",
                    "severity": "high",
                    "title": "Conflicting identifier",
                    "description": "Two identifier values were observed.",
                    "source": "consistency",
                    "type": "conflict",
                    "details": {"values": ["A-100", "A-101"]},
                    "interpretation": "Check the source document.",
                }
            ],
            "unavailable_sources": [{"source": "ela", "reason": "No image resources."}],
            "summary": {"by_severity": {"high": 1}, "unavailable_sources": 1},
        },
        "forensics": {
            "fingerprint": {"status": "complete", "algorithm": "SHA-256", "value": "a" * 64},
            "metadata": {"status": "complete"},
            "formatting": {"status": "complete"},
            "visual": {"status": "complete"},
            "ela": {"status": "not_applicable"},
        },
        "ai_review": {
            "status": "complete",
            "summary": "Review the identifier conflict.",
            "observations": ["The identifier values differ."],
            "review_steps": ["Compare with the issuer record."],
            "limitations": ["Automated review can be incomplete."],
        },
    }


def test_build_pdf_report_returns_readable_pdf_with_review_sections():
    pdf_bytes = build_pdf_report(
        sample_result(),
        generated_at=datetime(2026, 12, 10, tzinfo=timezone.utc),
    )

    assert pdf_bytes.startswith(b"%PDF-")
    with fitz.open(stream=pdf_bytes, filetype="pdf") as document:
        text = "\n".join(page.get_text() for page in document)

    for expected in (
        "VERIDOC", "Document Forensics Report", "sample <certificate>.pdf",
        "Screening assessment", "29/100", "Evidence register",
        "Conflicting identifier", "Unavailable checks", "Optional AI review",
        "Interpretation and limitations", "SHA-256",
    ):
        assert expected in text
    assert "PRIVATE EXTRACTED TEXT MUST NOT APPEAR" not in text


def test_report_escapes_untrusted_markup_and_includes_findings():
    result = sample_result()
    result["evidence"]["findings"][0]["description"] = "<script>alert(1)</script>"

    pdf_bytes = build_pdf_report(result)
    with fitz.open(stream=pdf_bytes, filetype="pdf") as document:
        text = "\n".join(page.get_text() for page in document)

    assert "<script>" in text
    assert "alert(1)" in text


@pytest.mark.parametrize("result", [None, {}, {"success": False}])
def test_report_rejects_unsuccessful_results(result):
    with pytest.raises(ValueError):
        build_pdf_report(result)


def test_report_requires_document_metadata():
    with pytest.raises(ValueError, match="document metadata"):
        build_pdf_report({"success": True})


def test_report_rejects_non_list_findings():
    result = sample_result()
    result["evidence"]["findings"] = {}
    with pytest.raises(ValueError, match="findings must be a list"):
        build_pdf_report(result)


def test_download_name_is_safe_and_bounded():
    name = report_download_name("../../my private certificate.pdf")

    assert name.startswith("VERIDOC_my_private_certificate.pdf_report.pdf")
    assert "/" not in name
    assert "\\\\" not in name



def test_report_handles_empty_evidence_register():
    result = sample_result()
    result["evidence"]["findings"] = []
    result["evidence"]["unavailable_sources"] = []

    pdf_bytes = build_pdf_report(result)
    with fitz.open(stream=pdf_bytes, filetype="pdf") as document:
        text = "\n".join(page.get_text() for page in document)

    assert "No evidence-register findings were generated" in text
    assert "Interpretation and limitations" in text


def test_report_download_name_handles_empty_and_long_names():
    assert report_download_name("") == "VERIDOC_document_report.pdf"
    long_name = report_download_name("x" * 200 + ".pdf")
    assert len(long_name) <= len("VERIDOC__report.pdf") + 80
