# VERIDOC — AI-Powered Document Forensics

<p align="center">
  <strong>Evidence-led document screening for PDFs and images</strong><br/>
  Inspect content, typography, metadata, visual signals, and file fingerprints in one forensic workflow.
</p>

VERIDOC is an AI-assisted document-forensics application designed to help reviewers identify **indicators that may warrant closer inspection** in digital documents such as certificates, invoices, identity documents, and official records. The repository contains the integrated `veridoc/` analysis package, Streamlit dashboard, local case history, PDF report export, automated tests, and setup documentation.

> **Forensic limitation:** VERIDOC is a screening and triage aid. An anomaly is not proof of tampering, and the absence of an anomaly is not proof of authenticity. Findings should be reviewed in context.

## Current capabilities

| Area | Available in the personal repository |
| --- | --- |
| Content | PDF text extraction, OCR fallback, candidate field extraction, and consistency checks |
| Formatting | PDF text-span font and font-size summaries, with cautious uncommon-style review cues |
| Metadata | Available PDF properties and selected image EXIF fields (GPS fields are not collected) |
| Visual | Embedded PDF image placements, source-image properties, ELA metrics, and compact heatmap previews |
| Integrity | Streaming SHA-256 fingerprint of the exact input file bytes |
| Evidence | Aggregated findings with source references and unavailable-stage reporting |
| Risk | Explainable severity-weighted screening score (0–100), with analysis coverage confidence |
| AI review | Optional Gemma-compatible interpretation through Google GenAI; skipped cleanly without an API key |
| Orchestration | One pipeline returns content, forensic observations, evidence, risk assessment, and optional AI review |

ELA is implemented as a review-only recompression analysis for raster images and embedded PDF image resources. Risk scoring is a documented heuristic, not a probability; AI review is optional and does not make authenticity verdicts. The Streamlit dashboard supports interactive document upload, result review, local SQLite case history, and downloadable PDF forensic reports. Reports summarize screening results and evidence without embedding extracted document text. Original uploads are temporary; structured analysis results are stored locally. The implementation does not calculate MD5 fingerprints. See [ELA, AI review, and risk scoring](docs/AI_AND_RISK.md) for setup, scoring weights, privacy boundaries, and interpretation limits.

## Why this project exists

A digital document can be edited without making the change immediately obvious. Manual review often means comparing names, dates, identifiers, typefaces, page layout, images, and file metadata one by one. That work can be slow and inconsistent, especially when many documents need an initial review.

VERIDOC brings several complementary checks into one workflow. Instead of returning a simplistic “real” or “fake” label, it records observations and gives reviewers a structured starting point for further investigation.

## Current analysis workflow

```mermaid
flowchart TD
    A[PDF or image input] --> B[Document ingestion]
    B --> C[Text extraction and OCR]
    C --> D[Field extraction and consistency]
    B --> E[Formatting analysis]
    B --> F[Metadata inspection]
    B --> G[Visual inspection]
    B --> H[SHA-256 fingerprint]
    B --> K[ELA image analysis]
    D --> J[Evidence aggregation]
    E --> J
    F --> J
    G --> J
    H --> J
    K --> J
    J --> L[Explainable risk score]
    L --> M[Optional Gemma review]
    M --> I[Structured analysis result]
```

## Module details

### Document ingestion and text intelligence
- Accept PDF, PNG, JPG, and JPEG inputs.
- Extract selectable PDF text with PyMuPDF.
- Use Tesseract OCR as a fallback for scanned or image-based pages.
- Normalize OCR inputs to grayscale with contrast expansion; transparent image pixels are composited over white before recognition.
- Identify candidate fields such as names, certificate identifiers, issuers, courses, and dates.
- Check for conflicting repeated values and missing expected fields.

