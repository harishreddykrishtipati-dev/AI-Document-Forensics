# VERIDOC — AI-Powered Document Forensics

<p align="center">
  <strong>Evidence-led document screening for PDFs and images</strong><br/>
  Inspect content, typography, metadata, visual signals, and file fingerprints in one forensic workflow.
</p>

VERIDOC is an AI-assisted document-forensics platform designed to help reviewers identify **indicators that may warrant closer inspection** in digital documents such as certificates, invoices, identity documents, and official records. It combines text extraction and OCR with formatting, metadata, visual, and cryptographic checks, then organizes the observations into an explainable case summary.

> **Forensic limitation:** VERIDOC is a screening and triage aid. An anomaly is not proof of tampering, and the absence of an anomaly is not proof of authenticity. Findings should be reviewed by a qualified person in context.

---

## At a glance

| Area | What VERIDOC examines |
| --- | --- |
| Content | Selectable PDF text, OCR output, extracted fields, and conflicting values |
| Formatting | Fonts, font sizes, layout characteristics, and unusual text spans |
| Metadata | PDF properties, timestamps, creator/producer information, and metadata gaps |
| Visual | Embedded images and image-level signals, including Error Level Analysis (ELA) |
| Integrity | SHA-256 and MD5 file fingerprints |
| Reasoning | Evidence aggregation, possible tampering hypotheses, risk indicators, and review guidance |
| Review | Streamlit dashboard, case history, and exportable reports |

## Why this project exists

A digital document can be edited without making the change immediately obvious. Manual review often means comparing names, dates, identifiers, typefaces, page layout, images, and file metadata one by one. That work can be slow and inconsistent, especially when many documents need an initial review.

VERIDOC brings several complementary checks into one workflow. Instead of returning a simplistic “real” or “fake” label, it records observations, links them to supporting evidence, and gives reviewers a structured starting point for further investigation.

## How the workflow fits together

```mermaid
flowchart TD
    A[PDF or image upload] --> B[Document ingestion]
    B --> C[Text extraction and OCR]
    B --> D[Formatting analysis]
    B --> E[Metadata inspection]
    B --> F[Visual analysis]
    B --> G[SHA-256 fingerprint]
    C --> H[Evidence aggregation]
    D --> H
    E --> H
    F --> H
    G --> H
    H --> I[AI-assisted reasoning]
    I --> J[Hypotheses and recommendations]
    H --> K[Risk assessment]
    J --> K
    K --> L[Forensic case summary]
    L --> M[Streamlit dashboard]
    M --> N[Case history]
    M --> O[PDF / Markdown / JSON report]
```

## Main capabilities

### 1. Document ingestion and text intelligence
- Accepts PDF, PNG, JPG, and JPEG inputs.
- Extracts selectable text from PDFs with PyMuPDF.
- Uses Tesseract OCR as a fallback for scanned or image-based pages.
- Extracts candidate fields such as names, certificate identifiers, issuers, courses, and dates.
- Checks for conflicting repeated values and missing expected fields.

### 2. Formatting, metadata, and visual inspection
- Examines font and text-span characteristics for unusual formatting patterns.
- Reads available PDF metadata and timestamp information.
- Inspects embedded images and visual characteristics.
- Uses visual indicators such as ELA to help identify regions that may need manual review.

### 3. Evidence and risk reasoning
- Normalizes findings into evidence items with categories and severity.
- Combines observations from content, formatting, metadata, and visual analysis.
- Produces possible tampering hypotheses and recommended manual checks.
- Can use a Google Generative Language API key for AI-assisted reasoning; the local assessment path remains available when an API key is not configured.

### 4. Investigation dashboard and records
- Presents document information, findings, categories, and suspicious regions.
- Keeps a local SQLite history of analyzed cases.
- Generates PDF, Markdown, and JSON report outputs through the reporting module.

## Technology stack

| Layer | Technologies |
| --- | --- |
| Application UI | Python, Streamlit |
| PDF processing | PyMuPDF, pdfplumber |
| Image and OCR processing | Pillow, OpenCV, Tesseract, pytesseract |
| Analysis | Python, NumPy, pandas |
| AI integration | Google Generative Language API (optional) |
| Reports | ReportLab |
| Persistence | SQLite |
| Configuration / utilities | python-dotenv, Requests, standard-library modules |

