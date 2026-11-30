from pathlib import Path

SUPPORTED_EXTENSIONS = frozenset({".pdf", ".png", ".jpg", ".jpeg"})


def validate_document(file_path: str) -> dict:
    """Validate that *file_path* points to an existing supported document."""
    path = Path(file_path)

    if not path.exists():
        return {
            "valid": False,
            "filename": path.name,
            "file_type": None,
            "error": "File does not exist.",
        }

    if not path.is_file():
        return {
            "valid": False,
            "filename": path.name,
            "file_type": None,
            "error": "Path does not refer to a file.",
        }

    extension = path.suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        return {
            "valid": False,
            "filename": path.name,
            "file_type": extension or None,
            "error": "Unsupported file type.",
        }

    return {
        "valid": True,
        "filename": path.name,
        "file_type": extension.removeprefix("."),
        "error": None,
    }
