"""Generate a human-readable PDF summary of a completed VERIDOC analysis."""

from __future__ import annotations

import base64
import binascii
import json
import re
from datetime import datetime, timezone
from io import BytesIO
from typing import Any
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image as ReportImage,
    HRFlowable,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from PIL import Image as PILImage


DISCLAIMER = (
    "VERIDOC is a screening aid. Findings are indicators for human review, "
    "not proof of tampering or authenticity. The risk score is a heuristic, "
    "not a calibrated probability."
)


def _safe_text(value: Any, limit: int = 1200) -> str:
    """Escape untrusted values before placing them in ReportLab Paragraphs."""
    if value is None:
        return "Not available"
    text = str(value).strip()
    if not text:
        return "Not available"
    text = text[:limit]
    return escape(text).replace("\n", "<br/>")


def _safe_filename(value: Any) -> str:
    """Return a filesystem-safe download name without trusting source filenames."""
    stem = re.sub(r"[^A-Za-z0-9._-]+", "_", str(value or "document"))
    stem = stem.strip("._-") or "document"
    return f"VERIDOC_{stem[:80]}_report.pdf"


def _styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "VeridocTitle", parent=base["Title"], fontName="Helvetica-Bold",
            fontSize=22, leading=26, alignment=TA_LEFT, textColor=colors.HexColor("#172554"),
            spaceAfter=4,
        ),
        "subtitle": ParagraphStyle(
            "VeridocSubtitle", parent=base["Normal"], fontSize=9, leading=13,
            textColor=colors.HexColor("#475569"), spaceAfter=12,
        ),
        "section": ParagraphStyle(
            "VeridocSection", parent=base["Heading2"], fontSize=13, leading=17,
            textColor=colors.HexColor("#1e293b"), spaceBefore=12, spaceAfter=6,
        ),
        "body": ParagraphStyle(
            "VeridocBody", parent=base["BodyText"], fontSize=8.5, leading=12,
            alignment=TA_LEFT, spaceAfter=4,
        ),
        "small": ParagraphStyle(
            "VeridocSmall", parent=base["BodyText"], fontSize=7.5, leading=10,
            textColor=colors.HexColor("#475569"), spaceAfter=3,
        ),
        "finding": ParagraphStyle(
            "VeridocFinding", parent=base["BodyText"], fontSize=8.2, leading=11,
            spaceAfter=3,
        ),
        "table": ParagraphStyle(
            "VeridocTable", parent=base["BodyText"], fontSize=7.5, leading=9,
        ),
        "disclaimer": ParagraphStyle(
            "VeridocDisclaimer", parent=base["BodyText"], fontSize=7.2, leading=9,
            textColor=colors.HexColor("#7f1d1d"),
        ),
    }


def _paragraph(value: Any, style: ParagraphStyle, limit: int = 1200) -> Paragraph:
    return Paragraph(_safe_text(value, limit), style)


def _draw_page(canvas: Any, document: Any) -> None:
    canvas.saveState()
    width, height = A4
    canvas.setStrokeColor(colors.HexColor("#cbd5e1"))
    canvas.setLineWidth(0.5)
    canvas.line(18 * mm, 15 * mm, width - 18 * mm, 15 * mm)
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(colors.HexColor("#64748b"))
    canvas.drawString(18 * mm, 10 * mm, "VERIDOC · Evidence-led document screening")
    canvas.drawRightString(width - 18 * mm, 10 * mm, f"Page {document.page}")
    canvas.restoreState()



_MAX_REPORT_PREVIEWS = 4
_MAX_PREVIEW_BYTES = 2 * 1024 * 1024


