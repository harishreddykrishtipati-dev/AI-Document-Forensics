"""Streamlit dashboard for the VERIDOC document-forensics pipeline."""

import os
import tempfile

import streamlit as st

from veridoc.pipeline import process_document
from veridoc.dashboard_utils import decode_png_data_uri, format_file_size, safe_upload_suffix
from veridoc.storage import delete_case, get_case, list_cases, save_case
from veridoc.report import build_pdf_report, report_download_name


st.set_page_config(
    page_title="VERIDOC | Document Forensics",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      .block-container {padding-top: 2rem; padding-bottom: 3rem; max-width: 1440px;}
      .hero {padding: 1.5rem 1.7rem; border: 1px solid rgba(128,128,128,.25);
             border-radius: 16px; margin-bottom: 1.2rem;}
      .eyebrow {font-size: .78rem; letter-spacing: .14em; text-transform: uppercase;
                opacity: .7; font-weight: 700;}
      .muted {opacity: .72; font-size: .92rem;}
      div[data-testid="stMetric"] {border: 1px solid rgba(128,128,128,.22);
        border-radius: 12px; padding: .85rem 1rem;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
      <div class="eyebrow">Evidence-led document screening</div>
      <h1 style="margin:.35rem 0">VERIDOC <span style="font-weight:400;opacity:.65">/ Forensics Workspace</span></h1>
      <p class="muted" style="margin:0">Inspect document content, metadata, formatting, visual signals,
      and integrity indicators in one review workflow.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("## Analysis workspace")
    st.markdown("Upload one supported document to start a new analysis.")
    st.markdown("---")
    st.markdown("**Supported formats**")
    st.write("PDF · PNG · JPG · JPEG")
    st.markdown("**Analysis stages**")
    st.write("Text & OCR · Consistency · Metadata · Formatting · Visuals · ELA · SHA-256")
    st.caption("Optional Gemma review requires GEMINI_API_KEY in your local .env file.")
    st.markdown("---")
    st.caption("Screening aid only. Findings are not proof of tampering or authenticity.")
    st.markdown("---")
    st.markdown("### Saved case history")
    try:
        saved_cases = list_cases(limit=100)
    except Exception as error:
        saved_cases = []
        st.error(f"Could not load local case history: {error}")

    if saved_cases:
        case_lookup = {case["case_id"]: case for case in saved_cases}
        selected_case_id = st.selectbox(
            "Previous analyses",
            options=[""] + [case["case_id"] for case in saved_cases],
            format_func=lambda case_id: (
                "Select a saved case"
                if not case_id
                else (
                    f'{case_lookup[case_id]["filename"]} · '
                    f'{case_lookup[case_id]["created_at"][:16]} · '
                    f'{case_lookup[case_id]["risk_level"]}'
                )
            ),
            key="veridoc_history_selection",
        )
        if selected_case_id:
            if st.button("Open saved case", use_container_width=True):
                try:
                    saved_case = get_case(selected_case_id)
                    if saved_case is None:
                        st.warning("That case no longer exists.")
                    else:
                        st.session_state["veridoc_result"] = saved_case["result"]
                        st.session_state["veridoc_filename"] = saved_case["filename"]
                        st.session_state["veridoc_case_id"] = saved_case["case_id"]
                        st.rerun()
                except Exception as error:
                    st.error(f"Could not open saved case: {error}")
            if st.button("Delete saved case", use_container_width=True):
                try:
                    deleted = delete_case(selected_case_id)
                    if deleted:
                        if st.session_state.get("veridoc_case_id") == selected_case_id:
                            st.session_state.pop("veridoc_result", None)
                            st.session_state.pop("veridoc_filename", None)
                            st.session_state.pop("veridoc_case_id", None)
                        st.success("Saved case deleted.")
                        st.rerun()
                    else:
                        st.info("The selected case was already deleted.")
                except Exception as error:
                    st.error(f"Could not delete saved case: {error}")
    else:
        st.caption("No saved cases yet. Completed analyses will appear here.")
    st.caption(f"{len(saved_cases)} saved case(s) · Stored locally in SQLite.")

uploaded_file = st.file_uploader(
    "Choose a document",
    type=["pdf", "png", "jpg", "jpeg"],
    help="The original file is processed temporarily and is not stored. The analysis result is saved locally in SQLite.",
)

if uploaded_file is not None:
    st.caption(f"Selected: **{uploaded_file.name}** · {format_file_size(uploaded_file.size)}")

    if st.button("Run forensic analysis", type="primary", use_container_width=True):
        st.session_state.pop("veridoc_result", None)
        st.session_state.pop("veridoc_filename", None)
        st.session_state.pop("veridoc_case_id", None)
        temp_path = None
        try:
            suffix = safe_upload_suffix(uploaded_file.name)
            with tempfile.NamedTemporaryFile(
                prefix="veridoc-upload-", suffix=suffix, delete=False
            ) as temporary_file:
                temporary_file.write(uploaded_file.getvalue())
                temp_path = temporary_file.name

            with st.spinner("Extracting content and running independent forensic checks…"):
                result = process_document(temp_path)

            if result.get("success"):
                st.session_state["veridoc_result"] = result
                st.session_state["veridoc_filename"] = uploaded_file.name
                try:
                    saved_case = save_case(result)
                    st.session_state["veridoc_case_id"] = saved_case["case_id"]
                    st.success(
                        f"Analysis completed and saved to local case history "
                        f"(case {saved_case['case_id'][:8]})."
                    )
                except Exception as storage_error:
                    st.warning(
                        "Analysis completed, but the case could not be saved to local history: "
                        f"{storage_error}"
                    )
            else:
                st.session_state.pop("veridoc_result", None)
                st.error(f"{result.get('stage', 'Analysis').title()} failed: {result.get('error')}")
        except Exception as error:
            st.session_state.pop("veridoc_result", None)
            st.error(f"Could not analyze this file: {error}")
        finally:
            if temp_path and os.path.exists(temp_path):
                os.unlink(temp_path)

result = st.session_state.get("veridoc_result")
if result:
    st.markdown("---")
    st.subheader(f"Analysis results · {st.session_state.get('veridoc_filename', 'Document')}")
    case_id = st.session_state.get("veridoc_case_id")
    if case_id:
        st.caption(f"Saved locally · Case ID: {case_id}")

    try:
        report_bytes = build_pdf_report(result)
        st.download_button(
            "Download PDF forensic report",
            data=report_bytes,
            file_name=report_download_name(
                st.session_state.get("veridoc_filename", "document")
            ),
            mime="application/pdf",
            use_container_width=True,
        )
    except Exception as report_error:
        st.warning(f"Could not generate the PDF report: {report_error}")

    risk = result.get("risk_assessment") or {}
    evidence = result.get("evidence") or {}
    summary = evidence.get("summary") or {}
    risk_level = str(risk.get("level", "unknown")).replace("_", " ").title()
    score = risk.get("score", "—")

    metric_cols = st.columns(4)
    metric_cols[0].metric("Screening score", f"{score}/100")
    metric_cols[1].metric("Screening level", risk_level)
    metric_cols[2].metric("Evidence items", summary.get("total_findings", 0))
    metric_cols[3].metric("Analysis coverage", str(risk.get("confidence", "unknown")).title())

    st.info(
        "The score is a severity-weighted screening heuristic, not a probability of fraud. "
        "A low score does not establish authenticity; review each observation in context."
    )

    overview_tab, evidence_tab, visual_tab, content_tab, technical_tab = st.tabs(
        ["Overview", "Evidence register", "Visual analysis", "Extracted content", "Technical details"]
    )

    with overview_tab:
        left, right = st.columns([1, 1])
        with left:
            st.markdown("#### Risk assessment")
            st.write(f"**Level:** {risk_level} · **Score:** {score}/100")
            st.write(f"**Coverage confidence:** {risk.get('confidence', 'unknown').title()}")
            st.write(risk.get("interpretation", ""))
            counts = risk.get("severity_counts") or {}
            if counts:
                st.markdown("**Findings by severity**")
                st.json(counts, expanded=True)
        with right:
            st.markdown("#### Analysis status")
            for stage, data in (result.get("forensics") or {}).items():
                if stage == "review_note" or not isinstance(data, dict):
                    continue
                status = data.get("status", "available")
                icon = "🟢" if status in {"complete", "not_applicable"} else "🟠" if status == "partial" else "🔴"
                st.write(f"{icon} **{stage.replace('_', ' ').title()}** — {status.replace('_', ' ')}")

        ai = result.get("ai_review") or {}
        st.markdown("#### AI review")
        if ai.get("status") == "complete":
            st.write(ai.get("summary", ""))
            if ai.get("observations"):
                st.markdown("**Observations**")
                for item in ai["observations"]:
                    st.markdown(f"- {item}")
            if ai.get("review_steps"):
                st.markdown("**Suggested manual review**")
                for item in ai["review_steps"]:
                    st.markdown(f"- {item}")
            if ai.get("limitations"):
                st.caption("Limitations: " + " · ".join(ai["limitations"]))
        elif ai.get("status") == "skipped":
            st.caption("AI review was skipped. Configure GEMINI_API_KEY locally to enable it.")
        else:
            st.warning(f"AI review unavailable: {ai.get('error') or ai.get('status', 'unknown')}")

    with evidence_tab:
        findings = evidence.get("findings") or []
        if findings:
            for item in findings:
                title = f"{item.get('severity', 'info').upper()} · {item.get('title', 'Observation')}"
                with st.expander(title):
                    st.write(item.get("description", ""))
                    st.caption(f"Source: {item.get('source', 'unknown')} · Type: {item.get('type', 'unknown')}")
                    if item.get("details"):
                        st.json(item["details"], expanded=False)
                    st.caption(item.get("interpretation", ""))
        else:
            st.success("No evidence-register findings were generated by the current rules.")
        unavailable = evidence.get("unavailable_sources") or []
        if unavailable:
            st.markdown("**Unavailable analysis stages**")
            for item in unavailable:
                st.warning(f"{item.get('source', 'Stage')}: {item.get('reason', 'No details provided')}")

    with visual_tab:
        ela = (result.get("forensics") or {}).get("ela") or {}
        st.markdown("#### Error Level Analysis")
        st.caption("ELA differences are review clues only. Image content and normal recompression can create differences.")
        images = ela.get("images") or []
        if images:
            for index, item in enumerate(images, start=1):
                with st.expander(f"Image resource {index} · {item.get('source_format', 'unknown')} · {item.get('status', 'unknown')}", expanded=index == 1):
                    if item.get("status") == "complete":
                        cols = st.columns(3)
                        cols[0].metric("Mean error", item.get("mean_error", "—"))
                        cols[1].metric("95th percentile", item.get("p95_error", "—"))
                        cols[2].metric("Pixels above threshold", f"{item.get('pixels_above_threshold_percent', '—')}%")
                        preview = decode_png_data_uri(item.get("preview_data_uri"))
                        if preview:
                            st.image(preview, caption="ELA heatmap preview", use_container_width=True)
                    else:
                        st.caption(item.get("error", "ELA was not completed for this resource."))
        else:
            st.caption("No embedded raster image resources were available for ELA.")
        st.markdown("#### Visual inspection")
        visual = (result.get("forensics") or {}).get("visual") or {}
        st.json(visual, expanded=False)

    with content_tab:
        st.markdown("#### Detected fields")
        st.json((result.get("fields") or {}).get("all_detected", {}), expanded=True)
        st.markdown("#### Extracted text")
        extraction = result.get("extraction") or {}
        st.caption(f"Method: {extraction.get('method', 'unknown')} · Pages: {extraction.get('page_count', 0)}")
        st.text_area("Document text", value=extraction.get("text", ""), height=280, disabled=True)
        with st.expander("Page-by-page extraction"):
            for page in extraction.get("pages", []):
                st.markdown(f"**Page {page.get('page', '?')} · {page.get('method', 'unknown')}**")
                st.text(page.get("text", ""))

    with technical_tab:
        st.markdown("#### File fingerprint")
        fingerprint = (result.get("forensics") or {}).get("fingerprint") or {}
        st.code(fingerprint.get("value") or "Fingerprint unavailable", language="text")
        st.caption(f"Algorithm: {fingerprint.get('algorithm', 'SHA-256')}")
        st.markdown("#### Metadata")
        st.json((result.get("forensics") or {}).get("metadata") or {}, expanded=False)
        st.markdown("#### Formatting observations")
        st.json((result.get("forensics") or {}).get("formatting") or {}, expanded=False)
        st.markdown("#### Consistency checks")
        st.json(result.get("consistency") or {}, expanded=False)

st.markdown("---")
st.caption("VERIDOC · Human-led review, evidence-first screening. Original uploads are removed from temporary processing; structured analysis results are stored in your local SQLite case history.")
