from veridoc import pipeline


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
    monkeypatch.setattr(pipeline, "extract_text", lambda _: {
        "success": False, "method": "pdf_text_or_ocr", "page_count": 0,
        "text": "", "pages": [], "error": "simulated extraction failure",
    })
    result = pipeline.process_document(str(file_path))
    assert result["success"] is False
    assert result["stage"] == "extraction"
    assert result["error"] == "simulated extraction failure"


def test_pipeline_returns_structured_document_intelligence_and_forensics(tmp_path, monkeypatch):
    file_path = tmp_path / "certificate.pdf"
    file_path.write_bytes(b"%PDF-placeholder")
    monkeypatch.setattr(pipeline, "generate_ai_review", lambda *args: {"status": "skipped"})
    monkeypatch.setattr(pipeline, "extract_text", lambda _: {
        "success": True, "method": "pdf_text", "page_count": 1,
        "text": "Name: Harish Reddy\nName: Alternate Person\nCertificate ID: CERT-101\nIssuer: Example University\nCourse: BTech CSE\nDate: 2026-08-25",
        "pages": [{"page": 1, "text": "sample text", "method": "pdf_text"}],
        "error": None,
    })
    result = pipeline.process_document(str(file_path))
    assert result["success"] is True
    assert result["stage"] == "complete"
    assert result["document"]["filename"] == "certificate.pdf"
    assert result["fields"]["primary"]["name"] == "Harish Reddy"
    assert result["consistency"]["consistent"] is False
    assert result["forensics"]["fingerprint"]["status"] == "complete"
    assert result["forensics"]["fingerprint"]["value"]
    assert result["forensics"]["metadata"]["status"] == "error"
    assert result["evidence"]["status"] == "partial"
    assert result["evidence"]["summary"]["total_findings"] == 1
    assert result["evidence"]["findings"][0]["source"] == "consistency"
    assert result["evidence"]["findings"][0]["severity"] == "high"
    assert result["evidence"]["summary"]["unavailable_sources"] >= 1
    assert result["risk_assessment"]["status"] == "complete"
    assert 0 <= result["risk_assessment"]["score"] <= 100
    assert result["ai_review"]["status"] == "skipped"


def test_pipeline_preserves_extracted_content_if_forensics_orchestrator_raises(
    tmp_path, monkeypatch
):
    file_path = tmp_path / "certificate.pdf"
    file_path.write_bytes(b"%PDF-placeholder")
    monkeypatch.setattr(pipeline, "extract_text", lambda _: {
        "success": True, "method": "pdf_text", "page_count": 1,
        "text": "Name: Harish Reddy",
        "pages": [{"page": 1, "text": "Name: Harish Reddy", "method": "pdf_text"}],
        "error": None,
    })

    def fail_forensics(_):
        raise RuntimeError("unexpected orchestration failure")

    monkeypatch.setattr(pipeline, "analyze_forensics", fail_forensics)
    monkeypatch.setattr(pipeline, "generate_ai_review", lambda *args: {"status": "skipped"})

    result = pipeline.process_document(str(file_path))

    assert result["success"] is True
    assert result["stage"] == "complete"
    assert result["fields"]["primary"]["name"] == "Harish Reddy"
    assert result["forensics"] == {
        "status": "error",
        "error": "unexpected orchestration failure",
    }
    assert result["risk_assessment"]["status"] == "complete"
    assert result["ai_review"]["status"] == "skipped"
