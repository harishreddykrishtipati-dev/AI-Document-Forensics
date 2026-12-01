"""Cryptographic document fingerprinting."""

import hashlib
from pathlib import Path


def generate_sha256(file_path: str, chunk_size: int = 1024 * 1024) -> str:
    """Return a SHA-256 digest, reading the file incrementally.

    Streaming avoids loading potentially large documents into memory. The
    digest identifies the exact bytes supplied; it does not establish when,
    by whom, or how a document was created.
    """
    if not isinstance(chunk_size, int) or isinstance(chunk_size, bool) or chunk_size <= 0:
        raise ValueError("chunk_size must be a positive integer")

    path = Path(file_path)
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()
