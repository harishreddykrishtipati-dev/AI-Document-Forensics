"""Tests for safe dashboard presentation helpers."""

import base64

import pytest

from veridoc.dashboard_utils import decode_png_data_uri, format_file_size, safe_upload_suffix


@pytest.mark.parametrize(
    ("filename", "expected"),
    [("scan.PDF", ".pdf"), ("photo.PNG", ".png"), ("image.jpeg", ".jpeg"), ("image.jpg", ".jpg")],
)
def test_safe_upload_suffix_accepts_supported_extensions(filename, expected):
    assert safe_upload_suffix(filename) == expected


@pytest.mark.parametrize("filename", ["report.exe", "no-extension", "", "../file.svg"])
def test_safe_upload_suffix_rejects_unsupported_names(filename):
    with pytest.raises(ValueError, match="Unsupported|non-empty"):
        safe_upload_suffix(filename)


@pytest.mark.parametrize(
    ("size", "expected"),
    [(0, "0 B"), (1023, "1023 B"), (1024, "1.0 KB"), (1536, "1.5 KB"), (1048576, "1.0 MB")],
)
def test_format_file_size(size, expected):
    assert format_file_size(size) == expected


@pytest.mark.parametrize("size", [-1, 1.5, True, "10"])
def test_format_file_size_rejects_invalid_values(size):
    with pytest.raises(ValueError):
        format_file_size(size)


def test_decode_png_data_uri_returns_decoded_bytes():
    payload = b"synthetic-png-content"
    uri = "data:image/png;base64," + base64.b64encode(payload).decode("ascii")
    assert decode_png_data_uri(uri) == payload


@pytest.mark.parametrize(
    "value",
    [None, "", "data:image/jpeg;base64,AAAA", "data:image/png;base64,not-base64!"],
)
def test_decode_png_data_uri_rejects_invalid_or_unexpected_data(value):
    assert decode_png_data_uri(value) is None
