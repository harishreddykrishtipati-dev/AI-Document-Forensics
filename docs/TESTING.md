# Testing VERIDOC

The repository uses pytest for automated checks. Tests use temporary files and synthetic PDFs/images; no private document samples are required.

## Install development dependencies

```bash
pip install -r requirements-dev.txt
```

## Run the full test suite

```bash
python -m pytest -q
```

## Run a specific test module

```bash
python -m pytest -q tests/test_ingestion.py
python -m pytest -q tests/test_fields_consistency.py
python -m pytest -q tests/test_document_pipeline.py
python -m pytest -q tests/test_forensics.py
```

The tests cover supported and unsupported input paths, field extraction, conflicting and missing values, pipeline stage handling, SHA-256 fingerprints, PDF and image metadata, PDF text-span formatting summaries, embedded image placement, and isolated failure handling across forensic stages.

The OCR integration still depends on a working Tesseract installation. The formatting and visual tests exercise the migrated analysis modules with synthetic PDF content, not real user documents. The visual module currently reports image placements and basic image properties; it does not perform Error Level Analysis (ELA).
