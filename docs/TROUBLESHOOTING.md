# VERIDOC Troubleshooting

Use the same terminal and Python environment to install dependencies and launch the dashboard.

## Python environment

**Symptom:** `ModuleNotFoundError` when starting the app or tests.

**Try:**
```bash
python -m pip install -r requirements-dev.txt
python -m pip show streamlit
``

On Windows PowerShell, activate the virtual environment first:
```powershell
.\.venv\Scripts\Activate.ps1
``

If activation is blocked by local PowerShell policy, use the Python executable inside `.venv` directly or follow your organization's approved execution-policy guidance.

## Tesseract OCR

**Symptom:** OCR reports that Tesseract cannot be found, or scanned documents return no recognized text.

**Try:**
```bash
tesseract --version
``

If the command is not found, install Tesseract and add its installation directory to PATH. Alternatively, set `TESSERACT_CMD` to the full executable path in the environment used to launch Streamlit. Restart the terminal after changing PATH.

Selectable-text PDFs may work without OCR. Scanned PDFs and raster images depend on Tesseract and its installed language data.

## Dashboard does not start

- Confirm the virtual environment is active.
- Reinstall the pinned application dependencies with `python -m pip install -r requirements-dev.txt`.
- Check the terminal output for the first traceback rather than only the final error line.
- If the default port is occupied, use Streamlit's supported `--server.port` option with an available local port.

## AI review is skipped

AI review is optional. Confirm `GEMINI_API_KEY` is set in the environment or local `.env` file and that the configured model is available to the API account. Do not paste API keys into issues or logs. The deterministic pipeline should continue when AI review is unavailable.

## Case history cannot be written

The default database path is `data/veridoc_cases.sqlite3`. Confirm the parent directory is writable. If needed, set `VERIDOC_DB_PATH` to a writable absolute path and restart the app. Treat the database as sensitive because it can contain extracted document information.

## Tests fail

Run:
```bash
python -m pytest -q
``

Use the first failing test and its traceback to identify the relevant component. The test suite uses synthetic fixtures; OCR integration against real scanned documents still requires a working Tesseract installation.

When reporting a bug, include the operating system, Python version, command used, sanitized traceback, and a minimal synthetic reproduction. Never attach private source documents.
