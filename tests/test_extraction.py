import fitz
from PIL import Image

from veridoc import extraction


def _make_mixed_pdf(path):
    document = fitz.open()
    text_page = document.new_page()
    text_page.insert_text((72, 72), "Selectable text")
    document.new_page()  # A blank page exercises the OCR fallback.
    document.save(path)
    document.close()


def test_pdf_uses_text_layer_and_ocr_only_for_scanned_pages(tmp_path, monkeypatch):
    file_path = tmp_path / "mixed.pdf"
    _make_mixed_pdf(file_path)
    ocr_calls = []

    monkeypatch.setattr(extraction, "_configure_tesseract", lambda: None)
    monkeypatch.setattr(
        extraction.pytesseract,
        "image_to_string",
        lambda image: ocr_calls.append(image) or "Recognized scan text",
    )

    result = extraction.extract_pdf_text(str(file_path))

    assert result["success"] is True
    assert result["page_count"] == 2
    assert [page["method"] for page in result["pages"]] == ["pdf_text", "ocr"]
    assert result["pages"][0]["text"] == "Selectable text"
    assert result["pages"][1]["text"] == "Recognized scan text"
    assert result["text"] == "Selectable text\nRecognized scan text"
    assert len(ocr_calls) == 1


def test_image_extraction_converts_input_to_rgb_before_ocr(tmp_path, monkeypatch):
    file_path = tmp_path / "scan.png"
    Image.new("RGBA", (20, 10), (255, 255, 255, 120)).save(file_path)
    observed_modes = []

    monkeypatch.setattr(extraction, "_configure_tesseract", lambda: None)
    monkeypatch.setattr(
        extraction.pytesseract,
        "image_to_string",
        lambda image: observed_modes.append(image.mode) or "Image text",
    )

    result = extraction.extract_image_text(str(file_path))

    assert result["success"] is True
    assert result["method"] == "ocr"
    assert result["page_count"] == 1
    assert result["text"] == "Image text"
    assert observed_modes == ["RGB"]


def test_extraction_dispatches_supported_images_and_rejects_unknown_types(
    tmp_path, monkeypatch
):
    image_path = tmp_path / "scan.JPG"
    image_path.write_bytes(b"placeholder")
    monkeypatch.setattr(
        extraction, "extract_image_text",
        lambda path: {"success": True, "text": path, "method": "ocr"},
    )

    assert extraction.extract_text(str(image_path))["text"] == str(image_path)

    unsupported = extraction.extract_text(str(tmp_path / "notes.txt"))
    assert unsupported["success"] is False
    assert unsupported["error"] == "Unsupported file type."


def test_pdf_reports_ocr_failure_without_returning_partial_success(tmp_path, monkeypatch):
    file_path = tmp_path / "scanned.pdf"
    document = fitz.open()
    document.new_page()
    document.save(file_path)
    document.close()

    monkeypatch.setattr(extraction, "_configure_tesseract", lambda: None)

    def fail_ocr(_image):
        raise RuntimeError("Tesseract unavailable")

    monkeypatch.setattr(extraction.pytesseract, "image_to_string", fail_ocr)

    result = extraction.extract_pdf_text(str(file_path))

    assert result == {
        "success": False,
        "method": "pdf_text_or_ocr",
        "page_count": 0,
        "text": "",
        "pages": [],
        "error": "Tesseract unavailable",
    }
