"""Real PostgreSQL read adapter for the local pilot Business API (L2).

This adapter extends the accepted explicit-column ``PostgresCatalogReader``
with the WO-04 read methods required by ``StoreWo04Reader``.  It opens only
short-lived READ ONLY transactions through the ``dsbit_business_read`` role on
the isolated local pilot database; all SQL text is fixed and all values are
bound parameters.  No write method is exposed and no in-memory fallback is
implemented here.
"""

from __future__ import annotations

from contextlib import contextmanager
import hashlib
from typing import Any, Iterator, Mapping, Sequence

import psycopg
from psycopg.rows import dict_row

from .models import DocumentArtifact, DocumentRecord, ParserRunRecord
from .pilot_db import PILOT_BUSINESS_READ_ROLE, validate_pilot_database_url
from .business_read.config import REQUIRED_READ_DB_ROLE, validate_read_database_url
from .business_read.postgres_reader import (
    DOCUMENT_COLUMNS,
    VERSION_COLUMNS,
    PostgresCatalogReader,
    _mapping,
    _quoted_columns,
)
from .business_read.wo04_reader import ParserRunIdMapping

# Explicit read-column projections for WO-04.  Only fields needed by the
# frozen WO-04 service projections are selected; internal locators such as
# storage_relpath/source_origin_path/run_metadata are never read.
PARSER_RUN_COLUMNS: tuple[str, ...] = (
    "parser_run_id",
    "version_id",
    "input_source_sha256",
    "run_status",
    "qc_status",
    "parser_version",
    "run_dir",
    "started_at",
    "finished_at",
    "created_at",
)
ARTIFACT_COLUMNS: tuple[str, ...] = (
    "artifact_id",
    "artifact_type",
    "artifact_status",
    "document_id",
    "version_id",
    "parser_run_id",
    "file_size_bytes",
    "media_type",
    "schema_version",
    "record_count",
    "created_by",
    "created_at",
)

DERIVED_PARSER_RUN_ID_NAMESPACE = "LOCAL_PILOT_SYNTHETIC_PARSER_RUN_ID_V1:"


class PilotReadOnlyConnectionProvider:
    """psycopg provider restricted to loopback pilot DB + read-only role."""

    def __init__(self, database_url: str, *, connect_timeout: int = 5) -> None:
        validate_read_database_url(database_url)
        validate_pilot_database_url(database_url, expected_username=PILOT_BUSINESS_READ_ROLE)
        self._database_url = database_url
        self._connect_timeout = int(connect_timeout)

    @contextmanager
    def read_connection(self) -> Iterator[psycopg.Connection]:
        conn = psycopg.connect(
            self._database_url,
            connect_timeout=self._connect_timeout,
            row_factory=dict_row,
        )
        try:
            yield conn
        except Exception:
            try:
                conn.rollback()
            except Exception:
                pass
            raise
        finally:
            try:
                conn.rollback()
            except Exception:
                pass
            conn.close()


class PostgresWo04Reader(PostgresCatalogReader):
    """Explicit-column PostgreSQL reader for API-01..06 and history."""

    def list_documents(self) -> list[DocumentRecord]:
        doc_sql = (
            f"SELECT {_quoted_columns(DOCUMENT_COLUMNS)} "
            "FROM dsbit_admin.documents "
            "ORDER BY created_at ASC, document_id ASC"
        )
        version_sql = (
            f"SELECT {_quoted_columns(VERSION_COLUMNS)} "
            "FROM dsbit_admin.document_versions "
            "ORDER BY registered_at ASC, version_id ASC"
        )
        doc_rows, version_rows = self._fetch_queries([(doc_sql, ()), (version_sql, ())])
        versions_by_document: dict[str, list[dict[str, Any]]] = {}
        for row in version_rows:
            item = dict(row)
            document_id = item.pop("document_id")
            versions_by_document.setdefault(str(document_id), []).append(item)
        records: list[DocumentRecord] = []
        for row in doc_rows:
            payload = dict(row)
            payload["versions"] = versions_by_document.get(str(payload["document_id"]), [])
            records.append(DocumentRecord.model_validate(payload))
        return records

    def get_parser_run(self, parser_run_id: str) -> ParserRunRecord | None:
        sql = (
            f"SELECT {_quoted_columns(PARSER_RUN_COLUMNS)} "
            "FROM dsbit_admin.parser_runs WHERE parser_run_id = %s"
        )
        rows = self._fetch_all(sql, (parser_run_id,))
        if not rows:
            return None
        return ParserRunRecord.model_validate(dict(rows[0]))

    def list_parser_runs(self, version_id: str | None = None) -> list[ParserRunRecord]:
        sql = f"SELECT {_quoted_columns(PARSER_RUN_COLUMNS)} FROM dsbit_admin.parser_runs"
        params: list[Any] = []
        if version_id is not None:
            sql += " WHERE version_id = %s"
            params.append(version_id)
        sql += " ORDER BY created_at ASC, parser_run_id ASC"
        return [ParserRunRecord.model_validate(dict(row)) for row in self._fetch_all(sql, params)]

    def list_artifacts(
        self,
        document_id: str | None = None,
        version_id: str | None = None,
        parser_run_id: str | None = None,
    ) -> list[DocumentArtifact]:
        sql = f"SELECT {_quoted_columns(ARTIFACT_COLUMNS)} FROM dsbit_admin.document_artifacts"
        clauses: list[str] = []
        params: list[Any] = []
        if document_id is not None:
            clauses.append("document_id = %s")
            params.append(document_id)
        if version_id is not None:
            clauses.append("version_id = %s")
            params.append(version_id)
        if parser_run_id is not None:
            clauses.append("parser_run_id = %s")
            params.append(parser_run_id)
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
        sql += " ORDER BY created_at ASC, artifact_type ASC, artifact_id ASC"
        return [DocumentArtifact.model_validate(dict(row)) for row in self._fetch_all(sql, params)]


class DeterministicParserRunIdMapping(ParserRunIdMapping):
    """Local-pilot-only deterministic external ParserRun ID mapping.

    The mapping is derived from the internal ParserRun ID with SHA-256 and is
    never persisted or returned by the Admin API.  ``to_internal`` only
    resolves IDs of parser runs actually present in the injected reader, so an
    unrelated/forged external ID never maps to a visible run.
    """

    def __init__(self, list_runs: Any) -> None:
        ParserRunIdMapping.__init__(self, {})
        self._list_runs = list_runs

    @staticmethod
    def external_id_for(internal_id: str) -> str:
        digest = hashlib.sha256(
            (DERIVED_PARSER_RUN_ID_NAMESPACE + internal_id).encode("utf-8")
        ).hexdigest()
        return "pr_" + digest[:32]

    def _pairs(self) -> dict[str, str]:
        pairs: dict[str, str] = {}
        for run in self._list_runs():
            pairs[self.external_id_for(run.parser_run_id)] = run.parser_run_id
        return pairs

    def to_internal(self, external_id: str) -> str | None:
        return self._pairs().get(external_id)

    def to_external(self, internal_id: str) -> str | None:
        for external, internal in self._pairs().items():
            if internal == internal_id:
                return external
        return None

    def __len__(self) -> int:
        return len(self._pairs())
