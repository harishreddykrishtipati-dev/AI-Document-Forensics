# Testing VERIDOC

The repository uses pytest for automated checks.

## Install development dependencies

```bash
pip install -r requirements-dev.txt
```

## Run the full test suite

```bash
pytest -q
```

## Run a specific test module

```bash
pytest -q tests/test_ingestion.py
pytest -q tests/test_fields_consistency.py
pytest -q tests/test_document_pipeline.py
```

The initial test set covers supported/unsupported input paths, field extraction, conflicting and missing values, and stage-specific pipeline errors. OCR and PDF integration tests require working Tesseract and PyMuPDF installations and will be expanded as the rest of the application is migrated.
