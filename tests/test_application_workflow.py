"""End-to-end regression coverage for the user-facing VERIDOC workflow."""

import sqlite3

import pymupdf as fitz

from veridoc.pipeline import process_document
from veridoc.report import build_pdf_report
from veridoc.storage import delete_case, get_case, list_cases, save_case


def test_complete_document_to_case_history_and_pdf_report_workflow(tmp_path):
    source = tmp_path / "synthetic-final-check.pdf"
    document = fitz.open()
    page = document.new_page()
    page.insert_text(
        (72, 72),
        "VERIDOC workflow integration fixture. This is synthetic test content.",
    )
    document.save(source)
    document.close()
    original_bytes = source.read_bytes()

    # 1. Analyze a real, generated PDF through the production pipeline.
    result = process_document(str(source))
    assert result["success"] is True
    assert result["stage"] == "complete"
    assert "synthetic test content" in result["extraction"]["text"].lower()

    # 2. Save the completed result and verify it appears in case history.
    database = tmp_path / "cases.sqlite3"
    saved = save_case(result, database)
    assert saved["filename"] == source.name
    assert any(case["case_id"] == saved["case_id"] for case in list_cases(database))

    # 3. Reopen the saved result and export the report from that reopened data.
    reopened = get_case(saved["case_id"], database)
    assert reopened is not None
    assert reopened["result"]["document"]["filename"] == source.name
    assert reopened["result"]["extraction"]["text"] == result["extraction"]["text"]

    report_bytes = build_pdf_report(reopened["result"])
    assert report_bytes.startswith(b"%PDF-")
    report = fitz.open(stream=report_bytes, filetype="pdf")
    report_text = "\n".join(page.get_text() for page in report)
    report.close()
    assert "Document Forensics Report" in report_text
    assert "Interpretation and limitations" in report_text
    assert "synthetic test content" not in report_text.lower()

    # 4. Confirm the database stores analysis JSON, not the uploaded PDF bytes.
    with sqlite3.connect(database) as connection:
        stored_json = connection.execute(
            "SELECT result_json FROM cases WHERE case_id = ?",
            (saved["case_id"],),
        ).fetchone()[0]
    assert "synthetic test content" in stored_json.lower()
    assert original_bytes not in database.read_bytes()

    # 5. Delete the case and confirm it can no longer be reopened or listed.
    assert delete_case(saved["case_id"], database) is True
    assert get_case(saved["case_id"], database) is None
    assert all(case["case_id"] != saved["case_id"] for case in list_cases(database))
