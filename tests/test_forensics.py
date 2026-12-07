import hashlib

import fitz
from PIL import Image

from veridoc.analysis import (
    analyze_forensics,
    analyze_formatting,
    analyze_visuals,
    extract_metadata,
    generate_sha256,
)


def _make_pdf(path, with_image=False):
    document = fitz.open()
    page = document.new_page()
    page.insert_text((72, 72), "VERIDOC synthetic test document", fontsize=12)
    for index in range(12):
        page.insert_text((72, 100 + index * 18), f"Repeated body line number {index}", fontsize=10)
    page.insert_text((72, 340), "Uncommon label", fontsize=18, fontname="helv")
    if with_image:
        image_path = path.with_suffix(".png")
        Image.new("RGB", (30, 20), "white").save(image_path)
        page.insert_image(fitz.Rect(72, 370, 172, 430), filename=str(image_path))
    document.set_metadata({"title": "Synthetic Test PDF", "author": "VERIDOC tests"})
    document.save(path)
    document.close()


def test_sha256_matches_standard_library_and_streams_file(tmp_path):
    file_path = tmp_path / "sample.bin"
    payload = b"VERIDOC evidence" * 1000
    file_path.write_bytes(payload)
    assert generate_sha256(str(file_path), chunk_size=31) == hashlib.sha256(payload).hexdigest()


def test_sha256_rejects_invalid_chunk_size(tmp_path):
    file_path = tmp_path / "empty.bin"
    file_path.write_bytes(b"")
    try:
        generate_sha256(str(file_path), chunk_size=0)
    except ValueError as error:
        assert "positive integer" in str(error)
    else:
        raise AssertionError("Expected ValueError for zero chunk size")


def test_pdf_metadata_is_extracted_without_claiming_absence_is_suspicious(tmp_path):
    file_path = tmp_path / "metadata.pdf"
    _make_pdf(file_path)
    result = extract_metadata(str(file_path))
    assert result["status"] == "complete"
    assert result["metadata"]["title"] == "Synthetic Test PDF"
    assert result["metadata"]["author"] == "VERIDOC tests"
    assert result["page_count"] == 1
    assert result["has_metadata"] is True


def test_formatting_analysis_returns_style_summary_and_review_context(tmp_path):
    file_path = tmp_path / "formatting.pdf"
    _make_pdf(file_path)
    result = analyze_formatting(str(file_path))
    assert result["status"] == "complete"
    assert result["total_text_spans"] >= 10
    assert result["dominant_font"]
    assert "Uncommon label" in [item["text_excerpt"] for item in result["anomalies"]]
    assert result["scoring_applied"] is True


def test_visual_analysis_reports_embedded_image_placement(tmp_path):
    file_path = tmp_path / "visual.pdf"
    _make_pdf(file_path, with_image=True)
    result = analyze_visuals(str(file_path))
    assert result["status"] == "complete"
    assert result["image_count"] == 1
    assert result["images"][0]["pixel_width"] == 30
    assert result["images"][0]["page"] == 1


def test_raster_image_metadata_and_visual_properties(tmp_path):
    file_path = tmp_path / "scan.png"
    Image.new("RGBA", (40, 25), (255, 255, 255, 100)).save(file_path)
    metadata = extract_metadata(str(file_path))
    visuals = analyze_visuals(str(file_path))
    assert metadata["status"] == "complete"
    assert metadata["image_format"] == "PNG"
    assert visuals["images"][0]["pixel_width"] == 40
    assert visuals["images"][0]["has_alpha"] is True
    assert analyze_formatting(str(file_path))["status"] == "not_applicable"


def test_forensics_keeps_each_analysis_stage_independent(tmp_path):
    file_path = tmp_path / "damaged.pdf"
    file_path.write_bytes(b"not actually a PDF")
    result = analyze_forensics(str(file_path))
    assert result["fingerprint"]["status"] == "complete"
    assert result["metadata"]["status"] == "error"
    assert result["formatting"]["status"] == "error"
    assert result["visual"]["status"] == "error"
    assert result["ela"]["status"] == "error"
    assert "proves tampering" in result["review_note"]


def test_sha256_handles_empty_files_and_one_byte_chunks(tmp_path):
    file_path = tmp_path / "empty.bin"
    file_path.write_bytes(b"")
    assert generate_sha256(str(file_path), chunk_size=1) == hashlib.sha256(b"").hexdigest()

    file_path.write_bytes(b"abcdef")
    assert generate_sha256(str(file_path), chunk_size=1) == hashlib.sha256(b"abcdef").hexdigest()


def test_sha256_rejects_boolean_and_non_integer_chunk_sizes(tmp_path):
    file_path = tmp_path / "payload.bin"
    file_path.write_bytes(b"payload")

    for invalid_size in (True, 1.5, "16", -1):
        try:
            generate_sha256(str(file_path), chunk_size=invalid_size)
        except ValueError as error:
            assert "positive integer" in str(error)
        else:
            raise AssertionError(f"Expected ValueError for {invalid_size!r}")


def test_formatting_does_not_score_short_documents(tmp_path):
    file_path = tmp_path / "short.pdf"
    document = fitz.open()
    page = document.new_page()
    page.insert_text((72, 72), "Short document", fontsize=12)
    page.insert_text((72, 100), "A second line", fontsize=18)
    document.save(file_path)
    document.close()

    result = analyze_formatting(str(file_path))

    assert result["status"] == "complete"
    assert result["total_text_spans"] == 2
    assert result["scoring_applied"] is False
    assert result["anomalies"] == []


def test_visual_analysis_counts_multiple_placements_of_same_pdf_image(tmp_path):
    file_path = tmp_path / "reused-image.pdf"
    image_path = tmp_path / "reused.png"
    Image.new("RGB", (12, 8), "white").save(image_path)
    document = fitz.open()
    page = document.new_page()
    page.insert_image(fitz.Rect(40, 40, 100, 80), filename=str(image_path))
    page.insert_image(fitz.Rect(120, 40, 180, 80), filename=str(image_path))
    document.save(file_path)
    document.close()

    result = analyze_visuals(str(file_path))

    assert result["status"] == "complete"
    assert result["image_count"] == 2
    assert [item["page"] for item in result["images"]] == [1, 1]
    assert result["images"][0]["xref"] == result["images"][1]["xref"]
