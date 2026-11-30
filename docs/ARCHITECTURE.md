# VERIDOC Architecture

VERIDOC is organized as one cohesive application. Internal modules are grouped by function, not by the original team-member assignments. Team attribution remains in the root README.

## System flow

```mermaid
flowchart TD
    A[PDF / image input] --> B[Ingestion and validation]
    B --> C[Text extraction and OCR]
    C --> D[Field extraction and consistency]
    B --> E[Formatting analysis]
    B --> F[Metadata analysis]
    B --> G[Visual analysis]
    B --> H[File fingerprinting]
    D --> I[Evidence aggregation]
    E --> I
    F --> I
    G --> I
    H --> I
    I --> J[AI-assisted reasoning]
    J --> K[Risk and hypothesis engine]
    K --> L[Forensic case]
    L --> M[Dashboard]
    L --> N[PDF / Markdown / JSON reports]
    L --> O[SQLite case history]
```

## Package responsibilities

| Package / module | Responsibility |
| --- | --- |
| `veridoc/ingestion.py` | Validate incoming file paths and supported types |
| `veridoc/extraction.py` | Extract selectable PDF text and run OCR when required |
| `veridoc/fields.py` | Identify candidate document fields |
| `veridoc/consistency.py` | Report conflicting values and missing expected fields |
| `veridoc/pipeline.py` | Orchestrate the initial document-intelligence workflow |
| `veridoc/analysis/` | Formatting, metadata, content, and visual inspection |
| `veridoc/evidence/` | Normalize and aggregate evidence from analysis modules |
| `veridoc/ai/` | Optional model-assisted interpretation with a local fallback |
| `veridoc/reports/` | PDF, Markdown, and JSON report generation |
| `veridoc/storage/` | SQLite case history and persistence |
| `veridoc/ui/` | Streamlit dashboard and reusable interface components |
| `veridoc/utils/` | File handling, hashing, and shared helpers |

## Evidence model

The platform distinguishes an observation from an interpretation. An unusual font, missing metadata, OCR mismatch, or embedded image should be recorded with context and possible benign explanations. No single signal should be treated as conclusive proof of tampering.

## Data and privacy boundaries

- Uploaded documents are input data and must not be committed to the public repository.
- Local SQLite files and generated reports are runtime artifacts, not source code.
- API keys belong in environment variables and must never be committed.
- Test fixtures must be synthetic, sanitized, or explicitly approved for publication.
- Nested Git directories and archive files are not part of the source tree.

## Migration approach

The application is being transferred from a collaborative codebase in reviewable stages. Code is consolidated under the `veridoc/` package; original contributor names are kept in attribution documentation rather than represented in package names. Each migrated component should be checked for imports, configuration, and tests before it is described as complete.
