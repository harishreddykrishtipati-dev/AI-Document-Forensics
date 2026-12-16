# VERIDOC FAQ

## Does VERIDOC tell me whether a document is real or fake?

No. It surfaces observations that may warrant closer inspection. An anomaly is not proof of tampering, and no detected anomaly is not proof of authenticity.

## What file types can I analyze?

The dashboard accepts PDF, PNG, JPG, and JPEG files.

## Do I need Tesseract?

Tesseract is needed for OCR on scanned PDFs and raster images. Selectable-text PDFs can be processed without OCR. Install Tesseract separately and ensure it is available on PATH, or configure `TESSERACT_CMD`.

## Is the AI API key required?

No. Gemma-compatible AI review is optional. Without a key, the AI stage is skipped and the deterministic analysis and risk assessment continue.

## Does the AI receive my document?

The optional AI request contains minimized evidence summaries. It does not include the original uploaded document, extracted text, extracted field values, file paths, or raw ELA previews. Enabling hosted AI review still sends that summary to the configured Google GenAI service.

## Where are analysis results saved?

Successful analysis results are stored in a local SQLite database at `data/veridoc_cases.sqlite3` by default. Set `VERIDOC_DB_PATH` to use another location. The database can contain extracted text and other document-derived analysis data.

## Are original uploads saved in the database?

No. The dashboard uses a temporary file for processing and removes it after the analysis attempt. Original upload bytes are not stored in the case-history database.

## What does the risk score mean?

It is a deterministic, severity-weighted screening heuristic capped at 100. It is not a calibrated probability of fraud. Analysis coverage is reported separately.

## Does ELA prove an image was edited?

No. ELA measures differences after recompression. Image format, quality, export history, and normal editing can all affect the result.

## Are PDF reports safe to share publicly?

Not by default. Reports omit full extracted text and original file bytes, but can include filenames, fingerprints, evidence descriptions, and document-derived finding details. Share them only with authorized recipients.

## How do I run the tests?

Install development dependencies and run `python -m pytest -q` from the repository root.
