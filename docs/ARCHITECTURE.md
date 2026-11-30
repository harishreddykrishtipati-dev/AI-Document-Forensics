# VERIDOC Architecture

This document describes the integrated project structure represented by the original team source archive. The personal repository is being populated incrementally; a component is considered migrated only when its files exist here and have been reviewed.

## System flow

```mermaid
flowchart TD
    A[PDF / image input] --> B[Ingestion and validation]
    B --> C[Text extraction and OCR]
    C --> D[Field extraction]
    D --> E[Content consistency checks]
    B --> F[Formatting analysis]
    B --> G[Metadata analysis]
    B --> H[Visual analysis]
    B --> I[File fingerprinting]
    E --> J[Evidence aggregation]
    F --> J
    G --> J
    H --> J
    I --> J
    J --> K[AI-assisted interpretation]
    K --> L[Risk and hypothesis engine]
    L --> M[Forensic case object]
    M --> N[Dashboard]
    M --> O[Report exports]
    M --> P[SQLite case history]
```

## Component responsibilities

| Component | Responsibility |
| --- | --- |
| `member1/` | Validate input files, extract text with PDF parsing/OCR, identify selected fields, and check for conflicting values |
| `member2/` | Inspect formatting, metadata, visual elements, and cryptographic fingerprints |
| `member3/` | Normalize evidence and provide the AI-assisted reasoning pipeline |
| `analysis/` | Integrated analysis routines for content, formatting, metadata, and visual signals |
| `pipeline/` | Coordinate analysis, aggregate evidence, evaluate risk/hypotheses, and generate reports |
| `ai/` | Optional external model integration and local fallback reasoning |
| `frontend/` | Streamlit dashboard and reusable interface components |
| `storage/` | Local SQLite persistence for analyzed cases |
| `utils/` | File utilities and hashing helpers |

## Evidence model

The platform is designed to distinguish an observation from an interpretation. An unusual font, missing metadata, OCR mismatch, or embedded image should be recorded with context and possible benign explanations. The system should not treat one signal as conclusive proof of tampering.

## Data and privacy boundaries

- Uploaded documents are input data and must not be committed to the public repository.
- Local SQLite files and generated reports are runtime artifacts, not source code.
- API keys belong in environment variables and must never be committed.
- Test fixtures must be synthetic, sanitized, or explicitly approved for publication.
- Nested Git directories and archive files are not part of the source tree.

## Migration approach

The source is being transferred in reviewable stages. The initial stage covers project metadata and the Document Intelligence modules. Integrated analysis, UI, reporting, persistence, and AI components will be added only after their imports, configuration, and test coverage are checked.
