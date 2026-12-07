# Forensic analysis modules

This package provides complementary technical observations:

- `fingerprint.py`: streaming SHA-256 digest of the exact source bytes.
- `metadata.py`: available PDF metadata and selected non-location image EXIF fields.
- `formatting.py`: PDF text-span font and size summaries, with cautious uncommon-style review cues.
- `visual.py`: embedded PDF image placements or basic properties of a source raster image.
- `ela.py`: JPEG recompression error metrics and compact PNG heatmap previews for source raster images and embedded PDF image resources.
- `forensics.py`: runs each analysis stage independently and preserves per-module status.
- `evidence.py`: combines content-consistency findings and uncommon-style review cues into a deterministic evidence register, while keeping unavailable analysis stages separate.

The document pipeline exposes these outputs at `result["forensics"]` and `result["evidence"]`. ELA previews are bounded in size; PDF analysis is capped to protect runtime and response size. ELA metrics are not automatic tampering findings. Missing metadata and image placements are contextual observations, not automatic findings. Every result requires review in document context.
