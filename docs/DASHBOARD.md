# VERIDOC Dashboard

## Requirements

- Python packages from `requirements.txt` (Streamlit is included).
- Tesseract OCR installed separately and available on PATH for scanned PDFs and raster images.
- Optional: a Google AI Studio API key for hosted Gemma review.

## Start locally

From the repository root:

```bash
python -m venv .venv
# Activate the environment for your operating system
python -m pip install -r requirements-dev.txt
streamlit run app.py
```

For Windows, install Tesseract and add its executable to PATH. If it is installed elsewhere, set `TESSERACT_CMD` in your local environment.

To enable AI review, copy `.env.example` to `.env` and set `GEMINI_API_KEY`. The key is optional; the rest of the pipeline works when it is absent. Keep `.env` private and never commit it.

## Use the dashboard

1. Choose a PDF, PNG, JPG, or JPEG file.
2. Select **Run forensic analysis**.
3. Review the screening score and coverage confidence in Overview.
4. Expand each item in the Evidence register and inspect the source and explanation.
5. Review ELA previews in Visual analysis. Differences are not proof of manipulation.
6. Inspect detected fields and extracted text in Extracted content.
7. Review the SHA-256 fingerprint, metadata, formatting, and consistency output in Technical details.

## Local case history

A successful analysis is automatically saved. Use **Previous analyses** in the sidebar to reopen a result or **Delete saved case** to remove it from the local database. The default database is created automatically at `data/veridoc_cases.sqlite3`. You can override its location with the `VERIDOC_DB_PATH` environment variable. Back up the database only to a private location; it may contain extracted personal information from documents.

## Local case history

A successful analysis is automatically saved. Use **Previous analyses** in the sidebar to reopen a result or **Delete saved case** to remove it from the local database. The default database is created automatically at `data/veridoc_cases.sqlite3`. You can override its location with the `VERIDOC_DB_PATH` environment variable. Back up the database only to a private location; it may contain extracted personal information from documents.

## Current limitations

- One document is analyzed per run.
- The uploaded file is written to a temporary file because the current pipeline accepts file paths; the dashboard deletes it after processing, including when an error occurs.
- Successful analysis results are saved to `data/veridoc_cases.sqlite3` by default. Set `VERIDOC_DB_PATH` to choose another local database path.
- The sidebar lists the 100 most recent cases and supports reopening or deleting a case.
- The database contains structured analysis JSON, including extracted text, ELA previews, and findings. Treat it as sensitive local data; the directory is ignored by Git. Original uploaded file bytes are not stored.
- Case history is local to the machine, not a multi-user or cloud database.
- Downloadable PDF report generation is not implemented yet.
- OCR quality depends on the source scan and a working Tesseract installation.
- AI review is optional and sends only minimized evidence summaries to the configured Google GenAI model, not the uploaded document or extracted text.
- The score is a heuristic for triage, not a calibrated probability or authenticity verdict.
