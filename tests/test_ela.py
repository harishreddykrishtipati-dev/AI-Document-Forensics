import fitz
import pytest
from PIL import Image, ImageDraw

from veridoc.analysis.ela import analyze_ela


def _make_test_image(path):
    image = Image.new("RGB", (120, 80), "white")
    draw = ImageDraw.Draw(image)
    draw.rectangle((10, 10, 55, 65), fill="black")
    draw.ellipse((70, 15, 110, 60), fill="gray")
    image.save(path)


def test_ela_returns_recompression_metrics_for_raster_image(tmp_path):
    path = tmp_path / "scan.png"
    _make_test_image(path)

    result = analyze_ela(str(path))

    assert result["status"] == "complete"
    assert result["kind"] == "source_image"
    assert result["image_count"] == 1
    metrics = result["images"][0]
    assert metrics["width"] == 120
    assert metrics["height"] == 80
    assert metrics["source_format"] == "PNG"
    assert 0 <= metrics["mean_error"] <= 255
    assert 0 <= metrics["p95_error"] <= 255
    assert 0 <= metrics["pixels_above_threshold_percent"] <= 100
    assert metrics["preview_data_uri"].startswith("data:image/png;base64,")
    assert "not proof" in result["review_note"]


def test_ela_analyzes_embedded_pdf_images_once_per_xref(tmp_path):
    image_path = tmp_path / "embedded.png"
    _make_test_image(image_path)
    pdf_path = tmp_path / "with-image.pdf"
    document = fitz.open()
    page = document.new_page()
    page.insert_image(fitz.Rect(30, 30, 150, 120), filename=str(image_path))
    page.insert_image(fitz.Rect(180, 30, 300, 120), filename=str(image_path))
    document.save(pdf_path)
    document.close()

    result = analyze_ela(str(pdf_path))

    assert result["status"] == "complete"
    assert result["kind"] == "pdf_embedded_images"
    assert result["image_count"] == 1
    assert result["images"][0]["first_page"] == 1
    assert result["images"][0]["status"] == "complete"
    assert result["images"][0]["preview_data_uri"].startswith("data:image/png;base64,")


def test_ela_reports_pdf_without_embedded_images_as_not_applicable(tmp_path):
    pdf_path = tmp_path / "text-only.pdf"
    document = fitz.open()
    document.new_page()
    document.save(pdf_path)
    document.close()

    result = analyze_ela(str(pdf_path))

    assert result["status"] == "not_applicable"
    assert result["image_count"] == 0
    assert result["images"] == []


def test_ela_reports_invalid_image_as_an_error(tmp_path):
    path = tmp_path / "broken.png"
    path.write_bytes(b"not an image")

    result = analyze_ela(str(path))

    assert result["status"] == "error"
    assert result["image_count"] == 0
    assert result["error"]


@pytest.mark.parametrize("quality", [0, 96, -1, True, 90.5, "90"])
def test_ela_rejects_invalid_quality_values(tmp_path, quality):
    path = tmp_path / "sample.png"
    _make_test_image(path)

    with pytest.raises(ValueError, match="quality must be an integer"):
        analyze_ela(str(path), quality=quality)


def test_ela_marks_unsupported_file_type_not_applicable(tmp_path):
    path = tmp_path / "notes.txt"
    path.write_text("not an image", encoding="utf-8")

    result = analyze_ela(str(path))

    assert result["status"] == "not_applicable"
    assert result["error"] == "Unsupported file type."


def test_ela_composites_palette_transparency_before_recompression(tmp_path):
    path = tmp_path / "palette-transparent.png"
    image = Image.new("P", (20, 20), 1)
    image.putpalette([0, 0, 0, 255, 255, 255] + [0] * 762)
    image.info["transparency"] = 0
    image.save(path, transparency=0)

    result = analyze_ela(str(path))

    assert result["status"] == "complete"
    assert result["images"][0]["width"] == 20
    assert result["images"][0]["height"] == 20
