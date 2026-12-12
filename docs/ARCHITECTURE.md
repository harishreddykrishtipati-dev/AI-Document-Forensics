# VERIDOC Architecture

VERIDOC is organized as one cohesive application. Internal modules are grouped by function, not by the original team-member assignments. Team attribution remains in the root README.

## Current system flow

```mermaid
flowchart TD
    A[PDF / image input] --> B[Ingestion and validation]
    B --> C[Text extraction and OCR]
    C --> D[Field extraction and consistency]
    B --> E[Formatting analysis]
    B --> F[Metadata analysis]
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
    M --> I[Structured pipeline result]
```

## Package responsibilities

| Package / module | Responsibility | Status |
| --- | --- | --- |
| `veridoc/ingestion.py` | Validate incoming file paths and supported types | Implemented |
| `veridoc/extraction.py` | Extract selectable PDF text and run OCR when required | Implemented |
| `veridoc/fields.py` | Identify candidate document fields | Implemented |
| `veridoc/consistency.py` | Report conflicting values and missing expected fields | Implemented |
| `veridoc/pipeline.py` | Orchestrate content intelligence and independent forensic observations | Implemented |
| `veridoc/analysis/fingerprint.py` | Stream SHA-256 digest calculation | Implemented |
| `veridoc/analysis/metadata.py` | Read PDF metadata and selected image EXIF properties | Implemented |
| `veridoc/analysis/formatting.py` | Summarize PDF text-span typography and cautious review cues | Implemented |
| `veridoc/analysis/visual.py` | Inspect embedded PDF image placements and source-image properties | Implemented |
| `veridoc/analysis/ela.py` | Measure JPEG recompression differences for source images and embedded PDF image resources | Implemented; review-only metrics |
| `veridoc/analysis/forensics.py` | Run independent analysis stages and preserve stage-specific errors | Implemented |
| `veridoc/analysis/evidence.py` | Normalize consistency and formatting observations into a deterministic evidence register; report unavailable stages separately | Implemented |
| `veridoc/risk.py` | Calculate a severity-weighted screening score with explicit factors and coverage confidence | Implemented |
| `veridoc/ai/reasoning.py` | Optional Gemma 4-compatible interpretation through the Google GenAI API using minimized evidence summaries | Implemented; requires API key |
| `veridoc/storage.py` | Store, list, reopen, and delete structured analysis cases in local SQLite | Implemented |
| `veridoc/report.py` | Generate in-memory PDF reports from successful results; omit full extracted text and source bytes | Implemented |
| `veridoc/dashboard_utils.py` | Validate upload suffixes, format file sizes, and safely decode ELA preview data | Implemented |
| `app.py` | Streamlit upload workflow, tabbed review, local case-history controls, and PDF download | Implemented |
| Additional report formats | Markdown and JSON exports | Future extension |
| `veridoc/ui/` | Future reusable Streamlit interface components | Planned |

## Evidence model

`aggregate_evidence` combines content consistency findings and formatting review cues into a stable evidence register. It sorts findings by severity, retains source-specific details, and reports failed analyzer stages separately. Missing metadata and image placements are not automatically promoted to suspicious findings.

`analyze_ela` compares source images or extracted PDF image resources with a JPEG recompression and returns error-level metrics and bounded PNG heatmap previews. It does not assign a suspicious/not-suspicious verdict. Results depend on image format, content, and export history.

`calculate_risk` maps evidence severities to documented weights (critical 40, high 25, medium 12, low 4, info 1), caps the sum at 100, and reports analysis coverage separately. The score is not a probability.

`generate_ai_review` optionally calls a configured Gemma 4-compatible model through Google GenAI. It sends only finding categories, severities, aggregate counts, risk summary, and ELA metrics—not source files, extracted text, file paths, or extracted field values. Without an API key, the AI stage is skipped and rule-based scoring still works.

The platform distinguishes an observation from an interpretation. An unusual font, missing metadata, OCR mismatch, or embedded image should be recorded with context and possible benign explanations. No single signal should be treated as conclusive proof of tampering. Current formatting cues are intentionally conservative and require human review.

## Dashboard and case-history flow

`app.py` accepts one supported upload, writes its bytes to a uniquely named temporary file, calls `process_document`, and removes the temporary file in a `finally` block. Successful structured results are persisted by `veridoc/storage.py` to `data/veridoc_cases.sqlite3` by default (configurable with `VERIDOC_DB_PATH`). The sidebar lists recent case summaries and supports reopening or deleting a selected case. The database stores JSON analysis results, including extracted text and findings, but never the original uploaded file bytes. The UI separates the overview, evidence register, ELA/visual observations, extracted text, and technical metadata. ELA preview data URIs are decoded only when they use the expected PNG base64 prefix. `veridoc/report.py` builds a downloadable PDF in memory from the completed result, including the risk summary, evidence register, analysis coverage, optional AI notes, and limitations. It deliberately excludes full extracted text and original file bytes; finding details may still contain document-derived values and must be protected.

## Data and privacy boundaries

- Uploaded documents are input data and must not be committed to the public repository.
- Local SQLite files and generated reports are runtime artifacts, not source code.
- PDF reports are generated in memory and downloaded on demand; they are not automatically persisted in case history.
- Reports omit full extracted text, but evidence descriptions and finding details can still contain document-derived values.
- API keys belong in environment variables and must never be committed.
- Test fixtures must be synthetic, sanitized, or explicitly approved for publication.
- Image EXIF GPS values are not collected by the current metadata module.
- Nested Git directories and archive files are not part of the source tree.

## Maintenance and validation

The repository contains the integrated application described above. Automated tests cover the analysis modules, error isolation, report generation, dashboard utility functions, and the end-to-end document-to-case-history workflow. GitHub Actions runs the suite on Python 3.10 and 3.12 for pushes and pull requests targeting `main`.

The remaining deployment check is a manual browser-based smoke test on the target machine. That check verifies the local Python environment, Streamlit launch, and the machine-specific Tesseract installation; it is intentionally distinct from the automated service-level integration tests.

Future extensions such as additional report formats or reusable UI components should be added as separate, tested features rather than treated as unfinished parts of the current application. Original contributor roles and source-repository attribution remain documented in the root README.
