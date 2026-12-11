# VERIDOC PDF forensic reports

## Generate a report

1. Run a successful analysis in the Streamlit dashboard, or reopen a saved case from the sidebar.
2. Select **Download PDF forensic report** beneath the analysis heading.
3. Save the generated PDF to a private location appropriate for the document's sensitivity.

The report contains the source filename and file type, report generation time, SHA-256 fingerprint when available, screening score and level, coverage confidence, severity breakdown, evidence findings, analysis-stage status, unavailable checks, optional AI-review notes, and interpretation limitations. When visual inspection data is available, it summarizes embedded image placements with page number, pixel dimensions, page-area ratio, and bounding box. When ELA previews are available, it also embeds up to four bounded heatmaps with image dimensions and recompression metrics.

## Data handling

- The PDF does not include extracted document text or original uploaded file bytes.
- Evidence descriptions and finding details are included because they explain the observations being reported. These may contain document-derived values; protect the report accordingly.
- Image placement rows are descriptive observations, not evidence that an image was altered.
- ELA heatmaps are generated from extracted image resources, not the full rendered PDF page. They show recompression differences and are not proof of manipulation.
- At most four validated PNG previews are embedded per report; invalid, oversized, or additional previews are omitted.
- The source filename and SHA-256 fingerprint may identify a particular document.
- Reports are generated in memory for download; the dashboard does not automatically save them to the case-history database.
- Keep downloaded reports private and do not commit real reports or sensitive samples to a public repository.

## Interpretation

VERIDOC is a screening and triage aid. Its severity-weighted score is a heuristic, not a calibrated probability or authenticity verdict. OCR can misread characters; metadata may be absent or rewritten; and formatting or ELA differences can have legitimate explanations. Review each observation against the original document and a trusted source. The PDF report is a summary of automated observations, not a substitute for expert examination.

## Development

The report builder is `veridoc/report.py`. Its public API is:

- `build_pdf_report(result, generated_at=None) -> bytes`
- `report_download_name(filename) -> str`

The report builder accepts only successful pipeline results and uses ReportLab's Platypus layout engine. It validates PNG data URIs before embedding previews, caps each decoded preview at 2 MiB, restricts preview dimensions, and limits a report to four heatmaps. The optional `generated_at` argument allows tests or callers to supply a fixed timestamp.