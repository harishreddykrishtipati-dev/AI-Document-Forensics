# VERIDOC — AI-Powered Document Forensics

<p align="center">
  <strong>Evidence-led document screening for PDFs and images</strong><br/>
  Inspect content, typography, metadata, visual signals, and file fingerprints in one forensic workflow.
</p>

VERIDOC is an AI-assisted document-forensics platform designed to help reviewers identify **indicators that may warrant closer inspection** in digital documents such as certificates, invoices, identity documents, and official records. It combines text extraction and OCR with formatting, metadata, visual, and cryptographic checks, then organizes observations into an explainable case summary.

> **Forensic limitation:** VERIDOC is a screening and triage aid. An anomaly is not proof of tampering, and the absence of an anomaly is not proof of authenticity. Findings should be reviewed by a qualified person in context.

## At a glance

| Analysis area | What is examined |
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

### Document ingestion and text intelligence
- Accept PDF, PNG, JPG, and JPEG inputs.
- Extract selectable PDF text with PyMuPDF.
- Use Tesseract OCR as a fallback for scanned or image-based pages.
- Identify candidate fields such as names, certificate identifiers, issuers, courses, and dates.
- Check for conflicting repeated values and missing expected fields.

### Formatting, metadata, and visual inspection
- Examine font and text-span characteristics for unusual formatting patterns.
- Read available PDF metadata and timestamp information.
- Inspect embedded images and visual characteristics.
- Use visual indicators such as ELA to help identify regions that may need manual review.

### Evidence and risk reasoning
- Normalize findings into evidence items with categories and severity.
- Combine observations from content, formatting, metadata, and visual analysis.
- Produce possible tampering hypotheses and recommended manual checks.
- Use Gemma-based AI reasoning when configured; local assessment remains available without an API key.

### Investigation dashboard and records
- Present document information, findings, categories, and suspicious regions.
- Keep a local SQLite history of analyzed cases.
- Generate PDF, Markdown, and JSON report outputs.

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

Exact package constraints are maintained in [requirements.txt](requirements.txt).

## Project structure

The code is being organized as one cohesive application rather than separate team-member folders:

```text
.
├── app.py
├── veridoc/
│   ├── __init__.py
│   ├── ingestion.py
│   ├── extraction.py
│   ├── fields.py
│   ├── consistency.py
│   ├── pipeline.py
│   ├── analysis/
│   ├── ai/
│   ├── evidence/
│   ├── reports/
│   ├── storage/
│   ├── ui/
│   └── utils/
├── tests/
├── docs/
├── requirements.txt
├── .gitignore
└── README.md
```

The package is being migrated and consolidated in stages. A module is considered available only after its source is added and reviewed; the planned subpackages above will fill in as the migration progresses.

## Getting started

The integrated source uses Python 3.9+ and Tesseract OCR installed separately.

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

Install Tesseract for your operating system and ensure its executable is available on PATH. On macOS with Homebrew:

```bash
brew install tesseract
```

On Windows, install the Tesseract OCR application and add its installation directory to PATH. Verify it with:

```bash
tesseract --version
```

### 5. Configure optional AI reasoning

The source supports an AI-assisted reasoning integration using a Google AI API key. Keep the key in your local environment (for example, `GEMINI_API_KEY`) and **never commit it**. The local assessment path should remain usable when an API key is not configured.

### 6. Run VERIDOC

When the integrated application entry point and supporting modules are present, run:

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit (normally `http://localhost:8501`).

> The current personal repository is a staged migration. Do not assume the full dashboard is runnable until all application modules have been transferred and verified.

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
- Keep API credentials, uploaded personal documents, local databases, and generated reports out of public commits unless they are intentionally sanitized and approved for publication.
- Do not upload confidential or personally identifiable documents to third-party services without authorization.

## Migration checklist

- [x] Create the personal portfolio repository.
- [x] Record original team roles and source repository.
- [x] Establish one unified `veridoc/` package for the initial Document Intelligence layer.
- [ ] Consolidate formatting, metadata, and visual analysis modules.
- [ ] Consolidate evidence aggregation, AI reasoning, and risk assessment.
- [ ] Consolidate dashboard, report generation, and persistence.
- [ ] Preserve original license and third-party notices.
- [ ] Exclude nested Git metadata, local databases, generated reports, and private samples.
- [ ] Run the complete test suite and verify the Streamlit entry point.

---

*Built collaboratively as a document-forensics project; maintained here as a unified portfolio application with original team credit preserved.*
