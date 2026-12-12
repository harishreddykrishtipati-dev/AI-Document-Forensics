# Local Setup

VERIDOC is a working Streamlit application with a document-analysis pipeline, local SQLite case history, and downloadable PDF reports.

## Requirements

- Python 3.10 or later
- pip
- Tesseract OCR installed separately and available on PATH (required for scanned PDFs and raster-image OCR; selectable-text PDFs do not need OCR)
- Windows, macOS, or Linux

## 1. Clone the repository

```bash
git clone https://github.com/harishreddykrishtipati-dev/AI-Document-Forensics.git
cd AI-Document-Forensics
```

## 2. Create and activate a virtual environment

**Windows (PowerShell):**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## 3. Install dependencies

Install the application and test dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

## 4. Install Tesseract OCR

Install the Tesseract OCR application for your operating system and make sure its executable is on PATH.

On macOS with Homebrew:

```bash
brew install tesseract
```

On Windows, install Tesseract and add its installation directory to PATH. Verify the installation:

```bash
tesseract --version
```

If Tesseract is installed in a non-standard location, set `TESSERACT_CMD` to its executable path in your local environment.

## 5. Configure optional AI review

Gemma-compatible review is optional. Set `GEMINI_API_KEY` in your local environment or copy `.env.example` to `.env` and add your key:

```env
GEMINI_API_KEY=your_local_api_key
```

Never commit `.env` or expose API credentials. The local analysis workflow remains available without an AI key.

## 6. Run the automated tests

```bash
python -m pytest -q
```

The suite uses synthetic documents and temporary databases. GitHub Actions also runs it on Python 3.10 and 3.12.

## 7. Launch VERIDOC

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit, usually `http://localhost:8501`.

## Data and privacy notes

- Uploaded files are written to a temporary file for processing and removed after the analysis attempt.
- Successful analysis results are stored locally in SQLite at `data/veridoc_cases.sqlite3` by default. Override this with `VERIDOC_DB_PATH`.
- The database can contain extracted text, metadata, findings, and ELA preview data. Treat it as sensitive and keep it out of public commits.
- PDF reports omit the full extracted text and original upload bytes, but finding details may contain document-derived values. Protect exported reports.
- The optional AI review sends minimized evidence summaries to the configured Google GenAI model; it does not send the uploaded document or extracted text.

## Troubleshooting

- **Tesseract not found:** check `tesseract --version` in the same terminal used to launch Streamlit.
- **OCR returns little or no text:** check image quality, page orientation, and installed language data.
- **Missing Python package:** activate the project virtual environment and reinstall `requirements-dev.txt`.
- **AI review skipped:** this is expected without a valid local API key; AI review is optional.
- **Case history unavailable:** check that the configured database directory is writable.