### Formatting, metadata, visual, and integrity inspection
- Summarize PDF text-span font and size patterns; uncommon styles are surfaced as review cues, not verdicts.
- Read available PDF metadata and selected image EXIF properties.
- Inspect embedded PDF image placements and basic source-image properties.
- Run JPEG recompression analysis on raster images and embedded PDF image resources; return bounded PNG heatmap previews and review metrics.
- Calculate a streaming SHA-256 fingerprint for the exact file bytes.
- Keep each forensic stage independent so one failed check does not discard the other observations.
- Aggregate content conflicts and formatting review cues into a deterministic evidence register.
- Calculate an explainable severity-weighted screening score, with missing analysis coverage reported separately.
- Optionally ask a configured Gemma-compatible model to explain minimized evidence summaries; original documents and extracted field values are not sent.

### Dashboard
A Streamlit interface is available in `app.py`. It accepts PDF, PNG, JPG, and JPEG files, runs the existing analysis pipeline, and presents risk, evidence, ELA, extracted content, and technical details in separate views. Original uploads are removed after processing. Successful analysis results are saved to a local SQLite database and can be reopened or deleted from the sidebar. Completed analyses can be exported as PDF forensic reports with document identity, screening assessment, evidence register, embedded-image placement summaries, and (when available) up to four ELA heatmaps with recompression metrics. Reports intentionally omit extracted document text and original file bytes. See [Dashboard setup and usage](docs/DASHBOARD.md) and [PDF report details](docs/REPORTS.md).

### Project status
The integrated application workflow is covered by automated tests, including document ingestion, analysis, local case persistence, reopening, PDF report generation, and case deletion. GitHub Actions validates the test suite on Python 3.10 and 3.12. A manual browser-based smoke test on the target laptop remains a deployment check because it depends on that machine's local Python environment and Tesseract installation.

## Technology stack

| Layer | Technologies |
| --- | --- |
| Application UI | Python, Streamlit |
| PDF processing | PyMuPDF, pdfplumber |
| Image and OCR processing | Pillow, OpenCV, Tesseract, pytesseract |
| Analysis | Python standard library, PyMuPDF, Pillow |
| AI integration | Google GenAI API with a configurable Gemma-compatible model (optional) |
| Reports | ReportLab PDF generation |
| Configuration / utilities | python-dotenv, Requests, standard-library modules |

Exact package constraints are maintained in [requirements.txt](requirements.txt).

## Project structure

The code is organized as one cohesive application rather than separate team-member folders:

```text
.
├── veridoc/
│   ├── __init__.py
│   ├── ingestion.py
│   ├── extraction.py
│   ├── fields.py
│   ├── consistency.py
│   ├── pipeline.py
│   ├── risk.py
│   ├── storage.py
│   ├── report.py
│   ├── dashboard_utils.py
│   ├── ai/
│   │   └── reasoning.py
│   └── analysis/
│       ├── fingerprint.py
│       ├── formatting.py
│       ├── metadata.py
│       ├── visual.py
│       ├── ela.py
│       ├── evidence.py
│       └── forensics.py
├── app.py
├── tests/
├── docs/
├── requirements.txt
├── requirements-dev.txt
├── .gitignore
└── README.md
```

The application entry point is `app.py`; local SQLite persistence and downloadable PDF report generation are implemented.

## Getting started

The application uses Python 3.10+ and the dependencies listed in `requirements.txt`. OCR additionally requires Tesseract to be installed separately.

### 1. Clone the repository

```bash
git clone https://github.com/harishreddykrishtipati-dev/AI-Document-Forensics.git
cd AI-Document-Forensics
```

### 2. Create and activate a virtual environment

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

