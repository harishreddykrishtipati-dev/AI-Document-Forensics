from veridoc.ingestion import validate_document


def test_rejects_missing_path(tmp_path):
    result = validate_document(str(tmp_path / "missing.pdf"))
    assert result["valid"] is False
    assert result["error"] == "File does not exist."


def test_rejects_unsupported_extension(tmp_path):
    file_path = tmp_path / "notes.txt"
    file_path.write_text("not a supported document", encoding="utf-8")
    result = validate_document(str(file_path))
    assert result["valid"] is False
    assert result["file_type"] == ".txt"


def test_rejects_directory(tmp_path):
    result = validate_document(str(tmp_path))
    assert result["valid"] is False
    assert result["error"] == "Path does not refer to a file."


def test_accepts_supported_extensions_case_insensitively(tmp_path):
    file_path = tmp_path / "scan.PDF"
    file_path.write_bytes(b"%PDF-placeholder")
    result = validate_document(str(file_path))
    assert result == {
        "valid": True,
        "filename": "scan.PDF",
        "file_type": "pdf",
        "error": None,
    }


def test_accepts_each_supported_image_extension_case_insensitively(tmp_path):
    for filename, expected_type in (
        ("scan.PNG", "png"),
        ("scan.JPG", "jpg"),
        ("scan.JPEG", "jpeg"),
    ):
        file_path = tmp_path / filename
        file_path.write_bytes(b"synthetic image placeholder")

        result = validate_document(str(file_path))

        assert result["valid"] is True
        assert result["file_type"] == expected_type
        assert result["filename"] == filename
