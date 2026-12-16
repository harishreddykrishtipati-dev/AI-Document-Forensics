# VERIDOC Data Lifecycle and Privacy

This document describes the current local application's data handling. Review it before using VERIDOC with sensitive documents.

## Processing flow

1. A user selects a PDF or supported raster image in the Streamlit dashboard.
2. The dashboard writes the upload to a temporary file because the analysis pipeline works with file paths.
3. The pipeline extracts text or invokes OCR, inspects metadata and visual properties, calculates a SHA-256 fingerprint, and builds structured findings.
4. The dashboard removes the temporary upload after the analysis attempt, including error paths.
5. A successful structured result is saved to the local SQLite case-history database.
6. A user may reopen or delete saved cases and download a PDF summary.

## What is stored locally

The default database is `data/veridoc_cases.sqlite3`; `VERIDOC_DB_PATH` can override the location. Stored analysis results may include extracted text, candidate field values, metadata, findings, and ELA preview data. The original uploaded file bytes are not stored in the case database.

The database is local to the machine. It is not an encrypted cloud vault, and the application does not provide multi-user access controls. Restrict operating-system access to the database and its backups.

## PDF reports

Reports omit full extracted text and original file bytes. They can still contain filenames, fingerprints, evidence descriptions, and document-derived finding details. Save and share reports only with people authorized to see the underlying document.

## Optional hosted AI review

When configured, the AI stage sends minimized evidence summaries to the Google GenAI service. It does not send the original document, extracted text, extracted field values, file paths, or raw ELA previews. Do not enable hosted AI review unless this data flow is acceptable for your environment and applicable policy.

Without an API key, AI review is skipped and deterministic analysis continues.

## Safe handling checklist

- Use synthetic or properly authorized documents for testing.
- Keep `.env`, local databases, uploaded samples, and generated reports out of Git.
- Store database backups and exported reports in access-controlled locations.
- Delete saved cases when they are no longer needed.
- Review third-party service and organizational requirements before enabling hosted AI review.

This documentation describes application behavior, not legal or regulatory compliance certification.
