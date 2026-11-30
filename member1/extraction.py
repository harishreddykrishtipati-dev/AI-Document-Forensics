"""PDF text extraction and image OCR helpers for the Document Intelligence layer."""

import os
from pathlib import Path

import fitz
import pytesseract
from PIL import Image


def _configure_tesseract() -> None:
    """Use an explicitly configured Tesseract executable when supplied."""
    configured_path = os.getenv("TESSERACT_CMD")
    if configured_path and Path(configured_path).is_file():
        pytesseract.pytesseract.tesseract_cmd = configured_path
        return

    # Common Windows installation location; otherwise use Tesseract from PATH.
    if os.name == "nt":
        default_path = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
        if default_path.is_file():
            pytesseract.pytesseract.tesseract_cmd = str(default_path)


def extract_pdf_text(file_path: str) -> dict:
    """
    Extract selectable text from each PDF page and use OCR for scanned pages.

    Returns page-level text and the method used for each page so downstream
    analysis can distinguish native PDF text from OCR output.
    """
    try:
        pages = []
        full_text = []

        with fitz.open(file_path) as document:
            for page_number, page in enumerate(document, start=1):
                text = page.get_text("text").strip()
                method = "pdf_text"

                if not text:
                    pixmap = page.get_pixmap(
                        matrix=fitz.Matrix(2, 2),
                        colorspace=fitz.csRGB,
                        alpha=False,
                    )
                    image = Image.frombytes(
                        "RGB",
                        (pixmap.width, pixmap.height),
                        pixmap.samples,
                    )
                    _configure_tesseract()
                    text = pytesseract.image_to_string(image).strip()
                    method = "ocr"

                pages.append(
                    {
                        "page": page_number,
                        "text": text,
                        "method": method,
                    }
                )
                if text:
                    full_text.append(text)

        return {
            "success": True,
            "method": "pdf_text_or_ocr",
            "page_count": len(pages),
            "text": "\n".join(full_text),
            "pages": pages,
            "error": None,
        }
    except Exception as error:
        return {
            "success": False,
            "method": "pdf_text_or_ocr",
            "page_count": 0,
            "text": "",
            "pages": [],
            "error": str(error),
        }


def extract_image_text(file_path: str) -> dict:
    """Extract text from a PNG/JPG/JPEG image using Tesseract OCR."""
    try:
        _configure_tesseract()
        with Image.open(file_path) as source_image:
            image = source_image.convert("RGB")
            text = pytesseract.image_to_string(image).strip()

        return {
            "success": True,
            "method": "ocr",
            "page_count": 1,
            "text": text,
            "pages": [{"page": 1, "text": text, "method": "ocr"}],
            "error": None,
        }
    except Exception as error:
        return {
            "success": False,
            "method": "ocr",
            "page_count": 0,
            "text": "",
            "pages": [],
            "error": str(error),
        }


def extract_text(file_path: str) -> dict:
    """Choose PDF text/OCR or image OCR from the input file extension."""
    extension = Path(file_path).suffix.lower()

    if extension == ".pdf":
        return extract_pdf_text(file_path)
    if extension in {".png", ".jpg", ".jpeg"}:
        return extract_image_text(file_path)

    return {
        "success": False,
        "method": None,
        "page_count": 0,
        "text": "",
        "pages": [],
        "error": "Unsupported file type.",
    }