The exact versions and package constraints are listed in [requirements.txt](requirements.txt).

## Project structure

The integrated application is organized around the following responsibilities:

```text
.
├── app.py
├── member1/          # Ingestion, extraction, field parsing, consistency
├── member2/          # Formatting, metadata, visual inspection, fingerprinting
├── member3/          # Evidence normalization and AI-assisted reasoning
├── analysis/         # Integrated content, formatting, metadata, visual analyzers
├── ai/               # AI reasoning adapter
├── pipeline/         # Analysis orchestration, evidence, risk, and report generation
├── frontend/         # Streamlit dashboard and reusable UI components
├── storage/          # SQLite persistence
├── utils/            # File handling and hashing helpers
├── test_documents/   # Project test fixtures (review before publishing)
├── reports/          # Generated reports (keep generated/private files out of Git)
└── requirements.txt
```

> The personal repository is being populated in stages from the collaborative project. This tree describes the integrated project layout; folders and modules may appear as the migration progresses.

## Getting started

The integrated application uses Python 3.9+ and requires Tesseract OCR to be installed separately.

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
pip install -r requirements.txt
```

### 4. Install Tesseract OCR

Install Tesseract for your operating system and ensure its executable is available on your system PATH. On macOS with Homebrew:

```bash
brew install tesseract
```

On Windows, install the Tesseract OCR application and add its installation directory to PATH. Verify the installation with:

```bash
tesseract --version
```

### 5. Configure optional AI reasoning

Set one of the environment variables recognized by the AI module: `GEMINI_API_KEY` or `GEMMA_API_KEY`. Keep real keys in your local environment; **never commit them**.

### 6. Run VERIDOC

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit (normally `http://localhost:8501`).

> Setup instructions will be checked against the migrated files and refreshed if the integrated entry point or dependency set changes.

## Team and contributions

VERIDOC was developed as a collaborative project by **Team Inception**. The personal repository preserves the original team attribution.

| Team member | Area of contribution |
| --- | --- |
| **Harish** | Document intelligence: ingestion, text extraction, OCR, field extraction, and content consistency |
| **Abhijith** | Forensic analysis: formatting, metadata, visual analysis, and SHA-256 fingerprinting |
| **Rajaneesh** | AI and risk engine: evidence interpretation, Gemma-oriented reasoning, tampering hypotheses, and risk assessment |
| **Vamsi Krishna** | Frontend and system integration: dashboard, module integration, evidence visualization, reports, testing, and demo |

### My focus

My assigned contribution was the **Document Intelligence** layer: document ingestion, OCR, text extraction, field parsing, and content consistency analysis.

## Original collaborative project

This portfolio copy is based on the team's original project repository:

[**Vamsi0413F/AI-Document-Forensics**](https://github.com/Vamsi0413F/AI-Document-Forensics)

Please retain the original contributors' attribution and the applicable license notices when transferring or modifying project files. The original repository includes an MIT license; its copyright and permission notice must be preserved with the copied work.

## Responsible use and privacy

- Treat every finding as an indicator, not a verdict.
- Review evidence in the context of the document and its source.
- OCR can misread characters; extracted values should be checked against the page.
- Metadata can be absent, rewritten, or legitimately changed by document workflows.
- Keep API credentials, uploaded personal documents, local databases, and generated reports out of public commits unless they are intentionally sanitized and approved for publication.
- Do not upload confidential or personally identifiable documents to third-party services without authorization.

## Migration status

- [x] Create the personal portfolio repository.
- [x] Record the original team roles and source repository.
- [ ] Transfer the project modules in reviewable stages.
- [ ] Carry over the original license and third-party notices.
- [ ] Exclude nested Git metadata, local databases, generated reports, and private samples.
- [ ] Verify dependencies and the Streamlit entry point.
- [ ] Run the available tests and document verified behavior.

---

*Built as a collaborative document-forensics project. Maintained here as a staged portfolio migration with team credit preserved.*