def _ela_preview(value: Any) -> tuple[bytes, int, int] | None:
    """Validate a bounded PNG data URI before embedding it in the PDF."""
    prefix = "data:image/png;base64,"
    if not isinstance(value, str) or not value.startswith(prefix):
        return None
    encoded = value[len(prefix):]
    if len(encoded) > ((_MAX_PREVIEW_BYTES + 2) // 3) * 4 + 4:
        return None
    try:
        raw = base64.b64decode(encoded, validate=True)
        if len(raw) > _MAX_PREVIEW_BYTES or not raw.startswith(b"\\x89PNG\\r\\n\\x1a\\n"):
            return None
        with PILImage.open(BytesIO(raw)) as preview:
            preview.verify()
        with PILImage.open(BytesIO(raw)) as preview:
            width, height = preview.size
        if width < 1 or height < 1 or width > 2048 or height > 2048:
            return None
        return raw, width, height
    except (binascii.Error, OSError, ValueError, PILImage.DecompressionBombError):
        return None


def _append_ela_section(story: list[Any], result: dict[str, Any], styles: dict[str, ParagraphStyle]) -> None:
    """Add ELA metrics and bounded heatmap previews when the pipeline provides them."""
    ela = (result.get("forensics") or {}).get("ela") or {}
    images = ela.get("images") or []
    story.append(Paragraph("Visual evidence · Error Level Analysis", styles["section"]))
    story.append(_paragraph(
        f"ELA status: {ela.get('status', 'not available')} · "
        f"Image resources analyzed: {ela.get('image_count', len(images))}",
        styles["body"],
    ))
    if not images:
        story.append(_paragraph(
            ela.get("review_note") or "No ELA image resources were available for review.",
            styles["small"],
        ))
        return

    embedded = 0
    omitted = 0
    for index, item in enumerate(images[:_MAX_REPORT_PREVIEWS], start=1):
        if not isinstance(item, dict):
            omitted += 1
            continue
        story.append(_paragraph(
            f"Image {item.get('image_index', index)} · "
            f"Page {item.get('first_page', 'N/A')} · "
            f"{item.get('source_format') or 'unknown format'} · "
            f"{item.get('width', 'N/A')} × {item.get('height', 'N/A')} px",
            styles["body"],
        ))
        metrics = (
            f"Mean error: {item.get('mean_error', 'N/A')} · "
            f"95th percentile: {item.get('p95_error', 'N/A')} · "
            f"Pixels above threshold: {item.get('pixels_above_threshold_percent', 'N/A')}%"
        )
        story.append(_paragraph(metrics, styles["small"]))
        if item.get("status") != "complete":
            story.append(_paragraph(item.get("error") or "ELA metrics unavailable for this image.", styles["small"]))
            continue
        preview = _ela_preview(item.get("preview_data_uri"))
        if preview is None:
            omitted += 1
            story.append(_paragraph("Heatmap preview unavailable or rejected by report safety limits.", styles["small"]))
            continue
        raw, width, height = preview
        max_width, max_height = 105 * mm, 62 * mm
        scale = min(max_width / width, max_height / height, 1.0)
        story.append(ReportImage(
            BytesIO(raw), width=width * scale, height=height * scale,
            hAlign="LEFT",
        ))
        embedded += 1

    if len(images) > _MAX_REPORT_PREVIEWS:
        omitted += len(images) - _MAX_REPORT_PREVIEWS
    if omitted:
        story.append(_paragraph(
            f"{omitted} preview(s) omitted because they were invalid, unavailable, or beyond the {_MAX_REPORT_PREVIEWS}-image report limit.",
            styles["small"],
        ))
    story.append(_paragraph(
        ela.get("review_note") or (
            "ELA highlights recompression differences in extracted image resources. "
            "It does not assess the full rendered page and is not proof of manipulation."
        ),
        styles["disclaimer"],
    ))


_MAX_VISUAL_PLACEMENTS = 10


def _append_visual_section(story: list[Any], result: dict[str, Any], styles: dict[str, ParagraphStyle]) -> None:
    """Summarize observed embedded-image placements without assigning authenticity."""
    visual = (result.get("forensics") or {}).get("visual") or {}
    images = visual.get("images") or []
    story.append(Paragraph("Visual inspection · Embedded image placements", styles["section"]))
    story.append(_paragraph(
        f"Inspection status: {visual.get('status', 'not available')} · "
        f"Image placements observed: {visual.get('image_count', len(images))}",
        styles["body"],
    ))
    if images:
        rows = [[
            _paragraph("Page", styles["table"]),
            _paragraph("Pixels", styles["table"]),
            _paragraph("Page area", styles["table"]),
            _paragraph("Bounding box", styles["table"]),
        ]]
        for item in images[:_MAX_VISUAL_PLACEMENTS]:
            if not isinstance(item, dict):
                continue
            dimensions = (
                f"{item.get('pixel_width', 'N/A')} × "
                f"{item.get('pixel_height', 'N/A')}"
            )
            bbox = item.get("bbox")
            bbox_text = ", ".join(str(value) for value in bbox) if isinstance(bbox, list) else "N/A"
            ratio = item.get("page_area_ratio")
            rows.append([
                _paragraph(item.get("page", "N/A"), styles["table"]),
                _paragraph(dimensions, styles["table"]),
                _paragraph(f"{ratio * 100:.2f}%" if isinstance(ratio, (int, float)) else "N/A", styles["table"]),
                _paragraph(bbox_text, styles["table"]),
            ])
        if len(rows) > 1:
            table = Table(rows, colWidths=[18 * mm, 36 * mm, 32 * mm, 87 * mm], repeatRows=1)
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f1f5f9")),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#cbd5e1")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]))
            story.append(table)
        if len(images) > _MAX_VISUAL_PLACEMENTS:
            story.append(_paragraph(
                f"{len(images) - _MAX_VISUAL_PLACEMENTS} additional placement(s) omitted from this summary.",
                styles["small"],
            ))
    else:
        story.append(_paragraph(
            visual.get("note") or "No embedded image placements were reported.",
            styles["small"],
        ))
    if visual.get("note"):
        story.append(_paragraph(visual["note"], styles["disclaimer"]))


