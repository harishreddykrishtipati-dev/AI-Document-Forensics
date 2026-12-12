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
python -m pytest -q tests/test_ela.py
python -m pytest -q tests/test_evidence.py
python -m pytest -q tests/test_risk.py
python -m pytest -q tests/test_ai_reasoning.py
python -m pytest -q tests/test_extraction.py
```

The tests cover supported and unsupported input paths, field extraction, conflicting and missing values, pipeline stage handling, SHA-256 fingerprints, metadata and formatting analysis, embedded image placements, ELA recompression metrics and heatmap previews, palette transparency handling, evidence aggregation, risk-score weights and coverage confidence, optional AI reasoning, and privacy-safe AI request payloads.

The extraction tests mock Tesseract so OCR preprocessing and dispatch behavior can be checked without installing the OCR engine. OCR integration on real documents still depends on a working Tesseract installation. Preprocessing converts OCR inputs to grayscale, expands contrast, and composites transparent pixels over white; the source file is not modified. The formatting, visual, and ELA tests use synthetic PDF and raster fixtures, not private user documents. ELA previews are bounded to 512 pixels per side; PDF ELA previews are generated for at most 20 embedded image resources, with analysis capped at 200 resources.

## Dashboard checks

The dashboard helper tests validate supported upload suffixes, safe rejection of unsupported file types, file-size formatting, and strict decoding of PNG ELA data URIs. The Streamlit interface itself is launched manually with `streamlit run app.py`; it uses the same `process_document` pipeline covered by the automated integration tests.

The end-to-end workflow test creates a synthetic selectable-text PDF and exercises the production pipeline, saves the successful result to a temporary SQLite database, lists and reopens the case, generates a PDF report from the reopened result, verifies the original PDF bytes are not stored in the database, and deletes the case. This checks the complete service workflow without requiring a browser session or a Tesseract installation.
