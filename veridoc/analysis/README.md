# Forensic analysis modules

This package currently provides four complementary observations:

- `fingerprint.py`: streaming SHA-256 digest of the exact source bytes.
- `metadata.py`: available PDF metadata and selected non-location image EXIF fields.
- `formatting.py`: PDF text-span font and size summaries, with cautious uncommon-style review cues.
- `visual.py`: embedded PDF image placements or basic properties of a source raster image.

`forensics.py` runs these independently and preserves per-module status.
- `evidence.py`: combines content-consistency findings and uncommon-style review cues into a deterministic evidence register, while keeping unavailable analysis stages separate.

The document pipeline exposes this register at `result["evidence"]`. Missing metadata and image placements are contextual observations, not automatic findings. These checks do not prove tampering. The visual module does not yet implement Error Level Analysis (ELA), and formatting cues require human review in document context.