def build_pdf_report(
    result: dict[str, Any],
    generated_at: datetime | None = None,
) -> bytes:
    """Build a PDF report from a successful pipeline result.

    Extracted document text and original file bytes are deliberately excluded.
    The report includes document identity, risk summary, evidence, stage status,
    unavailable checks, and optional AI-review notes.
    """
    if not isinstance(result, dict) or result.get("success") is not True:
        raise ValueError("A successful VERIDOC analysis result is required.")

    document = result.get("document")
    if not isinstance(document, dict):
        raise ValueError("Analysis result is missing document metadata.")

    risk = result.get("risk_assessment") or {}
    evidence = result.get("evidence") or {}
    if not isinstance(evidence, dict):
        raise ValueError("Evidence register must be a dictionary.")
    findings = evidence.get("findings", [])
    if not isinstance(findings, list):
        raise ValueError("Evidence findings must be a list.")

    generated = generated_at or datetime.now(timezone.utc)
    if generated.tzinfo is None:
        generated = generated.replace(tzinfo=timezone.utc)

    styles = _styles()
    story: list[Any] = [
        Paragraph("VERIDOC", styles["title"]),
        Paragraph("Document Forensics Report", styles["subtitle"]),
        HRFlowable(width="100%", thickness=1, color=colors.HexColor("#94a3b8")),
        Spacer(1, 7),
    ]

    identity_rows = [
        [_paragraph("Document", styles["table"]), _paragraph(document.get("filename"), styles["table"])],
        [_paragraph("File type", styles["table"]), _paragraph(document.get("file_type"), styles["table"])],
        [_paragraph("Report generated (UTC)", styles["table"]), _paragraph(generated.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"), styles["table"])],
    ]
    fingerprint = (result.get("forensics") or {}).get("fingerprint") or {}
    if fingerprint.get("value"):
        identity_rows.append([
            _paragraph("SHA-256", styles["table"]),
            _paragraph(fingerprint.get("value"), styles["table"], 256),
        ])
    identity = Table(identity_rows, colWidths=[43 * mm, 130 * mm], hAlign="LEFT")
    identity.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#f1f5f9")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#cbd5e1")),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story += [identity, Paragraph("Screening assessment", styles["section"])]

    score = risk.get("score", "Not available")
    level = str(risk.get("level", "unknown")).replace("_", " ").title()
    confidence = str(risk.get("confidence", "unknown")).replace("_", " ").title()
    summary_rows = [
        [_paragraph("Score", styles["table"]), _paragraph(f"{score}/100", styles["table"])],
        [_paragraph("Screening level", styles["table"]), _paragraph(level, styles["table"])],
        [_paragraph("Coverage confidence", styles["table"]), _paragraph(confidence, styles["table"])],
        [_paragraph("Evidence findings", styles["table"]), _paragraph(len(findings), styles["table"])],
    ]
    counts = risk.get("severity_counts") or {}
    if not counts:
        counts = (evidence.get("summary") or {}).get("by_severity") or {}
    severity_line = " · ".join(
        f"{name.title()}: {counts.get(name, 0)}"
        for name in ("critical", "high", "medium", "low", "info")
    )
    summary_rows.append([
        _paragraph("Severity breakdown", styles["table"]),
        _paragraph(severity_line or "Not available", styles["table"]),
    ])
    summary_table = Table(summary_rows, colWidths=[43 * mm, 130 * mm], hAlign="LEFT")
    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#f1f5f9")),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#cbd5e1")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story += [
        summary_table, Spacer(1, 7),
        _paragraph(risk.get("interpretation") or DISCLAIMER, styles["body"]),
        Paragraph("Evidence register", styles["section"]),
    ]

    if findings:
        for index, finding in enumerate(findings, start=1):
            if not isinstance(finding, dict):
                continue
            heading = (
                f"{index}. {str(finding.get('severity', 'info')).upper()} · "
                f"{_safe_text(finding.get('title', 'Observation'), 180)}"
            )
            block = [
                Paragraph(heading, styles["finding"]),
                _paragraph(finding.get("description"), styles["body"]),
                _paragraph(
                    f"Source: {finding.get('source', 'unknown')} · "
                    f"Type: {finding.get('type', 'unknown')}",
                    styles["small"],
                ),
            ]
            details = finding.get("details")
            if details:
                try:
                    detail_text = json.dumps(details, ensure_ascii=False, sort_keys=True, default=str)
                except (TypeError, ValueError):
                    detail_text = "Details could not be rendered."
                block.append(_paragraph(f"Details: {detail_text}", styles["small"], 900))
            if finding.get("interpretation"):
                block.append(_paragraph(finding["interpretation"], styles["small"]))
            block.append(Spacer(1, 5))
            story.append(KeepTogether(block))
    else:
        story.append(_paragraph("No evidence-register findings were generated by the current rules.", styles["body"]))

    unavailable = evidence.get("unavailable_sources") or []
    story.append(Paragraph("Analysis coverage", styles["section"]))
    for stage, data in (result.get("forensics") or {}).items():
        if stage == "review_note" or not isinstance(data, dict):
            continue
        story.append(_paragraph(
            f"{stage.replace('_', ' ').title()}: {data.get('status', 'available')}",
            styles["body"],
        ))
    if unavailable:
        story.append(Paragraph("Unavailable checks", styles["section"]))
        for item in unavailable:
            if isinstance(item, dict):
                story.append(_paragraph(
                    f"{item.get('source', 'Stage')}: {item.get('reason', 'No details provided')}",
                    styles["body"],
                ))

    ai = result.get("ai_review") or {}
    story.append(Paragraph("Optional AI review", styles["section"]))
    ai_status = ai.get("status", "not available")
    story.append(_paragraph(f"Status: {ai_status}", styles["body"]))
    if ai.get("summary"):
        story.append(_paragraph(ai["summary"], styles["body"]))
    for label, key in (("Observations", "observations"), ("Suggested manual review", "review_steps"), ("Limitations", "limitations")):
        values = ai.get(key) or []
        if values:
            story.append(_paragraph(label, styles["body"]))
            for value in values:
                story.append(_paragraph(f"- {value}", styles["small"]))

    _append_visual_section(story, result, styles)
    _append_ela_section(story, result, styles)

    story += [
        Paragraph("Interpretation and limitations", styles["section"]),
        _paragraph(DISCLAIMER, styles["disclaimer"]),
        _paragraph(
            "Review each observation against the original document and its trusted source. "
            "OCR may misread characters; metadata can be absent or rewritten; formatting and "
            "ELA differences can have legitimate explanations. This report is a summary of "
            "automated observations and does not replace expert examination.",
            styles["small"],
        ),
    ]

    output = BytesIO()
    pdf = SimpleDocTemplate(
        output, pagesize=A4, rightMargin=18 * mm, leftMargin=18 * mm,
        topMargin=18 * mm, bottomMargin=22 * mm,
        title="VERIDOC Document Forensics Report",
        author="VERIDOC",
        subject="Evidence-led document screening summary",
    )
    pdf.build(story, onFirstPage=_draw_page, onLaterPages=_draw_page)
    return output.getvalue()


def report_download_name(filename: str) -> str:
    """Return the safe PDF download filename for a source document."""
    return _safe_filename(filename)
