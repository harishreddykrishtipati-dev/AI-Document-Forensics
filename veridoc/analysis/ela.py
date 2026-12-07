"""Error Level Analysis (ELA) metrics for raster images in PDFs and image files.

ELA is a triage aid. Recompression differences depend on image content,
format, editing history, and export settings; they are not proof of tampering.
"""

import base64
import math
from io import BytesIO
from pathlib import Path

import fitz
from PIL import Image, ImageChops, ImageOps


_MAX_IMAGE_PIXELS = 40_000_000
_MAX_PDF_IMAGES = 200
_MAX_PREVIEW_IMAGES = 20
_DEFAULT_QUALITY = 90
_PIXEL_THRESHOLD = 20


def _validate_quality(quality: int) -> None:
    if isinstance(quality, bool) or not isinstance(quality, int) or not 1 <= quality <= 95:
        raise ValueError("quality must be an integer between 1 and 95")


def _measure_image(image: Image.Image, quality: int, source_format: str | None, include_preview: bool = True) -> dict:
    """Recompress an image in memory and summarize per-pixel error levels."""
    image = ImageOps.exif_transpose(image)
    if image.width * image.height > _MAX_IMAGE_PIXELS:
        raise ValueError(f"Image exceeds the {_MAX_IMAGE_PIXELS:,}-pixel analysis limit")

    if "A" in image.getbands() or "transparency" in image.info:
        rgba = image.convert("RGBA")
        background = Image.new("RGBA", rgba.size, "white")
        original = Image.alpha_composite(background, rgba).convert("RGB")
    else:
        original = image.convert("RGB")

    encoded = BytesIO()
    original.save(encoded, format="JPEG", quality=quality, optimize=False)
    encoded.seek(0)
    with Image.open(encoded) as recompressed_file:
        recompressed = recompressed_file.convert("RGB")

    difference = ImageChops.difference(original, recompressed).convert("L")
    histogram = difference.histogram()
    total_pixels = max(original.width * original.height, 1)
    mean_error = sum(level * count for level, count in enumerate(histogram)) / total_pixels
    threshold_pixels = sum(histogram[_PIXEL_THRESHOLD + 1:])
    target = max(1, math.ceil(total_pixels * 0.95))
    cumulative = 0
    percentile_95 = 0
    for level, count in enumerate(histogram):
        cumulative += count
        if cumulative >= target:
            percentile_95 = level
            break

    preview_data_uri = None
    if include_preview:
        preview = ImageOps.autocontrast(difference)
        preview = ImageOps.contain(preview, (512, 512))
        preview = ImageOps.colorize(preview, black="#101820", white="#ff3b30")
        preview_buffer = BytesIO()
        preview.save(preview_buffer, format="PNG", optimize=True)
        encoded_preview = base64.b64encode(preview_buffer.getvalue()).decode("ascii")
        preview_data_uri = f"data:image/png;base64,{encoded_preview}"

    return {
        "status": "complete",
        "width": original.width,
        "height": original.height,
        "source_format": source_format,
        "recompression_format": "JPEG",
        "quality": quality,
        "mean_error": round(mean_error, 3),
        "p95_error": percentile_95,
        "max_error": max((level for level, count in enumerate(histogram) if count), default=0),
        "pixels_above_threshold_percent": round(threshold_pixels * 100 / total_pixels, 3),
        "pixel_threshold": _PIXEL_THRESHOLD,
        "preview_data_uri": preview_data_uri,
        "note": (
            "Recompression differences are content- and workflow-dependent. "
            "Review the original image and surrounding context; this metric is not a tampering verdict."
        ),
        "error": None,
    }


def _analyze_bytes(image_bytes: bytes, quality: int, include_preview: bool = True) -> dict:
    try:
        with Image.open(BytesIO(image_bytes)) as image:
            return _measure_image(image, quality, image.format, include_preview=include_preview)
    except Exception as error:
        return {
            "status": "error", "width": None, "height": None,
            "source_format": None, "recompression_format": "JPEG",
            "quality": quality, "mean_error": None, "p95_error": None,
            "max_error": None, "pixels_above_threshold_percent": None,
            "pixel_threshold": _PIXEL_THRESHOLD, "preview_data_uri": None,
            "note": None, "error": str(error),
        }


def analyze_ela(file_path: str, quality: int = _DEFAULT_QUALITY) -> dict:
    """Measure JPEG recompression differences for a raster image or PDF images."""
    _validate_quality(quality)
    path = Path(file_path)
    extension = path.suffix.lower()

    try:
        if extension in {".png", ".jpg", ".jpeg"}:
            with Image.open(path) as image:
                result = _measure_image(image, quality, image.format)
            return {
                "status": "complete",
                "kind": "source_image",
                "quality": quality,
                "image_count": 1,
                "images": [{"image_index": 1, **result}],
                "error": None,
                "review_note": "ELA differences are review cues only, not proof of manipulation.",
            }

        if extension == ".pdf":
            results = []
            failures = []
            seen_xrefs = set()
            truncated = False
            with fitz.open(path) as document:
                for page_number, page in enumerate(document, start=1):
                    for image_info in page.get_images(full=True):
                        xref = image_info[0]
                        if xref in seen_xrefs:
                            continue
                        if len(seen_xrefs) >= _MAX_PDF_IMAGES:
                            truncated = True
                            break
                        seen_xrefs.add(xref)
                        try:
                            extracted = document.extract_image(xref)
                            measured = _analyze_bytes(
                                extracted["image"], quality,
                                include_preview=len(results) + len(failures) < _MAX_PREVIEW_IMAGES,
                            )
                            entry = {
                                "image_index": len(results) + len(failures) + 1,
                                "xref": xref,
                                "first_page": page_number,
                                **measured,
                            }
                            if measured["status"] == "complete":
                                results.append(entry)
                            else:
                                failures.append(entry)
                        except Exception as error:
                            failures.append({
                                "image_index": len(results) + len(failures) + 1,
                                "xref": xref,
                                "first_page": page_number,
                                "status": "error",
                                "error": str(error),
                            })
                    if truncated:
                        break

            if not results and not failures:
                return {
                    "status": "not_applicable", "kind": "pdf_embedded_images",
                    "quality": quality, "image_count": 0, "images": [],
                    "error": None,
                    "review_note": "No embedded raster images were available for ELA.",
                }
            status = "partial" if failures else "complete"
            return {
                "status": status,
                "kind": "pdf_embedded_images",
                "quality": quality,
                "image_count": len(results),
                "images": results,
                "failed_images": failures,
                "truncated": truncated,
                "error": None,
                "review_note": "ELA measures extracted image resources, not the full rendered page. Differences are not proof of manipulation.",
            }

        return {
            "status": "not_applicable", "kind": None, "quality": quality,
            "image_count": 0, "images": [], "error": "Unsupported file type.",
            "review_note": None,
        }
    except Exception as error:
        return {
            "status": "error",
            "kind": "pdf_embedded_images" if extension == ".pdf" else "source_image",
            "quality": quality, "image_count": 0, "images": [],
            "error": str(error), "review_note": None,
        }
