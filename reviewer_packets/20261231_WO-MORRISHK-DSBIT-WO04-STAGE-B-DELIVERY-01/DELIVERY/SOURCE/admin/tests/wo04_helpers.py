"""Synthetic in-memory fixtures for WO-04 local API tests.

No database, network identity provider, real credential or production data is
used.  All identifiers, warnings and artifact metadata are synthetic.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient

from dsbit_admin.business_api_v1_local_auth import LocalSyntheticTokenVerifier
from dsbit_admin.business_api_v1_local_wo04 import create_wo04_local_app
from dsbit_admin.business_read.audit import MemoryReadAuditSink
from dsbit_admin.business_read.config import BusinessReadSettings
from dsbit_admin.business_read.wo04_reader import ParserRunIdMapping
from dsbit_admin.business_read.wo04_service import ParserRunArtifactReadService
from dsbit_admin.enums import DocumentVersionState, LifecycleStage, RelationRole
from dsbit_admin.models import DocumentArtifact, DocumentVersion, ParserRunRecord
from dsbit_admin.store import InMemoryAdminStore
from wo03_s1_helpers import make_read_settings, seed_document, seed_link, seed_product

VALID_MANIFEST_SHA = "b" * 64


def ext(ch: str) -> str:
    return "pr_" + ch * 32


EXT_IDS: dict[str, str] = {
    "current_pass_warn": ext("1"),
    "current_pass": ext("2"),
    "current_failed": ext("3"),
    "current_running": ext("4"),
    "current_no_qc": ext("5"),
    "hist_1": ext("6"),
    "hist_2": ext("7"),
    "arch": ext("8"),
    "hidden": ext("9"),
    "unlinked": ext("a"),
    "current_other": ext("b"),
    "hist_failed_nullstart": ext("c"),
    "hist_emptywarn": ext("d"),
    "bad_assoc": ext("e"),
}

INTERNAL_IDS: dict[str, str] = {
    "current_pass_warn": "ar-current-pass-warn",
    "current_pass": "ar-current-pass",
    "current_failed": "ar-current-failed",
    "current_running": "ar-current-running",
    "current_no_qc": "ar-current-no-qc",
    "hist_1": "ar-hist-1",
    "hist_2": "ar-hist-2",
    "arch": "ar-arch-1",
    "hidden": "ar-hidden-1",
    "unlinked": "ar-unlinked-1",
    "current_other": "ar-current-other",
    "hist_failed_nullstart": "ar-hist-failed-nullstart",
    "hist_emptywarn": "ar-hist-emptywarn",
    "bad_assoc": "ar-bad-assoc",
}

DEFAULT_MAPPING: dict[str, str] = {
    EXT_IDS[key]: INTERNAL_IDS[key]
    for key in (
        "current_pass_warn",
        "current_pass",
        "current_failed",
        "current_running",
        "current_no_qc",
        "hist_1",
        "hist_2",
        "arch",
        "hidden",
        "unlinked",
        "current_other",
        "hist_failed_nullstart",
        "hist_emptywarn",
        "bad_assoc",
    )
}

WO04_TOKEN_CLAIMS: dict[str, dict[str, Any]] = {
    "front-full": {
        "azp": "front-bff-client",
        "scope": "product.catalog.read product.document.read product.artifact.read",
        "sub": "synthetic-user-front",
    },
    "front-document": {
        "azp": "front-bff-client",
        "scope": "product.document.read",
        "sub": "synthetic-user-front",
    },
    "front-artifact": {
        "azp": "front-bff-client",
        "scope": "product.artifact.read",
        "sub": "synthetic-user-front",
    },
    "front-v4": {
        "azp": "front-bff-client",
        "scope": "product.read",
        "sub": "synthetic-user-front",
    },
    "front-wildcard": {
        "azp": "front-bff-client",
        "scope": "product.catalog.* product.document.* product.artifact.*",
        "sub": "synthetic-user-front",
    },
    "front-forged-admin": {
        "azp": "front-bff-client",
        "scope": "product.catalog.read product.document.read product.artifact.read",
        "sub": "synthetic-user-front",
        "role": "admin",
        "purpose": "ADMIN_BFF",
        "isolation": "ADMIN_BFF",
        "is_admin_client_verified": True,
    },
    "admin-full": {
        "azp": "admin-bff-client",
        "scope": "product.catalog.read product.document.read product.artifact.read",
        "sub": "synthetic-admin-bff",
        "purpose": "BFF",
    },
    "admin-document": {
        "azp": "admin-bff-client",
        "scope": "product.document.read",
        "sub": "synthetic-admin-bff",
    },
    "admin-artifact": {
        "azp": "admin-bff-client",
        "scope": "product.artifact.read product.document.read",
        "sub": "synthetic-admin-bff",
    },
    "admin-v4": {
        "azp": "admin-bff-client",
        "scope": "product.read",
        "sub": "synthetic-admin-bff",
    },
    "non-allowlisted-admin": {
        "azp": "other-admin-client",
        "scope": "product.catalog.read product.document.read product.artifact.read",
        "sub": "synthetic-other-admin",
    },
    "missing-azp": {
        "scope": "product.catalog.read product.document.read product.artifact.read",
        "sub": "synthetic-no-client",
    },
    "expired-admin": {
        "azp": "admin-bff-client",
        "scope": "product.document.read product.artifact.read",
        "sub": "synthetic-admin-bff",
        "exp": 1,
    },
}


def auth_header(token: str = "front-full") -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _dt(year: int, month: int, day: int, hour: int, minute: int = 0, second: int = 0) -> datetime:
    return datetime(year, month, day, hour, minute, second, tzinfo=timezone.utc)


def _version(
    version_id: str,
    document_version: str,
    state: DocumentVersionState,
    registered_at: datetime,
    changed_at: datetime,
    *,
    archived: bool = False,
) -> DocumentVersion:
    return DocumentVersion(
        version_id=version_id,
        document_version=document_version,
        file_sha256="c" * 64,
        version_state=state,
        is_archived=archived,
        source_file="C:\\synthetic\\internal\\source.pdf",
        parse_status="COMPLETED",
        qc_status="PASS",
        current_parser_run_id="INTERNAL_CURRENT_RUN_ID_MUST_NOT_LEAK",
        registered_at=registered_at,
        changed_at=changed_at,
    )


def _run(
    run_id: str,
    version_id: str,
    *,
    status: str = "COMPLETED",
    qc_status: str | None = "PASS",
    warnings: list[Any] | None = None,
    manifest_sha: str | None = VALID_MANIFEST_SHA,
    parser_version: str | None = "parser-syn-2.0",
    started_at: datetime | None = None,
    finished_at: datetime | None = None,
    created_at: datetime | None = None,
    **overrides: Any,
) -> ParserRunRecord:
    fields: dict[str, Any] = {
        "parser_run_id": run_id,
        "version_id": version_id,
        "input_source_sha256": "f" * 64,
        "run_status": status,
        "failed_stage": "parse" if status == "FAILED" else None,
        "qc_status": qc_status,
        "parser_callable": "synthetic.parser:parse",
        "parser_version": parser_version,
        "parser_implementation_commit": "INTERNAL_PARSER_COMMIT_MUST_NOT_LEAK",
        "parser_fingerprint": "INTERNAL_PARSER_FINGERPRINT_MUST_NOT_LEAK",
        "parser_fingerprint_lf_normalized": "INTERNAL_PARSER_FP_LF_MUST_NOT_LEAK",
        "requested_mpn": "INTERNAL_REQUESTED_MPN_MUST_NOT_LEAK",
        "page_count": 99,
        "table_count": 3,
        "candidate_count": 7,
        "evidence_count": 5,
        "quarantined_parameter_count": 1,
        "formal_parameter_count": 2,
        "run_dir": "C:\\synthetic\\internal\\runs\\" + run_id,
        "run_manifest_relpath": "internal/run_manifest.json",
        "run_manifest_sha256": manifest_sha,
        "parse_result_relpath": "internal/parse_result.json",
        "qc_report_relpath": "internal/qc_report.json",
        "warnings": [] if warnings is None else warnings,
        "error_code": "RAW_ERROR_CODE_MUST_NOT_LEAK" if status == "FAILED" else None,
        "error_message": "RAW_ERROR_MESSAGE_MUST_NOT_LEAK" if status == "FAILED" else None,
        "started_at": started_at,
        "finished_at": finished_at,
        "created_at": created_at or _dt(2026, 12, 30, 0, 0),
        "run_metadata": {"internal": "RUN_METADATA_MUST_NOT_LEAK"},
    }
    fields.update(overrides)
    return ParserRunRecord(**fields)


def _artifact(
    artifact_id: str,
    artifact_type: str,
    artifact_status: str,
    parser_run_id: str | None,
    document_id: str,
    version_id: str,
    created_at: datetime,
    *,
    file_size_bytes: int | None = None,
    media_type: str | None = None,
    schema_version: str | None = None,
    record_count: int | None = None,
    suffix: str = "",
) -> DocumentArtifact:
    suffix_value = suffix or artifact_id
    return DocumentArtifact(
        artifact_id=artifact_id,
        file_id=f"FILE-{suffix_value}",
        artifact_type=artifact_type,
        artifact_status=artifact_status,
        document_id=document_id,
        version_id=version_id,
        parser_run_id=parser_run_id,
        source_artifact_id=f"SRC-ART-{suffix_value}",
        original_filename="INTERNAL_FILENAME_MUST_NOT_LEAK.pdf",
        source_relpath=f"synthetic/source/{suffix_value}",
        source_origin_path=f"C:\\internal\\origin\\{suffix_value}",
        storage_relpath=f"synthetic/storage/{suffix_value}",
        file_sha256="d" * 64,
        file_size_bytes=file_size_bytes,
        media_type=media_type,
        schema_version=schema_version,
        record_count=record_count,
        created_by="SENSITIVE_CREATED_BY_MUST_NOT_LEAK",
        created_at=created_at,
    )


def seed_wo04_dataset(store: InMemoryAdminStore) -> None:
    """Seed visible/hidden/detached documents, runs and six artifact types."""

    seed_product(store, product_id="PRD-A", brand="SYN-ABC", mpn="SYN-ABC-123")
    seed_product(
        store,
        product_id="PRD-HIDDEN",
        lifecycle=LifecycleStage.L5,
        brand="SYN-HIDDEN",
        mpn="SYN-HIDDEN-123",
    )

    seed_document(
        store,
        document_id="DOC-PRI",
        title="Synthetic WO-04 primary document",
        versions=[
            _version(
                "VER-CURRENT",
                "v3",
                DocumentVersionState.VALID,
                _dt(2026, 12, 30, 8, 0),
                _dt(2026, 12, 30, 8, 5),
            ),
            _version(
                "VER-HIST",
                "v2",
                DocumentVersionState.SUPERSEDED,
                _dt(2026, 12, 29, 8, 0),
                _dt(2026, 12, 30, 8, 0),
            ),
            _version(
                "VER-ARCH",
                "v1",
                DocumentVersionState.WITHDRAWN,
                _dt(2026, 12, 28, 8, 0),
                _dt(2026, 12, 29, 8, 0),
                archived=True,
            ),
        ],
        current_version_id="VER-CURRENT",
    )
    seed_document(
        store,
        document_id="DOC-SUP",
        title="Synthetic WO-04 supporting document",
        versions=[
            _version(
                "VER-SUP-CURRENT",
                "v1",
                DocumentVersionState.VALID,
                _dt(2026, 12, 30, 8, 0),
                _dt(2026, 12, 30, 8, 5),
            ),
            _version(
                "VER-UNMAPPED",
                "v0",
                DocumentVersionState.REGISTERED,
                _dt(2026, 12, 29, 8, 0),
                _dt(2026, 12, 29, 8, 5),
            ),
        ],
        current_version_id="VER-SUP-CURRENT",
    )
    seed_document(
        store,
        document_id="DOC-HIDDEN",
        title="Synthetic hidden document",
        versions=[
            _version(
                "VER-HIDDEN",
                "v1",
                DocumentVersionState.VALID,
                _dt(2026, 12, 30, 8, 0),
                _dt(2026, 12, 30, 8, 5),
            )
        ],
        current_version_id="VER-HIDDEN",
    )
    seed_document(
        store,
        document_id="DOC-UNLINKED",
        title="Synthetic detached document",
        versions=[
            _version(
                "VER-UNLINKED",
                "v1",
                DocumentVersionState.VALID,
                _dt(2026, 12, 30, 8, 0),
                _dt(2026, 12, 30, 8, 5),
            )
        ],
        current_version_id="VER-UNLINKED",
    )
    seed_link(
        store,
        link_id="LNK-WO04-PRI",
        product_id="PRD-A",
        document_id="DOC-PRI",
        role=RelationRole.PRIMARY,
    )
    seed_link(
        store,
        link_id="LNK-WO04-SUP",
        product_id="PRD-A",
        document_id="DOC-SUP",
        role=RelationRole.SUPPORTING,
    )
    seed_link(
        store,
        link_id="LNK-WO04-HIDDEN",
        product_id="PRD-HIDDEN",
        document_id="DOC-HIDDEN",
        role=RelationRole.PRIMARY,
    )
    seed_link(
        store,
        link_id="LNK-WO04-UNLINKED",
        product_id="PRD-A",
        document_id="DOC-UNLINKED",
        role=RelationRole.SUPPORTING,
        unlinked_at=_dt(2026, 12, 30, 9, 0),
        unlinked_by="synthetic-admin",
        unlink_reason="synthetic historical unlink",
    )

    # Runs on the current valid version (at most one RUNNING/QUEUED is allowed
    # by the synthetic store).
    runs = [
        _run(
            INTERNAL_IDS["current_pass_warn"],
            "VER-CURRENT",
            status="COMPLETED",
            qc_status="PASS_WITH_WARNINGS",
            warnings=[{"code": "RAW_WARNING_CODE", "message": "RAW_WARNING_MESSAGE_MUST_NOT_LEAK"}],
            parser_version="parser-syn-2.0",
            started_at=_dt(2026, 12, 30, 10, 0),
            finished_at=_dt(2026, 12, 30, 10, 5),
            created_at=_dt(2026, 12, 30, 10, 0),
        ),
        _run(
            INTERNAL_IDS["current_pass"],
            "VER-CURRENT",
            status="COMPLETED",
            qc_status="PASS",
            warnings=[],
            parser_version="parser-syn-2.0",
            started_at=_dt(2026, 12, 30, 11, 0),
            finished_at=_dt(2026, 12, 30, 11, 2),
            created_at=_dt(2026, 12, 30, 11, 0),
        ),
        _run(
            INTERNAL_IDS["current_failed"],
            "VER-CURRENT",
            status="FAILED",
            qc_status=None,
            warnings=[],
            manifest_sha=None,
            parser_version="parser-syn-2.0",
            started_at=None,
            finished_at=None,
            created_at=_dt(2026, 12, 30, 7, 0),
        ),
        _run(
            INTERNAL_IDS["current_running"],
            "VER-CURRENT",
            status="RUNNING",
            qc_status=None,
            warnings=[],
            manifest_sha=None,
            parser_version=None,
            started_at=_dt(2026, 12, 30, 12, 0),
            finished_at=None,
            created_at=_dt(2026, 12, 30, 12, 0),
        ),
        _run(
            INTERNAL_IDS["current_no_qc"],
            "VER-CURRENT",
            status="COMPLETED",
            qc_status=None,
            warnings=[],
            manifest_sha=VALID_MANIFEST_SHA,
            parser_version=None,
            started_at=_dt(2026, 12, 30, 9, 0),
            finished_at=_dt(2026, 12, 30, 9, 2),
            created_at=_dt(2026, 12, 30, 9, 0),
        ),
        _run(
            INTERNAL_IDS["current_other"],
            "VER-CURRENT",
            status="COMPLETED",
            qc_status="PASS",
            warnings=[],
            started_at=_dt(2026, 12, 30, 8, 0),
            finished_at=_dt(2026, 12, 30, 8, 1),
            created_at=_dt(2026, 12, 30, 8, 0),
        ),
        _run(
            INTERNAL_IDS["bad_assoc"],
            "VER-CURRENT",
            status="COMPLETED",
            qc_status="PASS",
            warnings=[],
            started_at=_dt(2026, 12, 30, 6, 0),
            finished_at=_dt(2026, 12, 30, 6, 1),
            created_at=_dt(2026, 12, 30, 6, 0),
        ),
        # Historical version runs (Admin BFF only).
        _run(
            INTERNAL_IDS["hist_1"],
            "VER-HIST",
            status="COMPLETED",
            qc_status="PASS_WITH_WARNINGS",
            warnings=[{"raw": "HIST_RAW_WARNING_MUST_NOT_LEAK"}],
            manifest_sha=None,
            parser_version="parser-syn-1.5",
            started_at=_dt(2026, 12, 29, 10, 0),
            finished_at=_dt(2026, 12, 29, 10, 3),
            created_at=_dt(2026, 12, 29, 10, 0),
        ),
        _run(
            INTERNAL_IDS["hist_2"],
            "VER-HIST",
            status="COMPLETED",
            qc_status="PASS",
            warnings=[],
            parser_version="parser-syn-1.5",
            started_at=_dt(2026, 12, 29, 10, 0),
            finished_at=_dt(2026, 12, 29, 10, 1),
            created_at=_dt(2026, 12, 29, 10, 0),
        ),
        _run(
            INTERNAL_IDS["hist_emptywarn"],
            "VER-HIST",
            status="COMPLETED",
            qc_status="PASS_WITH_WARNINGS",
            warnings=[],
            manifest_sha=VALID_MANIFEST_SHA,
            parser_version="parser-syn-1.5",
            started_at=_dt(2026, 12, 29, 9, 0),
            finished_at=_dt(2026, 12, 29, 9, 2),
            created_at=_dt(2026, 12, 29, 9, 0),
        ),
        _run(
            INTERNAL_IDS["hist_failed_nullstart"],
            "VER-HIST",
            status="FAILED",
            qc_status=None,
            warnings=[],
            manifest_sha=None,
            parser_version="parser-syn-1.0",
            started_at=None,
            finished_at=None,
            created_at=_dt(2026, 12, 29, 8, 0),
        ),
        _run(
            INTERNAL_IDS["arch"],
            "VER-ARCH",
            status="COMPLETED",
            qc_status="PASS",
            warnings=[],
            started_at=_dt(2026, 12, 28, 10, 0),
            finished_at=_dt(2026, 12, 28, 10, 1),
            created_at=_dt(2026, 12, 28, 10, 0),
        ),
        _run(
            INTERNAL_IDS["hidden"],
            "VER-HIDDEN",
            status="COMPLETED",
            qc_status="PASS",
            warnings=[],
            started_at=_dt(2026, 12, 30, 10, 0),
            finished_at=_dt(2026, 12, 30, 10, 1),
            created_at=_dt(2026, 12, 30, 10, 0),
        ),
        _run(
            INTERNAL_IDS["unlinked"],
            "VER-UNLINKED",
            status="COMPLETED",
            qc_status="PASS",
            warnings=[],
            started_at=_dt(2026, 12, 30, 10, 0),
            finished_at=_dt(2026, 12, 30, 10, 1),
            created_at=_dt(2026, 12, 30, 10, 0),
        ),
        _run(
            "ar-unmapped-1",
            "VER-UNMAPPED",
            status="COMPLETED",
            qc_status="PASS",
            warnings=[],
            started_at=_dt(2026, 12, 29, 12, 0),
            finished_at=_dt(2026, 12, 29, 12, 1),
            created_at=_dt(2026, 12, 29, 12, 0),
        ),
    ]
    for run in runs:
        store.insert_parser_run(run)

    target_run_id = INTERNAL_IDS["current_pass_warn"]
    artifacts = [
        _artifact(
            "ART-1", "SOURCE_PDF", "REGISTERED", target_run_id,
            "DOC-PRI", "VER-CURRENT", _dt(2026, 12, 30, 10, 0),
            file_size_bytes=100, media_type="application/pdf",
            schema_version="source-v1", record_count=None,
        ),
        _artifact(
            "ART-2", "DERIVED_PDF", "NOT_PRODUCED_BY_STAGE_B1", target_run_id,
            "DOC-PRI", "VER-CURRENT", _dt(2026, 12, 30, 10, 0),
            file_size_bytes=None, media_type=None,
            schema_version=None, record_count=None,
        ),
        _artifact(
            "ART-3", "PARSE_JSON", "REGISTERED", target_run_id,
            "DOC-PRI", "VER-CURRENT", _dt(2026, 12, 30, 10, 1),
            file_size_bytes=2048, media_type="application/json",
            schema_version="parse-v1", record_count=42,
        ),
        _artifact(
            "ART-4", "PARSE_PARQUET", "REGISTERED", target_run_id,
            "DOC-PRI", "VER-CURRENT", _dt(2026, 12, 30, 10, 2),
            file_size_bytes=4096, media_type="application/vnd.apache.parquet",
            schema_version="parquet-v1", record_count=7,
        ),
        _artifact(
            "ART-5", "QC_REPORT", "REGISTERED", target_run_id,
            "DOC-PRI", "VER-CURRENT", _dt(2026, 12, 30, 10, 3),
            file_size_bytes=512, media_type="application/json",
            schema_version="qc-v1", record_count=None,
        ),
        _artifact(
            "ART-6", "RUN_MANIFEST", "REGISTERED", target_run_id,
            "DOC-PRI", "VER-CURRENT", _dt(2026, 12, 30, 10, 4),
            file_size_bytes=256, media_type="application/json",
            schema_version="manifest-v1", record_count=None,
        ),
        # Version-level artifact (parser_run_id null) must never enter API-06.
        _artifact(
            "ART-VERSION-NULL", "PARSE_PARQUET", "REGISTERED", None,
            "DOC-PRI", "VER-CURRENT", _dt(2026, 12, 30, 10, 0),
            file_size_bytes=1024, media_type="application/vnd.apache.parquet",
            schema_version="parquet-v1", record_count=0,
            suffix="VERSION-NULL",
        ),
        # Artifact belonging to another Run on the same version must be excluded.
        _artifact(
            "ART-CURRENT-OTHER", "PARSE_JSON", "REGISTERED", INTERNAL_IDS["current_other"],
            "DOC-PRI", "VER-CURRENT", _dt(2026, 12, 30, 10, 1),
            file_size_bytes=777, media_type="application/json",
            schema_version="parse-v1", record_count=3,
            suffix="CURRENT-OTHER",
        ),
        # Inconsistent association for API-06 fail-closed 503 test.
        _artifact(
            "ART-BAD-ASSOC", "PARSE_JSON", "REGISTERED", INTERNAL_IDS["bad_assoc"],
            "DOC-HIDDEN", "VER-HIDDEN", _dt(2026, 12, 30, 6, 0),
            file_size_bytes=123, media_type="application/json",
            schema_version="parse-v1", record_count=1,
            suffix="BAD-ASSOC",
        ),
        # Historical and archived version artifacts for Admin vs normal BFF.
        _artifact(
            "ART-HIST-1", "PARSE_JSON", "REGISTERED", INTERNAL_IDS["hist_1"],
            "DOC-PRI", "VER-HIST", _dt(2026, 12, 29, 10, 0),
            file_size_bytes=333, media_type="application/json",
            schema_version="parse-v1", record_count=9,
            suffix="HIST-1",
        ),
        _artifact(
            "ART-ARCH-1", "DERIVED_PDF", "NOT_PRODUCED", INTERNAL_IDS["arch"],
            "DOC-PRI", "VER-ARCH", _dt(2026, 12, 28, 10, 0),
            file_size_bytes=None, media_type=None,
            schema_version=None, record_count=None,
            suffix="ARCH-1",
        ),
    ]
    for artifact in artifacts:
        store.insert_artifact(artifact)


@dataclass
class Wo04App:
    client: TestClient
    service: ParserRunArtifactReadService
    audit: MemoryReadAuditSink
    settings: BusinessReadSettings
    verifier: LocalSyntheticTokenVerifier
    store: InMemoryAdminStore


def make_wo04_app(
    store: InMemoryAdminStore,
    tmp_path: Path,
    *,
    mapping: ParserRunIdMapping | dict[str, str] | None = None,
) -> Wo04App:
    settings = make_read_settings(tmp_path)
    audit = MemoryReadAuditSink()
    service = ParserRunArtifactReadService(
        store,
        settings,
        mapping if mapping is not None else DEFAULT_MAPPING,
        audit_sink=audit,
    )
    verifier = LocalSyntheticTokenVerifier(WO04_TOKEN_CLAIMS, now=lambda: 1_800_000_000.0)
    app = create_wo04_local_app(
        service=service,
        settings=settings,
        token_verifier=verifier,
    )
    client = TestClient(app, raise_server_exceptions=False)
    return Wo04App(
        client=client,
        service=service,
        audit=audit,
        settings=settings,
        verifier=verifier,
        store=store,
    )
