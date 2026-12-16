# VERIDOC Validation Matrix

This matrix summarizes the automated checks documented in the repository. It is a guide to the intended coverage, not a claim that every possible real-world document has been validated.

| Capability | Validation approach | Important boundary |
| --- | --- | --- |
| Input ingestion | Supported and unsupported file-path and suffix cases | Does not establish that a document is genuine |
| Text extraction | Synthetic PDF fixtures and mocked OCR dispatch | Real OCR quality depends on Tesseract and source quality |
| Field extraction | Synthetic text and field-pattern cases | Extracted values are candidates, not verified identity claims |
| Consistency checks | Conflicting and missing synthetic field values | A conflict can have a legitimate explanation |
| Forensic stages | Synthetic PDF and image fixtures; stage-failure handling | Analyzer output is observational |
| Metadata | Synthetic file metadata and selected EXIF properties | Metadata can be absent or rewritten |
| Formatting | Synthetic PDF text-span style observations | Uncommon styles are review cues |
| Visual inspection | Embedded-image placement fixtures | Placement does not prove alteration |
| ELA | Synthetic raster and embedded PDF image resources | Recompression differences are not proof of manipulation |
| Evidence aggregation | Finding aggregation and unavailable-stage cases | Evidence quality depends on available source signals |
| Risk assessment | Severity weights, score cap, levels, and coverage confidence | Score is a heuristic, not a probability |
| Optional AI review | Skipped path and minimized request-payload checks | AI explanation can be wrong and is not an authenticity decision |
| Local case history | Temporary SQLite save, list, reopen, and delete workflow | Database is local and may contain sensitive analysis output |
| PDF report | Report generation and privacy-boundary assertions | Finding details can still contain document-derived values |
| Dashboard startup | Streamlit AppTest smoke test | Does not replace a manual browser check on the deployment machine |

## Run the suite

```bash
python -m pytest -q
```

GitHub Actions runs the automated suite on Python 3.10 and 3.12. The test suite uses synthetic inputs and temporary storage; OCR integration with real scanned documents remains dependent on a working local Tesseract installation.
