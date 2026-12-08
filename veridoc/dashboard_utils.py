"""Small, side-effect-free helpers used by the Streamlit dashboard."""

import base64
import binascii
from pathlib import Path


_SUPPORTED_SUFFIXES = {".pdf", ".png", ".jpg", ".jpeg"}


def safe_upload_suffix(filename: str) -> str:
    """Return a supported lowercase suffix, rejecting unknown file extensions."""
    if not isinstance(filename, str) or not filename.strip():
        raise ValueError("filename must be a non-empty string")
    suffix = Path(filename).suffix.lower()
    if suffix not in _SUPPORTED_SUFFIXES:
        raise ValueError("Unsupported file type.")
    return suffix


def format_file_size(size_bytes: int) -> str:
    """Format a non-negative byte count for a compact UI label."""
    if isinstance(size_bytes, bool) or not isinstance(size_bytes, int) or size_bytes < 0:
        raise ValueError("size_bytes must be a non-negative integer")
    if size_bytes < 1024:
        return f"{size_bytes} B"
    if size_bytes < 1024 ** 2:
        return f"{size_bytes / 1024:.1f} KB"
    return f"{size_bytes / (1024 ** 2):.1f} MB"


def decode_png_data_uri(value: str | None) -> bytes | None:
    """Decode a PNG data URI from the ELA analyzer without accepting other media."""
    if not isinstance(value, str) or not value.startswith("data:image/png;base64,"):
        return None
    encoded = value.partition(",")[2]
    try:
        return base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError):
        return None
