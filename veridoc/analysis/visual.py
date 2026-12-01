"""Inspect embedded PDF image placements and source-image properties."""

from pathlib import Path

import fitz
from PIL import Image


def analyze_visuals(file_path: str) -> dict:
    """Describe image objects and placements without claiming they are edits.

    This initial implementation does not perform Error Level Analysis (ELA)
    or decide whether an image has been manipulated.
    """
    path = Path(file_path)
    extension = path.suffix.lower()

    try:
        if extension == ".pdf":
            images = []
            with fitz.open(path) as document:
                for page_number, page in enumerate(document, start=1):
                    page_area = max(float(page.rect.width * page.rect.height), 1.0)
                    seen_xrefs = set()
                    for image_info in page.get_images(full=True):
                        xref = image_info[0]
                        if xref in seen_xrefs:
                            continue
                        seen_xrefs.add(xref)
                        try:
                            extracted = document.extract_image(xref)
                            width = int(extracted.get("width") or 0)
                            height = int(extracted.get("height") or 0)
                        except Exception:
                            width, height = 0, 0
                        for rect in page.get_image_rects(xref):
                            area_ratio = float(rect.width * rect.height) / page_area
                            images.append({
                                "page": page_number,
                                "xref": xref,
                                "pixel_width": width,
                                "pixel_height": height,
                                "bbox": [round(float(v), 2) for v in rect],
                                "page_area_ratio": round(area_ratio, 4),
                            })
            return {
                "status": "complete", "kind": "pdf_embedded_images",
                "image_count": len(images), "images": images,
                "note": "Image placement is descriptive; it does not establish image authenticity.",
                "error": None,
            }

        if extension in {".png", ".jpg", ".jpeg"}:
            with Image.open(path) as image:
                return {
                    "status": "complete", "kind": "source_image",
                    "image_count": 1,
                    "images": [{
                        "pixel_width": image.width,
                        "pixel_height": image.height,
                        "format": image.format,
                        "mode": image.mode,
                        "has_alpha": "A" in image.getbands(),
                    }],
                    "note": "Source-image properties only; no manipulation detection is performed.",
                    "error": None,
                }

        return {
            "status": "not_applicable", "kind": None,
            "image_count": 0, "images": [], "note": None,
            "error": "Unsupported file type.",
        }
    except Exception as error:
        return {
            "status": "error", "kind": "pdf_embedded_images" if extension == ".pdf" else "source_image",
            "image_count": 0, "images": [], "note": None, "error": str(error),
        }
