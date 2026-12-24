"""Load the versioned SQLite schema migration for the local audit store."""

from __future__ import annotations

from pathlib import Path


def load_schema_sql() -> str:
    path = Path(__file__).resolve().parents[1] / "migrations" / "002_audit_store_schema.sql"
    return path.read_text(encoding="utf-8")