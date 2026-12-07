# ELA, AI Review, and Risk Scoring

VERIDOC now returns three additional analysis outputs through `process_document`:

- `forensics.ela`: ELA measurements and compact heatmap previews.
- `risk_assessment`: a deterministic, severity-weighted screening score.
- `ai_review`: optional Gemma-compatible interpretation of minimized evidence.

## Error Level Analysis

ELA recompresses each supported raster image as JPEG at the configured quality (default 90), compares the decoded pixels, and reports:

- Mean and 95th-percentile grayscale difference.
- Maximum difference and percentage of pixels above the configured difference threshold.
- Source dimensions and format.
- A PNG heatmap preview as a `data:image/png;base64,...` URI.

For PDFs, VERIDOC analyzes extracted embedded raster image resources once per image object (up to 200 resources). It does not run ELA against the complete rendered PDF page or vector text. Heatmap previews are limited to the first 20 analyzed PDF image resources and 512 pixels per side to keep response sizes bounded.

ELA is highly dependent on the source format, image content, compression settings, and editing/export history. PNG-to-JPEG recompression will naturally introduce differences. A bright region is a prompt for human inspection, not proof of an edit or forgery. VERIDOC does not currently use ELA metrics as an automatic risk-score factor.

## Explainable risk score

The score sums the weights of evidence-register findings and caps the result at 100.

| Finding severity | Weight |
| --- | ---: |
| Critical | 40 |
| High | 25 |
| Medium | 12 |
| Low | 4 |
| Info | 1 |

| Score | Screening level |
| ---: | --- |
| 0–19 | Low |
| 20–39 | Moderate |
| 40–69 | Elevated |
| 70–100 | High |

Analysis coverage is reported separately as confidence:

- `good`: no unavailable forensic stages.
- `moderate`: one unavailable stage.
- `limited`: two or more unavailable stages.

The score is a transparent engineering heuristic, not a calibrated probability of fraud. Missing metadata, ELA differences, and analyzer failures do not independently add risk points. A low score does not establish authenticity.

## Optional Gemma-compatible AI review

The AI stage uses the Google GenAI API and defaults to `gemma-4-31b-it`. Override the model with `VERIDOC_AI_MODEL` if your API account uses a different supported model.

1. Copy `.env.example` to `.env`.
2. Set `GEMINI_API_KEY` to your Google AI Studio API key.
3. Optionally set `VERIDOC_AI_MODEL`.
4. Install project dependencies with `pip install -r requirements.txt`.

When the key is absent, `ai_review.status` is `skipped`; the document pipeline and rule-based risk score continue to work.

The AI request contains only aggregate counts, finding categories and severities, risk summary, and ELA metrics. It deliberately excludes uploaded documents, extracted text, extracted field values, file paths, and raw ELA previews. Even minimized evidence should only be sent to an external model when the deployment's privacy requirements permit it.

AI output is explanatory and may be wrong. It must not make an authenticity verdict or replace manual review. The numeric risk score is calculated independently and is not changed by the AI response.
