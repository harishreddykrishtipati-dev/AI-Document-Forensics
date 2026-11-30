# Local Setup

These instructions describe the integrated VERIDOC application. The personal portfolio repository is still being populated, so the Streamlit command becomes usable once the application entry point and its supporting modules have been migrated.

## Requirements

- Python 3.9 or later
- pip
- Tesseract OCR installed separately and available on PATH
- A supported operating system (Windows, macOS, or Linux)

## 1. Clone the repository

```bash
git clone https://github.com/harishreddykrishtipati-dev/AI-Document-Forensics.git
cd AI-Document-Forensics
```

## 2. Create a virtual environment

### Windows (PowerShell)

```powershell
py -m venv .venv
.venv\\Scripts\\Activate.ps1
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 4. Install Tesseract OCR

Install the Tesseract OCR application using the instructions for your operating system. On macOS with Homebrew:

```bash
brew install tesseract
```

On Windows, install Tesseract and add its installation directory to PATH. Confirm that the command is available:

```bash
tesseract --version
```

## 5. Configure optional AI access

The AI reasoning integration can read a key from `GEMINI_API_KEY` or `GEMMA_API_KEY`. Put the value in your local shell environment or an untracked `.env` file. Never commit real credentials.

Example `.env`:

```env
GEMINI_API_KEY=replace_with_your_local_key
```

## 6. Launch the application

When the integrated application files have been migrated, start it with:

```bash
streamlit run app.py
```

Then open the local URL printed by Streamlit, typically `http://localhost:8501`.

## Troubleshooting

- **Tesseract not found:** verify `tesseract --version` works in the same terminal used to start Python.
- **OCR returns no text:** check image quality, page orientation, and that the Tesseract language data is installed.
- **Missing Python module:** activate the project virtual environment and reinstall `requirements.txt`.
- **AI integration unavailable:** verify the local API key and network access. Keep in mind that an API-backed result is optional and should not prevent review of local evidence.
