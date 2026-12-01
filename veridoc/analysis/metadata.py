"""Extract available document metadata without modifying the source file."""

from pathlib import Path

import fitz
from PIL import ExifTags, Image

_PDF_FIELDS = (
    "title", "author", "subject", "keywords", "creator", "producer",
    "creationDate", "modDate",
)
_IMAGE_EXIF_FIELDS = {
    "DateTime": "datetime",
    "DateTimeOriginal": "datetime_original",
    "Make": "camera_make",
    "Model": "camera_model",
    "Software": "software",
    "Artist": "artist",
    "ImageDescription": "description",
}
_EXIF_NAMES = {value: key for key, value in ExifTags.TAGS.items()}


def extract_metadata(file_path: str) -> dict:
    """Return metadata observations for a PDF or raster image.

    Missing metadata is reported as an observation, not as evidence of
    tampering. GPS EXIF fields are intentionally not collected.
    """
    path = Path(file_path)
    extension = path.suffix.lower()

    try:
        if extension == ".pdf":
            with fitz.open(path) as document:
                raw = document.metadata or {}
                metadata = {key: raw.get(key) for key in _PDF_FIELDS}
                metadata = {
                    key: value for key, value in metadata.items()
                    if value not in (None, "")
                }
                return {
                    "status": "complete",
                    "kind": "pdf",
                    "metadata": metadata,
                    "page_count": document.page_count,
                    "has_metadata": bool(metadata),
                    "error": None,
                }

        if extension in {".png", ".jpg", ".jpeg"}:
            with Image.open(path) as image:
                exif = image.getexif()
                metadata = {}
                for tag_id, value in exif.items():
                    name = _EXIF_NAMES.get(tag_id)
                    normalized = _IMAGE_EXIF_FIELDS.get(name)
                    if normalized and value not in (None, ""):
                        metadata[normalized] = str(value)
                return {
                    "status": "complete",
                    "kind": "image",
                    "metadata": metadata,
                    "image_format": image.format,
                    "width": image.width,
                    "height": image.height,
                    "has_metadata": bool(metadata),
                    "error": None,
                }

        return {
            "status": "not_applicable", "kind": None, "metadata": {},
            "has_metadata": False, "error": "Unsupported file type.",
        }
    except Exception as error:
        return {
            "status": "error", "kind": "pdf" if extension == ".pdf" else "image",
            "metadata": {}, "has_metadata": False, "error": str(error),
        }
