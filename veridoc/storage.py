"""Local SQLite persistence for completed VERIDOC analysis cases.

Only structured analysis results are stored. Original uploaded document bytes are
never copied into the case database.
"""

from __future__ import annotations

import json
import os
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


DEFAULT_DATABASE_PATH = "data/veridoc_cases.sqlite3"
_SCHEMA = """
CREATE TABLE IF NOT EXISTS cases (
    case_id TEXT PRIMARY KEY,
    filename TEXT NOT NULL,
    file_type TEXT NOT NULL,
    created_at TEXT NOT NULL,
    risk_score INTEGER,
    risk_level TEXT NOT NULL,
    result_json TEXT NOT NULL,
    schema_version INTEGER NOT NULL DEFAULT 1
);
CREATE INDEX IF NOT EXISTS idx_cases_created_at
    ON cases(created_at DESC, case_id DESC);
"""


def _database_path(db_path: str | os.PathLike[str] | None = None) -> str:
    value = str(db_path) if db_path is not None else os.getenv(
        "VERIDOC_DB_PATH", DEFAULT_DATABASE_PATH
    )
    if value == ":memory:":
        raise ValueError("Use a file-backed SQLite path for persistent case history.")
    path = Path(value).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    return str(path)


def _connect(db_path: str | os.PathLike[str] | None = None) -> sqlite3.Connection:
    connection = sqlite3.connect(_database_path(db_path), timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(_SCHEMA)
    return connection


def save_case(
    result: dict[str, Any],
    db_path: str | os.PathLike[str] | None = None,
) -> dict[str, Any]:
    """Persist a successful analysis result and return its compact case record."""
    if not isinstance(result, dict) or result.get("success") is not True:
        raise ValueError("Only successful VERIDOC analysis results can be saved.")

    document = result.get("document")
    if not isinstance(document, dict):
        raise ValueError("Analysis result is missing document metadata.")
    filename = document.get("filename")
    file_type = document.get("file_type")
    if not isinstance(filename, str) or not filename.strip():
        raise ValueError("Analysis result is missing a valid filename.")
    if not isinstance(file_type, str) or not file_type.strip():
        raise ValueError("Analysis result is missing a valid file type.")

    risk = result.get("risk_assessment") or {}
    score = risk.get("score")
    if isinstance(score, bool) or (score is not None and not isinstance(score, int)):
        raise ValueError("Risk score must be an integer or null.")
    level = risk.get("level", "unknown")
    if not isinstance(level, str):
        raise ValueError("Risk level must be a string.")

    # Validate JSON serializability before opening a write transaction.
    serialized = json.dumps(result, ensure_ascii=False, allow_nan=False)
    case = {
        "case_id": str(uuid.uuid4()),
        "filename": filename.strip(),
        "file_type": file_type.strip(),
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "risk_score": score,
        "risk_level": level,
    }

    connection = _connect(db_path)
    try:
        with connection:
            connection.execute(
                """
                INSERT INTO cases
                    (case_id, filename, file_type, created_at, risk_score,
                     risk_level, result_json, schema_version)
                VALUES (?, ?, ?, ?, ?, ?, ?, 1)
                """,
                (
                    case["case_id"], case["filename"], case["file_type"],
                    case["created_at"], case["risk_score"], case["risk_level"],
                    serialized,
                ),
            )
    finally:
        connection.close()
    return case


def list_cases(
    db_path: str | os.PathLike[str] | None = None,
    limit: int = 100,
) -> list[dict[str, Any]]:
    """Return newest case summaries without loading full result payloads."""
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError("limit must be a positive integer")
    connection = _connect(db_path)
    try:
        rows = connection.execute(
            """
            SELECT case_id, filename, file_type, created_at, risk_score, risk_level
            FROM cases
            ORDER BY created_at DESC, case_id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


def get_case(
    case_id: str,
    db_path: str | os.PathLike[str] | None = None,
) -> dict[str, Any] | None:
    """Load one case summary and its structured analysis result."""
    if not isinstance(case_id, str) or not case_id.strip():
        raise ValueError("case_id must be a non-empty string")
    connection = _connect(db_path)
    try:
        row = connection.execute(
            """
            SELECT case_id, filename, file_type, created_at, risk_score,
                   risk_level, result_json
            FROM cases WHERE case_id = ?
            """,
            (case_id,),
        ).fetchone()
        if row is None:
            return None
        case = dict(row)
        case["result"] = json.loads(case.pop("result_json"))
        return case
    finally:
        connection.close()


def delete_case(
    case_id: str,
    db_path: str | os.PathLike[str] | None = None,
) -> bool:
    """Delete one saved case; return False when it does not exist."""
    if not isinstance(case_id, str) or not case_id.strip():
        raise ValueError("case_id must be a non-empty string")
    connection = _connect(db_path)
    try:
        with connection:
            cursor = connection.execute(
                "DELETE FROM cases WHERE case_id = ?", (case_id,)
            )
        return cursor.rowcount > 0
    finally:
        connection.close()
