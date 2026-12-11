import base64
from datetime import datetime, timezone
from io import BytesIO

import pymupdf as fitz
import pytest
from PIL import Image, ImageDraw

from veridoc.pipeline import process_document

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



def _make_pdf_with_embedded_image(path):
    image = Image.new("RGB", (160, 100), "white")
    draw = ImageDraw.Draw(image)
    draw.rectangle((8, 8, 70, 90), fill="black")
    draw.ellipse((85, 15, 145, 85), fill="gray")
    image_bytes = BytesIO()
    image.save(image_bytes, format="PNG")

    document = fitz.open()
    page = document.new_page()
    page.insert_text((50, 45), "VERIDOC synthetic report integration fixture")
    page.insert_image(fitz.Rect(50, 80, 210, 180), stream=image_bytes.getvalue())
    document.save(path)
    document.close()


def test_pipeline_result_with_embedded_image_produces_pdf_with_ela_preview(tmp_path):
    source = tmp_path / "synthetic-evidence.pdf"
    _make_pdf_with_embedded_image(source)

    result = process_document(str(source))
    assert result["success"] is True
    ela = result["forensics"]["ela"]
    assert ela["status"] == "complete"
    assert ela["images"][0]["preview_data_uri"].startswith("data:image/png;base64,")

    pdf_bytes = build_pdf_report(result)
    with fitz.open(stream=pdf_bytes, filetype="pdf") as report:
        text = "\n".join(page.get_text() for page in report)
        embedded_report_images = sum(len(page.get_images(full=True)) for page in report)

    assert "Visual inspection" in text
    assert "Embedded image placements" in text
    assert "Visual evidence" in text
    assert "Error Level Analysis" in text
    assert "Mean error" in text
    assert "Page 1" in text
    assert embedded_report_images >= 1


def test_report_rejects_invalid_ela_preview_without_failing_export():
    result = sample_result()
    result["forensics"]["ela"] = {
        "status": "complete",
        "image_count": 1,
        "review_note": "ELA is not proof of manipulation.",
        "images": [{
            "image_index": 1,
            "status": "complete",
            "preview_data_uri": "data:image/png;base64,not-valid",
            "mean_error": 1.2,
            "p95_error": 5,
            "pixels_above_threshold_percent": 0.2,
        }],
    }

    pdf_bytes = build_pdf_report(result)
    with fitz.open(stream=pdf_bytes, filetype="pdf") as report:
        text = "\n".join(page.get_text() for page in report)

    assert "Heatmap preview unavailable or rejected" in text
    assert "ELA is not proof of manipulation." in text



def _unique_preview(index):
    image = Image.new("RGB", (24, 16), (index * 30, index * 10, index * 5))
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def test_report_limits_number_of_embedded_ela_previews():
    result = sample_result()
    image = Image.new("RGB", (24, 16), "white")
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    data_uri = "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")
    result["forensics"]["ela"] = {
        "status": "complete",
        "image_count": 6,
        "review_note": "Review source images; this is not a verdict.",
        "images": [
            {
                "image_index": index,
                "status": "complete",
                "preview_data_uri": "data:image/png;base64," + base64.b64encode(_unique_preview(index)).decode("ascii"),
                "width": 24,
                "height": 16,
                "source_format": "PNG",
                "mean_error": 0.1,
                "p95_error": 1,
                "pixels_above_threshold_percent": 0.0,
            }
            for index in range(1, 7)
        ],
    }

    pdf_bytes = build_pdf_report(result)
    with fitz.open(stream=pdf_bytes, filetype="pdf") as report:
        text = "\n".join(page.get_text() for page in report)
        embedded_report_images = sum(len(page.get_images(full=True)) for page in report)

    assert embedded_report_images == 4
    assert "2 preview(s) omitted" in text
