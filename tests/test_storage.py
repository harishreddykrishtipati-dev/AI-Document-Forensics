"""Regression tests for local SQLite case history."""

import sqlite3

import pytest

from veridoc.storage import delete_case, get_case, list_cases, save_case


def sample_result(filename="sample.pdf", score=12):
    return {
        "success": True,
        "stage": "complete",
        "document": {"filename": filename, "file_type": "pdf"},
        "extraction": {"text": "Synthetic test text only.", "pages": []},
        "risk_assessment": {"score": score, "level": "low"},
        "evidence": {"findings": []},
    }


def test_save_and_reopen_case_persists_structured_result(tmp_path):
    database = tmp_path / "history.sqlite3"
    saved = save_case(sample_result(), database)

    assert saved["case_id"]
    assert saved["filename"] == "sample.pdf"
    assert saved["risk_score"] == 12

    reopened = get_case(saved["case_id"], database)
    assert reopened["result"]["extraction"]["text"] == "Synthetic test text only."
    assert reopened["risk_level"] == "low"


def test_list_cases_returns_newest_summaries_without_result_payload(tmp_path):
    database = tmp_path / "history.sqlite3"
    first = save_case(sample_result("first.pdf", 10), database)
    second = save_case(sample_result("second.png", 20), database)

    cases = list_cases(database)
    assert {case["case_id"] for case in cases} == {first["case_id"], second["case_id"]}
    assert all("result" not in case for case in cases)
    assert len(list_cases(database, limit=1)) == 1


def test_delete_case_removes_saved_case(tmp_path):
    database = tmp_path / "history.sqlite3"
    saved = save_case(sample_result(), database)

    assert delete_case(saved["case_id"], database) is True
    assert get_case(saved["case_id"], database) is None
    assert delete_case(saved["case_id"], database) is False


@pytest.mark.parametrize("result", [None, {}, {"success": False}])
def test_save_rejects_unsuccessful_or_invalid_results(tmp_path, result):
    with pytest.raises(ValueError):
        save_case(result, tmp_path / "history.sqlite3")


def test_save_rejects_non_json_values_before_writing(tmp_path):
    database = tmp_path / "history.sqlite3"
    result = sample_result()
    result["bad_value"] = object()

    with pytest.raises(TypeError):
        save_case(result, database)
    assert not database.exists()


@pytest.mark.parametrize("limit", [0, -1, True, 1.5])
def test_list_rejects_invalid_limits(tmp_path, limit):
    with pytest.raises(ValueError):
        list_cases(tmp_path / "history.sqlite3", limit=limit)


def test_case_identifier_is_parameterized_and_missing_case_is_safe(tmp_path):
    database = tmp_path / "history.sqlite3"
    assert get_case("' OR 1=1 --", database) is None
    assert delete_case("' OR 1=1 --", database) is False


def test_database_stores_json_result_not_uploaded_file_bytes(tmp_path):
    database = tmp_path / "history.sqlite3"
    saved = save_case(sample_result(), database)

    with sqlite3.connect(database) as connection:
        row = connection.execute(
            "SELECT result_json FROM cases WHERE case_id = ?", (saved["case_id"],)
        ).fetchone()

    assert row is not None
    assert "Synthetic test text only." in row[0]
    assert "file_bytes" not in row[0]
