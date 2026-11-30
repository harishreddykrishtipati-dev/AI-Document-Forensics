from member1 import pipeline


def test_pipeline_returns_ingestion_error_for_unsupported_file(tmp_path):
    file_path = tmp_path / "document.txt"
    file_path.write_text("example", encoding="utf-8")

    result = pipeline.process_document(str(file_path))

    assert result["success"] is False
    assert result["stage"] == "ingestion"
    assert result["fields"] is None


def test_pipeline_stops_cleanly_when_extraction_fails(tmp_path, monkeypatch):
    file_path = tmp_path / "document.pdf"
    file_path.write_bytes(b"%PDF-placeholder")
    monkeypatch.setattr(
        pipeline,
        "extract_text",
        lambda _: {
            "success": False,
            "method": "pdf_text_or_ocr",
            "page_count": 0,
            "text": "",
            "pages": [],
            "error": "simulated extraction failure",
        },
    )

    result = pipeline.process_document(str(file_path))

    assert result["success"] is False
    assert result["stage"] == "extraction"
    assert result["error"] == "simulated extraction failure"


def test_pipeline_returns_structured_document_intelligence_result(tmp_path, monkeypatch):
    file_path = tmp_path / "certificate.pdf"
    file_path.write_bytes(b"%PDF-placeholder")
    monkeypatch.setattr(
        pipeline,
        "extract_text",
        lambda _: {
            "success": True,
            "method": "pdf_text",
            "page_count": 1,
            "text": (
                "Name: Harish Reddy\n"
                "Certificate ID: CERT-101\n"
                "Issuer: Example University\n"
                "Course: BTech CSE\n"
                "Date: 2026-08-25"
            ),
            "pages": [
                {
                    "page": 1,
                    "text": "sample text",
                    "method": "pdf_text",
                }
            ],
            "error": None,
        },
    )

    result = pipeline.process_document(str(file_path))

    assert result["success"] is True
    assert result["stage"] == "complete"
    assert result["document"]["filename"] == "certificate.pdf"
    assert result["fields"]["primary"]["name"] == "Harish Reddy"
    assert result["consistency"]["consistent"] is True
