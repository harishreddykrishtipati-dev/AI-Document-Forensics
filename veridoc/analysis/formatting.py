"""Inspect PDF text spans for unusual font and size patterns."""

from collections import Counter
from pathlib import Path

import fitz


def analyze_formatting(file_path: str) -> dict:
    """Summarize PDF text styles and list uncommon style observations.

    The result is a review aid, not a tampering verdict. Short documents and
    documents with too few text spans are deliberately not style-scored.
    """
    path = Path(file_path)
    if path.suffix.lower() != ".pdf":
        return {
            "status": "not_applicable", "total_text_spans": 0,
            "dominant_font": None, "dominant_font_size": None,
            "fonts": {}, "font_sizes": {}, "anomalies": [],
            "note": "Formatting span analysis is currently available for PDFs.",
            "error": None,
        }

    try:
        spans = []
        with fitz.open(path) as document:
            for page_number, page in enumerate(document, start=1):
                page_data = page.get_text("dict")
                for block in page_data.get("blocks", []):
                    for line in block.get("lines", []):
                        for span in line.get("spans", []):
                            text = (span.get("text") or "").strip()
                            if not text:
                                continue
                            spans.append({
                                "page": page_number,
                                "text": text,
                                "font": str(span.get("font") or "Unknown"),
                                "size": round(float(span.get("size") or 0), 2),
                                "flags": int(span.get("flags") or 0),
                                "bbox": [round(float(v), 2) for v in span.get("bbox", [])],
                            })

        font_counts = Counter(span["font"] for span in spans)
        size_counts = Counter(span["size"] for span in spans)
        dominant_font = font_counts.most_common(1)[0][0] if font_counts else None
        dominant_size = size_counts.most_common(1)[0][0] if size_counts else None

        anomalies = []
        # Avoid over-interpreting tiny samples; a heading in a short document
        # is normal and should not automatically become a forensic finding.
        if len(spans) >= 10:
            style_counts = Counter((span["font"], span["size"]) for span in spans)
            rare_limit = max(1, int(len(spans) * 0.05))
            for span in spans:
                style = (span["font"], span["size"])
                if style_counts[style] <= rare_limit and (
                    span["font"] != dominant_font or span["size"] != dominant_size
                ):
                    anomalies.append({
                        "page": span["page"],
                        "text_excerpt": span["text"][:100],
                        "font": span["font"],
                        "size": span["size"],
                        "reason": "This text style occurs infrequently compared with the document's dominant style.",
                        "severity": "review",
                    })

        return {
            "status": "complete",
            "total_text_spans": len(spans),
            "dominant_font": dominant_font,
            "dominant_font_size": dominant_size,
            "fonts": dict(font_counts),
            "font_sizes": {str(size): count for size, count in size_counts.items()},
            "anomalies": anomalies,
            "scoring_applied": len(spans) >= 10,
            "note": "Uncommon styles can be intentional; review the cited text in context.",
            "error": None,
        }
    except Exception as error:
        return {
            "status": "error", "total_text_spans": 0,
            "dominant_font": None, "dominant_font_size": None,
            "fonts": {}, "font_sizes": {}, "anomalies": [],
            "scoring_applied": False, "note": None, "error": str(error),
        }
