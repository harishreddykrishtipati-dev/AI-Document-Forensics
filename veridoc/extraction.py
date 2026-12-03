"""PDF text extraction with OCR fallback for scanned pages and images."""

import os
from pathlib import Path

import fitz
import pytesseract
from PIL import Image, ImageOps


def _configure_tesseract() -> None:
    """Use TESSERACT_CMD when configured; otherwise rely on system PATH."""
    configured_path = os.getenv("TESSERACT_CMD")
    if configured_path and Path(configured_path).is_file():
        pytesseract.pytesseract.tesseract_cmd = configured_path
    elif os.name == "nt":
        default_path = Path(r"C:\\Program Files\\Tesseract-OCR\\tesseract.exe")
        if default_path.is_file():
            pytesseract.pytesseract.tesseract_cmd = str(default_path)


def _prepare_ocr_image(image: Image.Image) -> Image.Image:
    """Normalize an OCR input to grayscale with expanded contrast.

    This creates a derived image and never modifies the source document. It
    keeps preprocessing deterministic and leaves binarization to Tesseract.
    """
    if "A" in image.getbands() or "transparency" in image.info:
        rgba = image.convert("RGBA")
        background = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        image = Image.alpha_composite(background, rgba).convert("RGB")

    grayscale = image.convert("L")
    return ImageOps.autocontrast(grayscale)


def extract_pdf_text(file_path: str) -> dict:
    """Extract selectable PDF text and OCR pages that contain no text layer."""
    try:
        pages, full_text = [], []
        with fitz.open(file_path) as document:
            for page_number, page in enumerate(document, start=1):
                text = page.get_text("text").strip()
                method = "pdf_text"
                if not text:
                    pixmap = page.get_pixmap(
                        matrix=fitz.Matrix(2, 2), colorspace=fitz.csRGB, alpha=False
                    )
                    image = Image.frombytes(
                        "RGB", (pixmap.width, pixmap.height), pixmap.samples
                    )
                    _configure_tesseract()
                    text = pytesseract.image_to_string(_prepare_ocr_image(image)).strip()
                    method = "ocr"
                pages.append({"page": page_number, "text": text, "method": method})
                if text:
                    full_text.append(text)
        return {"success": True, "method": "pdf_text_or_ocr",
                "page_count": len(pages), "text": "\\n".join(full_text),
                "pages": pages, "error": None}
    except Exception as error:
        return {"success": False, "method": "pdf_text_or_ocr",
                "page_count": 0, "text": "", "pages": [], "error": str(error)}


def extract_image_text(file_path: str) -> dict:
    """Extract text from a raster image using Tesseract OCR."""
    try:
        _configure_tesseract()
        with Image.open(file_path) as source_image:
            prepared_image = _prepare_ocr_image(source_image)
            text = pytesseract.image_to_string(prepared_image).strip()
        return {"success": True, "method": "ocr", "page_count": 1,
                "text": text, "pages": [{"page": 1, "text": text, "method": "ocr"}],
                "error": None}
    except Exception as error:
        return {"success": False, "method": "ocr", "page_count": 0,
                "text": "", "pages": [], "error": str(error)}


def extract_text(file_path: str) -> dict:
    """Dispatch extraction based on the supported file extension."""
    extension = Path(file_path).suffix.lower()
    if extension == ".pdf":
        return extract_pdf_text(file_path)
    if extension in {".png", ".jpg", ".jpeg"}:
        return extract_image_text(file_path)
    return {"success": False, "method": None, "page_count": 0,
            "text": "", "pages": [], "error": "Unsupported file type."}
