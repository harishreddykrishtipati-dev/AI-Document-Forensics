"""Streamlit entry-point smoke tests using Streamlit's in-process AppTest."""

from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_dashboard_starts_without_upload_or_optional_ai_credentials(tmp_path, monkeypatch):
    database = tmp_path / "dashboard-cases.sqlite3"
    monkeypatch.setenv("VERIDOC_DB_PATH", str(database))
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GEMMA_API_KEY", raising=False)

    app_path = Path(__file__).resolve().parents[1] / "app.py"
    app = AppTest.from_file(str(app_path)).run()

    assert not app.exception
    assert len(app.get("file_uploader")) == 1
    assert database.exists()
