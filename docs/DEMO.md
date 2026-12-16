# VERIDOC Demo Walkthrough

This walkthrough is designed for a short project demonstration using a synthetic or explicitly authorized document.

## Before the demo

1. Install the application dependencies using the instructions in [SETUP.md](SETUP.md).
2. Install Tesseract if you plan to demonstrate OCR on a scanned sample.
3. Run `python -m pytest -q` to confirm the automated suite passes in the demo environment.
4. Start the app with `streamlit run app.py`.
5. Prepare a synthetic PDF containing fictional names, dates, and identifiers. Do not use a real identity document or confidential invoice.

## Suggested 4–6 minute flow

### 1. Explain the problem

Manual document review can require checking content, formatting, metadata, embedded images, and file integrity separately. VERIDOC combines these observations into a structured screening workflow.

### 2. Upload and analyze

Upload the synthetic PDF and start forensic analysis. Explain that selectable text is extracted directly and OCR is available for scanned content when Tesseract is installed.

### 3. Review the evidence

Show the extracted candidate fields, consistency observations, metadata, formatting cues, embedded-image details, and SHA-256 fingerprint. Explain that each stage can be unavailable independently.

### 4. Explain the risk summary

Describe the severity-weighted score as a deterministic triage heuristic. Point out that analysis coverage is shown separately and that the score is not a probability or authenticity verdict.

### 5. Show optional AI review

If a valid API key is configured and the environment permits external processing, show the optional AI explanation. Clarify that only minimized evidence summaries are sent—not the original document or extracted text. Otherwise, explain that the AI stage skips cleanly.

### 6. Save and export

Reopen the saved case from local history and download the PDF report. Point out that the report omits full extracted text and original file bytes, while evidence details may still contain document-derived information.

## Demo safety

- Use fictional names and identifiers.
- Do not show API keys, environment files, or local database contents.
- Do not claim that an anomaly proves forgery.
- Do not claim that a clean result proves authenticity.
- If OCR or AI is unavailable, explain the optional dependency instead of improvising a result.
