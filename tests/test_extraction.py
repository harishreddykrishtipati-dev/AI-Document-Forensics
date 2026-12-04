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
    ocr_inputs = []

    monkeypatch.setattr(extraction, "_configure_tesseract", lambda: None)
    monkeypatch.setattr(
        extraction.pytesseract,
        "image_to_string",
        lambda image: ocr_inputs.append(image) or "Recognized scan text",
    )

    result = extraction.extract_pdf_text(str(file_path))

    assert result["success"] is True
    assert result["page_count"] == 2
    assert [page["method"] for page in result["pages"]] == ["pdf_text", "ocr"]
    assert result["pages"][0]["text"] == "Selectable text"
    assert result["pages"][1]["text"] == "Recognized scan text"
    assert result["text"] == "Selectable text\\nRecognized scan text"
    assert len(ocr_inputs) == 1
    assert ocr_inputs[0].mode == "L"


def test_image_extraction_preprocesses_alpha_image_before_ocr(tmp_path, monkeypatch):
    file_path = tmp_path / "scan.png"
    Image.new("RGBA", (20, 10), (120, 120, 120, 120)).save(file_path)
    observed = []

    monkeypatch.setattr(extraction, "_configure_tesseract", lambda: None)
    monkeypatch.setattr(
        extraction.pytesseract,
        "image_to_string",
        lambda image: observed.append((image.mode, image.getextrema())) or "Image text",
    )

    result = extraction.extract_image_text(str(file_path))

    assert result["success"] is True
    assert result["method"] == "ocr"
    assert result["page_count"] == 1
    assert result["text"] == "Image text"
    assert observed[0][0] == "L"
    # 120/255 opacity gray composited over white becomes approximately 191.
    assert observed[0][1] == (191, 191)


def test_ocr_preprocessing_expands_contrast_without_mutating_source():
    source = Image.new("RGB", (3, 1))
    source.putdata([(100, 100, 100), (120, 120, 120), (140, 140, 140)])

    prepared = extraction._prepare_ocr_image(source)

    assert source.mode == "RGB"
    assert prepared.mode == "L"
    assert prepared.getextrema() == (0, 255)


def test_ocr_preprocessing_composites_transparency_on_white():
    source = Image.new("RGBA", (2, 1))
    source.putdata([(0, 0, 0, 0), (0, 0, 0, 255)])

    prepared = extraction._prepare_ocr_image(source)

    assert prepared.mode == "L"
    assert prepared.getpixel((0, 0)) == 255
    assert prepared.getpixel((1, 0)) == 0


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
