# Testing VERIDOC

The repository uses pytest for automated checks. Tests use temporary files and synthetic PDFs/images; no private document samples are required. GitHub Actions runs the suite on pushes and pull requests targeting `main`, using Python 3.10 and 3.12.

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
python -m pytest -q tests/test_extraction.py
python -m pytest -q tests/test_extraction.py
```

The tests cover supported and unsupported input paths, field extraction, conflicting and missing values, pipeline stage handling (including unexpected forensic orchestration failures), SHA-256 fingerprints and chunk-size validation, PDF and image metadata, PDF text-span formatting summaries, embedded image placement (including repeated placements of one image object), OCR preprocessing, and isolated failure handling across forensic stages.

The extraction tests mock Tesseract so OCR preprocessing and dispatch behavior can be checked without installing the OCR engine. OCR integration on real documents still depends on a working Tesseract installation. Preprocessing converts OCR inputs to grayscale, expands contrast, and composites transparent pixels over white; the source file is not modified. The formatting and visual tests exercise the migrated analysis modules with synthetic PDF content, not real user documents. The visual module currently reports image placements and basic image properties; it does not perform Error Level Analysis (ELA).