### 3. Install Python dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
```

### 4. Install Tesseract OCR

Install Tesseract for your operating system and ensure its executable is available on PATH. On Windows, install the Tesseract OCR application and add its installation directory to PATH. Verify it with:

```bash
tesseract --version
```

### 5. Run the tests

```bash
python -m pytest -q
```

### 6. Launch the dashboard

```bash
streamlit run app.py
```

The dashboard opens in your browser. Tesseract must be installed separately for OCR. To enable optional hosted Gemma review, copy `.env.example` to `.env` and set `GEMINI_API_KEY`; never commit `.env` or paste the key into source code. See [Dashboard setup and usage](docs/DASHBOARD.md).

## Team and contributions

VERIDOC originated as a collaborative project by **Team Inception**. This portfolio repository keeps the original contributions visible while consolidating the code into one application.

| Original contributor | Area of contribution |
| --- | --- |
| **Harish** | Document intelligence: ingestion, text extraction, OCR, field parsing, and content consistency |
| **Abhijith** | Forensic analysis: formatting, metadata, visual analysis, and SHA-256 fingerprinting |
| **Rajaneesh** | AI and risk engine: evidence interpretation, Gemma-oriented reasoning, tampering hypotheses, and risk assessment |
| **Vamsi Krishna** | Frontend and system integration: dashboard, module integration, evidence visualization, reports, testing, and demo |

**My assigned focus:** document ingestion, OCR, text extraction, field parsing, and content consistency analysis.

## Original collaborative project and attribution

This work originated in the team's repository:

[**Vamsi0413F/AI-Document-Forensics**](https://github.com/Vamsi0413F/AI-Document-Forensics)

The personal portfolio copy preserves the original team attribution. The original repository includes an MIT license; its copyright and permission notice must accompany copied source files. Third-party dependencies and assets retain their own licensing terms.

## Responsible use and privacy

- Treat every finding as an indicator, not a verdict.
- Review evidence in the context of the document and its source.
- OCR can misread characters; extracted values should be checked against the page.
- Metadata can be absent, rewritten, or legitimately changed by document workflows.
- An uncommon font or image placement can have legitimate reasons and must be reviewed in context.
- Keep API credentials, uploaded personal documents, local databases, and generated reports out of public commits unless they are intentionally sanitized and approved for publication.
- Do not upload confidential or personally identifiable documents to third-party services without authorization.

## Project completion checklist

- [x] Create the personal portfolio repository.
- [x] Record original team roles and source repository.
- [x] Establish one unified `veridoc/` package for the Document Intelligence layer.
- [x] Consolidate SHA-256 fingerprinting, PDF formatting inspection, metadata extraction, and visual inspection.
- [x] Consolidate deterministic evidence aggregation.
- [x] Consolidate AI reasoning and risk assessment.
- [x] Add the first Streamlit dashboard for upload and result review.
- [x] Add local SQLite case history with reopen and delete controls.
- [x] Add downloadable PDF forensic report generation.
- [x] Preserve original license and third-party notices.
- [x] Exclude nested Git metadata, local databases, generated reports, and private samples.
- [x] Add automated end-to-end coverage for analysis, save, reopen, report export, and case deletion.\n- [x] Document local setup, privacy boundaries, and manual launch steps.\n- [ ] Run a manual browser-based smoke test on the target laptop (requires local execution).

---

*Built collaboratively as a document-forensics project; maintained here as a unified portfolio application with original team credit preserved.*

## Project documentation

- [Local setup](docs/SETUP.md) — install dependencies, configure OCR, and launch the dashboard.
- [Dashboard guide](docs/DASHBOARD.md) — upload, analyze, review, and manage local cases.
- [AI review and risk scoring](docs/AI_AND_RISK.md) — understand ELA, scoring weights, coverage, and optional Gemma review.
- [Privacy and data lifecycle](docs/PRIVACY.md) — see what is processed, stored, exported, and sent to optional AI.
- [Threat model](docs/THREAT_MODEL.md) — review trust boundaries and residual risks.
- [PDF reports](docs/REPORTS.md) — report contents, limitations, and privacy notes.
- [Testing guide](docs/TESTING.md) and [validation matrix](docs/VALIDATION_MATRIX.md) — run tests and understand automated coverage.
- [Troubleshooting](docs/TROUBLESHOOTING.md) and [FAQ](docs/FAQ.md) — resolve common local setup and usage issues.
- [Demo walkthrough](docs/DEMO.md) — present the workflow using synthetic documents.
- [Architecture](docs/ARCHITECTURE.md) and [maintenance guide](docs/MAINTENANCE.md) — understand the system and maintain it safely.
- [Contributing](CONTRIBUTING.md), [security policy](SECURITY.md), and [release checklist](docs/RELEASE_CHECKLIST.md) — contribute and prepare changes responsibly.

