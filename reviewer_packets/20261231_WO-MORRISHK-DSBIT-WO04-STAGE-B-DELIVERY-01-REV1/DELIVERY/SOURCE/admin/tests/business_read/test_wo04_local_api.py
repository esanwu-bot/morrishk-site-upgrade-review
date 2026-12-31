"""WO-04 stage B local contract tests (synthetic, in-memory only).

These tests exercise API-05, API-06 and the Admin-BFF ParserRun history list
through the local synthetic HTTP adapter.  They do not connect to any real
database, identity provider or network service.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from dsbit_admin.business_read.errors import DependencyUnavailableError
from dsbit_admin.business_read.models import CallerContext
from dsbit_admin.business_read.wo04_reader import ParserRunIdMapping
from dsbit_admin.business_read.wo04_service import ParserRunArtifactReadService
from dsbit_admin.store import InMemoryAdminStore
from wo04_helpers import (
    DEFAULT_MAPPING,
    EXT_IDS,
    INTERNAL_IDS,
    VALID_MANIFEST_SHA,
    auth_header,
    make_wo04_app,
    seed_wo04_dataset,
)

RUN_KEYS = {
    "parser_run_id",
    "document_id",
    "version_id",
    "run_status",
    "parser_version",
    "started_at",
    "finished_at",
    "qc_summary",
}
HISTORY_ITEM_KEYS = {
    "parser_run_id",
    "version_id",
    "run_status",
    "parser_version",
    "started_at",
    "finished_at",
    "qc_summary",
}
ARTIFACT_KEYS = {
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
    "created_at",
}
ENVELOPE_KEYS = {"items", "page"}
PAGE_KEYS = {"limit", "has_more", "next_cursor"}
QC_KEYS = {"status", "warning_count", "warnings"}
SENSITIVE_MARKERS = (
    "RAW_WARNING_MESSAGE_MUST_NOT_LEAK",
    "HIST_RAW_WARNING_MUST_NOT_LEAK",
    "RAW_ERROR_MESSAGE_MUST_NOT_LEAK",
    "RAW_ERROR_CODE_MUST_NOT_LEAK",
    "RUN_METADATA_MUST_NOT_LEAK",
    "INTERNAL_REQUESTED_MPN_MUST_NOT_LEAK",
    "INTERNAL_PARSER_COMMIT_MUST_NOT_LEAK",
    "INTERNAL_PARSER_FINGERPRINT_MUST_NOT_LEAK",
    "INTERNAL_FILENAME_MUST_NOT_LEAK",
    "SENSITIVE_CREATED_BY_MUST_NOT_LEAK",
    "INTERNAL_CURRENT_RUN_ID_MUST_NOT_LEAK",
    "RUN_METADATA_MUST_NOT_LEAK",
)


@pytest.fixture
def store() -> InMemoryAdminStore:
    s = InMemoryAdminStore()
    seed_wo04_dataset(s)
    return s


@pytest.fixture
def app(store: InMemoryAdminStore, tmp_path: Path):
    return make_wo04_app(store, tmp_path)


def _store_snapshot(store: InMemoryAdminStore) -> str:
    snapshot = store._snapshot()
    return json.dumps(snapshot, default=lambda obj: obj.model_dump(mode="json"), sort_keys=True, ensure_ascii=False)


def _assert_error_response(
    response,
    status: int,
    code: str,
    *,
    expect_challenge: bool = False,
    challenge_scope: str | None = None,
) -> dict:
    assert response.status_code == status, response.text
    body = response.json()
    assert set(body) == {"error"}
    assert set(body["error"]) == {"code", "message", "correlation_id"}
    assert body["error"]["code"] == code
    assert response.headers["Cache-Control"] == "private, no-store"
    assert response.headers["X-Correlation-ID"] == body["error"]["correlation_id"]
    if expect_challenge:
        assert "WWW-Authenticate" in response.headers
        if challenge_scope is not None:
            assert challenge_scope in response.headers["WWW-Authenticate"]
    else:
        assert "WWW-Authenticate" not in response.headers
    return body


def _assert_no_sensitive(payload: dict | str) -> None:
    text = payload if isinstance(payload, str) else json.dumps(payload, ensure_ascii=False)
    for marker in SENSITIVE_MARKERS:
        assert marker not in text
    for internal_key, internal_id in INTERNAL_IDS.items():
        assert internal_id not in text, f"internal id leaked for {internal_key}"
    assert "ar-" not in text


def _assert_envelope(body: dict) -> None:
    assert set(body) == ENVELOPE_KEYS
    assert set(body["page"]) == PAGE_KEYS
    assert isinstance(body["items"], list)


class _SloppyArtifactReader:
    """Reader that ignores parser_run_id filtering to verify service exclusion."""

    def __init__(self, inner: InMemoryAdminStore) -> None:
        self._inner = inner

    def __getattr__(self, name: str):
        return getattr(self._inner, name)

    def list_artifacts(self, document_id=None, version_id=None, parser_run_id=None):
        # Deliberately ignore parser_run_id to simulate an overly broad reader.
        return self._inner.list_artifacts(document_id=document_id, version_id=version_id)


# ------------------------------------------------------------------ API-05
def test_api05_projection_field_whitelist_and_qc_fail_closed(app):
    response = app.client.get(
        f"/parser-runs/{EXT_IDS['current_pass_warn']}",
        headers={**auth_header("front-document"), "X-Correlation-ID": "corr-wo04-api05"},
    )
    assert response.status_code == 200, response.text
    assert response.headers["Cache-Control"] == "private, no-store"
    assert response.headers["X-Correlation-ID"] == "corr-wo04-api05"
    body = response.json()
    assert set(body) == RUN_KEYS
    assert body == {
        "parser_run_id": EXT_IDS["current_pass_warn"],
        "document_id": "DOC-PRI",
        "version_id": "VER-CURRENT",
        "run_status": "COMPLETED",
        "parser_version": "parser-syn-2.0",
        "started_at": "2026-12-30T10:00:00Z",
        "finished_at": "2026-12-30T10:05:00Z",
        "qc_summary": {"status": "PASS_WITH_WARNINGS", "warning_count": None, "warnings": []},
    }
    assert set(body["qc_summary"]) == QC_KEYS
    _assert_no_sensitive(body)


@pytest.mark.parametrize(
    ("key", "expected_run_status", "expected_started", "expected_qc"),
    [
        ("current_pass", "COMPLETED", "2026-12-30T11:00:00Z", {"status": "PASS", "warning_count": None, "warnings": []}),
        ("current_failed", "FAILED", None, None),
        ("current_running", "RUNNING", "2026-12-30T12:00:00Z", None),
        ("current_no_qc", "COMPLETED", "2026-12-30T09:00:00Z", None),
    ],
)
def test_api05_qc_and_nullable_fields(app, key, expected_run_status, expected_started, expected_qc):
    response = app.client.get(
        f"/parser-runs/{EXT_IDS[key]}",
        headers=auth_header("front-full"),
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert set(body) == RUN_KEYS
    assert body["parser_run_id"] == EXT_IDS[key]
    assert body["run_status"] == expected_run_status
    assert body["started_at"] == expected_started
    assert body["qc_summary"] == expected_qc
    assert body["document_id"] == "DOC-PRI"
    assert body["version_id"] == "VER-CURRENT"
    _assert_no_sensitive(body)


def test_qc_warning_count_always_null_in_local_stage(app):
    # Local stage cannot prove warning source/list completeness, so even
    # COMPLETED runs with a valid manifest and explicit QC status must fail
    # closed to null; warnings stays [] and raw warning content never leaks.
    for key, token in (
        ("current_pass_warn", "front-document"),
        ("current_pass", "front-document"),
        ("hist_1", "admin-document"),
        ("hist_2", "admin-document"),
        ("hist_emptywarn", "admin-document"),
        ("arch", "admin-document"),
    ):
        response = app.client.get(f"/parser-runs/{EXT_IDS[key]}", headers=auth_header(token))
        assert response.status_code == 200, response.text
        body = response.json()
        assert set(body["qc_summary"]) == QC_KEYS
        assert body["qc_summary"]["warning_count"] is None
        assert body["qc_summary"]["warnings"] == []
        _assert_no_sensitive(body)
    r_hist = app.client.get(
        "/document-versions/VER-HIST/parser-runs", headers=auth_header("admin-document")
    )
    assert r_hist.status_code == 200, r_hist.text
    for item in r_hist.json()["items"]:
        if item["qc_summary"] is not None:
            assert set(item["qc_summary"]) == QC_KEYS
            assert item["qc_summary"]["warning_count"] is None
            assert item["qc_summary"]["warnings"] == []
    _assert_no_sensitive(r_hist.json())


def test_api05_admin_history_and_archived_visibility_vs_normal_bff(app):
    # Historical version: normal BFF forbidden 403(b) without challenge.
    r_front_hist = app.client.get(
        f"/parser-runs/{EXT_IDS['hist_1']}", headers=auth_header("front-document")
    )
    _assert_error_response(r_front_hist, 403, "FORBIDDEN", expect_challenge=False)

    # Historical version: Admin BFF allowed, untrusted raw warnings fail closed.
    r_admin_hist = app.client.get(
        f"/parser-runs/{EXT_IDS['hist_1']}", headers=auth_header("admin-document")
    )
    assert r_admin_hist.status_code == 200, r_admin_hist.text
    hist_body = r_admin_hist.json()
    assert set(hist_body) == RUN_KEYS
    assert hist_body == {
        "parser_run_id": EXT_IDS["hist_1"],
        "document_id": "DOC-PRI",
        "version_id": "VER-HIST",
        "run_status": "COMPLETED",
        "parser_version": "parser-syn-1.5",
        "started_at": "2026-12-29T10:00:00Z",
        "finished_at": "2026-12-29T10:03:00Z",
        "qc_summary": {"status": "PASS_WITH_WARNINGS", "warning_count": None, "warnings": []},
    }
    _assert_no_sensitive(hist_body)

    # PASS_WITH_WARNINGS with untrusted empty warning list: null, not 0.
    r_admin_empty = app.client.get(
        f"/parser-runs/{EXT_IDS['hist_emptywarn']}", headers=auth_header("admin-document")
    )
    assert r_admin_empty.status_code == 200, r_admin_empty.text
    assert r_admin_empty.json()["qc_summary"] == {
        "status": "PASS_WITH_WARNINGS",
        "warning_count": None,
        "warnings": [],
    }

    # Archived historical version: normal BFF forbidden; Admin BFF allowed.
    r_front_arch = app.client.get(
        f"/parser-runs/{EXT_IDS['arch']}", headers=auth_header("front-document")
    )
    _assert_error_response(r_front_arch, 403, "FORBIDDEN", expect_challenge=False)
    r_admin_arch = app.client.get(
        f"/parser-runs/{EXT_IDS['arch']}", headers=auth_header("admin-document")
    )
    assert r_admin_arch.status_code == 200, r_admin_arch.text
    arch_body = r_admin_arch.json()
    assert arch_body["version_id"] == "VER-ARCH"
    assert arch_body["qc_summary"] == {"status": "PASS", "warning_count": None, "warnings": []}
    _assert_no_sensitive(arch_body)


def test_api05_hidden_detached_unknown_and_malformed(app):
    for token in ("front-document", "admin-document"):
        for key in ("hidden", "unlinked"):
            r = app.client.get(f"/parser-runs/{EXT_IDS[key]}", headers=auth_header(token))
            _assert_error_response(r, 403, "FORBIDDEN", expect_challenge=False)
    # Well-formed but unknown external ID -> 403(b), no resource probing.
    unknown = "pr_" + "0" * 32
    r = app.client.get(f"/parser-runs/{unknown}", headers=auth_header("admin-document"))
    _assert_error_response(r, 403, "FORBIDDEN", expect_challenge=False)

    malformed_ids = [
        INTERNAL_IDS["current_pass_warn"],
        EXT_IDS["current_pass_warn"].upper(),
        "pr_" + "1" * 31,
        "pr_" + "1" * 33,
        "pr_" + "G" * 32,
        "xx_" + "1" * 32,
    ]
    for value in malformed_ids:
        r = app.client.get(f"/parser-runs/{value}", headers=auth_header("front-document"))
        _assert_error_response(r, 400, "INVALID_REQUEST")

    # Undefined routes still map to 404 ROUTE_NOT_FOUND.
    r_route = app.client.get("/parser-runz/whatever", headers=auth_header("front-document"))
    _assert_error_response(r_route, 404, "ROUTE_NOT_FOUND")


def test_api05_authentication_scope_and_query_validation(app):
    url = f"/parser-runs/{EXT_IDS['current_pass_warn']}"
    _assert_error_response(app.client.get(url), 401, "MISSING_CREDENTIALS")
    _assert_error_response(app.client.get(url, headers=auth_header("unknown-token")), 401, "INVALID_TOKEN")
    _assert_error_response(app.client.get(url, headers=auth_header("expired-admin")), 401, "INVALID_TOKEN")
    _assert_error_response(app.client.get(url, headers=auth_header("missing-azp")), 401, "INVALID_TOKEN")
    for token in ("front-v4", "front-wildcard"):
        r = app.client.get(url, headers=auth_header(token))
        _assert_error_response(
            r, 403, "FORBIDDEN", expect_challenge=True, challenge_scope="product.document.read"
        )
    # front-artifact has artifact scope only: API-05 needs product.document.read.
    r = app.client.get(url, headers=auth_header("front-artifact"))
    _assert_error_response(
        r, 403, "FORBIDDEN", expect_challenge=True, challenge_scope="product.document.read"
    )
    # Unknown/repeated query parameters are 400 on a bodyless endpoint.
    for suffix in ("?foo=bar", "?limit=1&limit=2", "?limit=1"):
        r = app.client.get(url + suffix, headers=auth_header("front-document"))
        _assert_error_response(r, 400, "INVALID_REQUEST")


# ------------------------------------------------------------------ API-06
def test_api06_projection_all_six_types_order_exclusions_and_sensitive_fields(app):
    url = f"/parser-runs/{EXT_IDS['current_pass_warn']}/artifacts"
    r = app.client.get(url, headers=auth_header("front-artifact"))
    assert r.status_code == 200, r.text
    assert r.headers["Cache-Control"] == "private, no-store"
    body = r.json()
    _assert_envelope(body)
    assert body["page"] == {"limit": 20, "has_more": False, "next_cursor": None}
    items = body["items"]
    # Tie on created_at sorted by artifact_type asc, then later timestamps asc.
    assert [item["artifact_id"] for item in items] == [
        "ART-2",
        "ART-1",
        "ART-3",
        "ART-4",
        "ART-5",
        "ART-6",
    ]
    for item in items:
        assert set(item) == ARTIFACT_KEYS
        assert item["parser_run_id"] == EXT_IDS["current_pass_warn"]
        assert item["document_id"] == "DOC-PRI"
        assert item["version_id"] == "VER-CURRENT"
        assert set(item["artifact_type"] for item in items) == {
            "SOURCE_PDF",
            "DERIVED_PDF",
            "PARSE_JSON",
            "PARSE_PARQUET",
            "QC_REPORT",
            "RUN_MANIFEST",
        }
    by_id = {item["artifact_id"]: item for item in items}
    assert by_id["ART-1"] == {
        "artifact_id": "ART-1",
        "artifact_type": "SOURCE_PDF",
        "artifact_status": "REGISTERED",
        "document_id": "DOC-PRI",
        "version_id": "VER-CURRENT",
        "parser_run_id": EXT_IDS["current_pass_warn"],
        "file_size_bytes": 100,
        "media_type": "application/pdf",
        "schema_version": "source-v1",
        "record_count": None,
        "created_at": "2026-12-30T10:00:00Z",
    }
    assert by_id["ART-2"]["artifact_status"] == "NOT_PRODUCED_BY_STAGE_B1"
    assert by_id["ART-2"]["file_size_bytes"] is None
    assert by_id["ART-2"]["media_type"] is None
    assert by_id["ART-2"]["schema_version"] is None
    assert by_id["ART-2"]["record_count"] is None
    assert by_id["ART-3"]["record_count"] == 42
    assert by_id["ART-4"]["media_type"] == "application/vnd.apache.parquet"
    assert by_id["ART-5"]["schema_version"] == "qc-v1"
    assert by_id["ART-6"]["file_size_bytes"] == 256
    # Version-level null parser_run_id and other-Run artifacts are excluded.
    assert "ART-VERSION-NULL" not in by_id
    assert "ART-CURRENT-OTHER" not in by_id
    _assert_no_sensitive(body)


def test_api06_type_filter_validation_page_and_cursor(app):
    base = f"/parser-runs/{EXT_IDS['current_pass_warn']}/artifacts"
    expected_by_type = {
        "SOURCE_PDF": ["ART-1"],
        "DERIVED_PDF": ["ART-2"],
        "PARSE_JSON": ["ART-3"],
        "PARSE_PARQUET": ["ART-4"],
        "QC_REPORT": ["ART-5"],
        "RUN_MANIFEST": ["ART-6"],
    }
    for artifact_type, expected_ids in expected_by_type.items():
        r = app.client.get(f"{base}?artifact_type={artifact_type}", headers=auth_header("front-artifact"))
        assert r.status_code == 200, r.text
        item_ids = [item["artifact_id"] for item in r.json()["items"]]
        assert item_ids == expected_ids

    for bad in ("source_pdf", "UNKNOWN", ""):
        r = app.client.get(f"{base}?artifact_type={bad}", headers=auth_header("front-artifact"))
        _assert_error_response(r, 400, "INVALID_REQUEST")

    # Pagination over the six target artifacts, limit=2.
    r1 = app.client.get(f"{base}?limit=2", headers=auth_header("front-artifact"))
    assert r1.status_code == 200, r1.text
    page1 = r1.json()
    assert [item["artifact_id"] for item in page1["items"]] == ["ART-2", "ART-1"]
    assert page1["page"]["limit"] == 2
    assert page1["page"]["has_more"] is True
    cursor1 = page1["page"]["next_cursor"]
    assert isinstance(cursor1, str) and cursor1
    assert INTERNAL_IDS["current_pass_warn"] not in cursor1
    _assert_no_sensitive(cursor1)

    r2 = app.client.get(f"{base}?limit=2&cursor={cursor1}", headers=auth_header("front-artifact"))
    assert r2.status_code == 200, r2.text
    page2 = r2.json()
    assert [item["artifact_id"] for item in page2["items"]] == ["ART-3", "ART-4"]
    assert page2["page"]["has_more"] is True
    cursor2 = page2["page"]["next_cursor"]
    assert cursor2 and cursor2 != cursor1

    r3 = app.client.get(f"{base}?limit=2&cursor={cursor2}", headers=auth_header("front-artifact"))
    assert r3.status_code == 200, r3.text
    page3 = r3.json()
    assert [item["artifact_id"] for item in page3["items"]] == ["ART-5", "ART-6"]
    assert page3["page"]["has_more"] is False
    assert page3["page"]["next_cursor"] is None

    # Cursor context binding: filter mismatch, run mismatch, tampering, empty.
    r_wrong_filter = app.client.get(
        f"{base}?limit=2&artifact_type=PARSE_JSON&cursor={cursor1}",
        headers=auth_header("front-artifact"),
    )
    _assert_error_response(r_wrong_filter, 400, "INVALID_REQUEST")
    other_base = f"/parser-runs/{EXT_IDS['hist_1']}/artifacts"
    r_wrong_run = app.client.get(
        f"{other_base}?limit=2&cursor={cursor1}", headers=auth_header("admin-artifact")
    )
    _assert_error_response(r_wrong_run, 400, "INVALID_REQUEST")
    tampered = cursor1[:-1] + ("A" if cursor1[-1] != "A" else "B")
    r_tampered = app.client.get(
        f"{base}?limit=2&cursor={tampered}", headers=auth_header("front-artifact")
    )
    _assert_error_response(r_tampered, 400, "INVALID_REQUEST")
    r_empty = app.client.get(f"{base}?cursor=", headers=auth_header("front-artifact"))
    _assert_error_response(r_empty, 400, "INVALID_REQUEST")

    # Unknown and duplicate query params; invalid limits.
    for suffix in (
        "?verify=true",
        "?sort=created_at",
        "?limit=1&limit=2",
        "?artifact_type=PARSE_JSON&artifact_type=QC_REPORT",
        "?limit=0",
        "?limit=51",
        "?limit=2&limit=2",
    ):
        r = app.client.get(base + suffix, headers=auth_header("front-artifact"))
        _assert_error_response(r, 400, "INVALID_REQUEST")


def test_api06_visibility_scope_history_archived_and_association_failure(app):
    # Missing/insufficient scope: 403(a) with product.artifact.read challenge.
    url = f"/parser-runs/{EXT_IDS['current_pass_warn']}/artifacts"
    _assert_error_response(app.client.get(url), 401, "MISSING_CREDENTIALS")
    for token in ("front-document", "admin-document", "front-v4", "front-wildcard"):
        r = app.client.get(url, headers=auth_header(token))
        _assert_error_response(
            r, 403, "FORBIDDEN", expect_challenge=True, challenge_scope="product.artifact.read"
        )
    # Admin artifact token and front artifact token both satisfy current-version API-06.
    for token in ("front-artifact", "admin-artifact"):
        r = app.client.get(url, headers=auth_header(token))
        assert r.status_code == 200, r.text

    # Historical / archived run artifacts: normal BFF 403(b); Admin BFF allowed.
    r_front_hist = app.client.get(
        f"/parser-runs/{EXT_IDS['hist_1']}/artifacts", headers=auth_header("front-artifact")
    )
    _assert_error_response(r_front_hist, 403, "FORBIDDEN", expect_challenge=False)
    r_admin_hist = app.client.get(
        f"/parser-runs/{EXT_IDS['hist_1']}/artifacts", headers=auth_header("admin-artifact")
    )
    assert r_admin_hist.status_code == 200, r_admin_hist.text
    hist_items = r_admin_hist.json()["items"]
    assert [item["artifact_id"] for item in hist_items] == ["ART-HIST-1"]
    assert hist_items[0]["artifact_status"] == "REGISTERED"
    _assert_no_sensitive(r_admin_hist.json())

    r_front_arch = app.client.get(
        f"/parser-runs/{EXT_IDS['arch']}/artifacts", headers=auth_header("front-artifact")
    )
    _assert_error_response(r_front_arch, 403, "FORBIDDEN", expect_challenge=False)
    r_admin_arch = app.client.get(
        f"/parser-runs/{EXT_IDS['arch']}/artifacts", headers=auth_header("admin-artifact")
    )
    assert r_admin_arch.status_code == 200, r_admin_arch.text
    arch_items = r_admin_arch.json()["items"]
    assert [item["artifact_id"] for item in arch_items] == ["ART-ARCH-1"]
    assert arch_items[0]["artifact_status"] == "NOT_PRODUCED"
    assert arch_items[0]["parser_run_id"] == EXT_IDS["arch"]
    _assert_no_sensitive(r_admin_arch.json())

    for token in ("front-artifact", "admin-artifact"):
        for key in ("hidden", "unlinked"):
            r = app.client.get(
                f"/parser-runs/{EXT_IDS[key]}/artifacts", headers=auth_header(token)
            )
            _assert_error_response(r, 403, "FORBIDDEN", expect_challenge=False)

    # Well-formed unknown external ID -> 403(b); malformed -> 400.
    unknown = "pr_" + "0" * 32
    r_unknown = app.client.get(
        f"/parser-runs/{unknown}/artifacts", headers=auth_header("admin-artifact")
    )
    _assert_error_response(r_unknown, 403, "FORBIDDEN", expect_challenge=False)
    r_bad = app.client.get(
        f"/parser-runs/{INTERNAL_IDS['current_pass_warn']}/artifacts",
        headers=auth_header("admin-artifact"),
    )
    _assert_error_response(r_bad, 400, "INVALID_REQUEST")

    # Visible Run with an artifact pointing to a different document/version: 503.
    r_assoc = app.client.get(
        f"/parser-runs/{EXT_IDS['bad_assoc']}/artifacts", headers=auth_header("admin-artifact")
    )
    _assert_error_response(r_assoc, 503, "DEPENDENCY_UNAVAILABLE")


def test_api06_service_excludes_null_and_other_run_even_with_sloppy_reader(app, store):
    reader = _SloppyArtifactReader(store)
    service = ParserRunArtifactReadService(
        reader,
        app.settings,
        DEFAULT_MAPPING,
        audit_sink=app.audit,
    )
    caller = CallerContext(
        client_id="front-bff-client",
        scopes=frozenset({"product.artifact.read"}),
        isolation="BFF",
        subject="synthetic-user-front",
        correlation_id="corr-sloppy-reader",
        is_admin_client_verified=True,
    )
    result = service.list_parser_run_artifacts(caller, EXT_IDS["current_pass_warn"])
    ids = [item["artifact_id"] for item in result["items"]]
    assert ids == ["ART-2", "ART-1", "ART-3", "ART-4", "ART-5", "ART-6"]
    assert "ART-VERSION-NULL" not in ids
    assert "ART-CURRENT-OTHER" not in ids
    for item in result["items"]:
        assert item["parser_run_id"] == EXT_IDS["current_pass_warn"]
    # The same sloppy reader must still fail closed on mismatched association.
    with pytest.raises(DependencyUnavailableError):
        service.list_parser_run_artifacts(caller, EXT_IDS["bad_assoc"])


# ------------------------------------------------------------ history list
def test_history_list_admin_projection_order_and_filters(app):
    url = "/document-versions/VER-HIST/parser-runs"
    r = app.client.get(url, headers=auth_header("admin-document"))
    assert r.status_code == 200, r.text
    assert r.headers["Cache-Control"] == "private, no-store"
    body = r.json()
    _assert_envelope(body)
    assert body["page"] == {"limit": 20, "has_more": False, "next_cursor": None}
    items = body["items"]
    # started_at DESC, tie parser_run_id DESC, null started_at last.
    assert [item["parser_run_id"] for item in items] == [
        EXT_IDS["hist_2"],
        EXT_IDS["hist_1"],
        EXT_IDS["hist_emptywarn"],
        EXT_IDS["hist_failed_nullstart"],
    ]
    for item in items:
        assert set(item) == HISTORY_ITEM_KEYS
        assert item["version_id"] == "VER-HIST"
    assert items[0]["run_status"] == "COMPLETED"
    assert items[0]["qc_summary"] == {"status": "PASS", "warning_count": None, "warnings": []}
    assert items[1]["qc_summary"] == {
        "status": "PASS_WITH_WARNINGS",
        "warning_count": None,
        "warnings": [],
    }
    assert items[2]["qc_summary"] == {
        "status": "PASS_WITH_WARNINGS",
        "warning_count": None,
        "warnings": [],
    }
    assert items[3]["run_status"] == "FAILED"
    assert items[3]["started_at"] is None
    assert items[3]["finished_at"] is None
    assert items[3]["qc_summary"] is None
    _assert_no_sensitive(body)

    r_failed = app.client.get(
        f"{url}?run_status=FAILED", headers=auth_header("admin-document")
    )
    assert r_failed.status_code == 200, r_failed.text
    assert [i["parser_run_id"] for i in r_failed.json()["items"]] == [EXT_IDS["hist_failed_nullstart"]]

    r_completed = app.client.get(
        f"{url}?run_status=COMPLETED", headers=auth_header("admin-document")
    )
    assert r_completed.status_code == 200, r_completed.text
    assert [i["parser_run_id"] for i in r_completed.json()["items"]] == [
        EXT_IDS["hist_2"],
        EXT_IDS["hist_1"],
        EXT_IDS["hist_emptywarn"],
    ]

    r_running = app.client.get(
        f"{url}?run_status=RUNNING", headers=auth_header("admin-document")
    )
    assert r_running.status_code == 200, r_running.text
    assert r_running.json()["items"] == []
    assert r_running.json()["page"] == {"limit": 20, "has_more": False, "next_cursor": None}

    for bad in ("failed", "UNKNOWN", ""):
        r_bad = app.client.get(f"{url}?run_status={bad}", headers=auth_header("admin-document"))
        _assert_error_response(r_bad, 400, "INVALID_REQUEST")

    # Archived version is readable in Admin history.
    r_arch = app.client.get(
        "/document-versions/VER-ARCH/parser-runs", headers=auth_header("admin-document")
    )
    assert r_arch.status_code == 200, r_arch.text
    assert [i["parser_run_id"] for i in r_arch.json()["items"]] == [EXT_IDS["arch"]]


def test_history_list_pagination_cursor_binding_and_query_validation(app):
    url = "/document-versions/VER-HIST/parser-runs"
    r1 = app.client.get(f"{url}?limit=2", headers=auth_header("admin-document"))
    assert r1.status_code == 200, r1.text
    page1 = r1.json()
    assert [i["parser_run_id"] for i in page1["items"]] == [EXT_IDS["hist_2"], EXT_IDS["hist_1"]]
    assert page1["page"]["limit"] == 2
    assert page1["page"]["has_more"] is True
    cursor1 = page1["page"]["next_cursor"]
    assert isinstance(cursor1, str) and cursor1
    assert INTERNAL_IDS["hist_1"] not in cursor1
    assert INTERNAL_IDS["hist_2"] not in cursor1
    _assert_no_sensitive(cursor1)

    r2 = app.client.get(
        f"{url}?limit=2&cursor={cursor1}", headers=auth_header("admin-document")
    )
    assert r2.status_code == 200, r2.text
    page2 = r2.json()
    assert [i["parser_run_id"] for i in page2["items"]] == [
        EXT_IDS["hist_emptywarn"],
        EXT_IDS["hist_failed_nullstart"],
    ]
    assert page2["page"]["has_more"] is False
    assert page2["page"]["next_cursor"] is None

    # Cursor bound to version, run_status and sort version.
    r_status_mismatch = app.client.get(
        f"{url}?limit=2&run_status=COMPLETED&cursor={cursor1}",
        headers=auth_header("admin-document"),
    )
    _assert_error_response(r_status_mismatch, 400, "INVALID_REQUEST")
    r_version_mismatch = app.client.get(
        f"/document-versions/VER-ARCH/parser-runs?limit=2&cursor={cursor1}",
        headers=auth_header("admin-document"),
    )
    _assert_error_response(r_version_mismatch, 400, "INVALID_REQUEST")
    tampered = cursor1[:-1] + ("A" if cursor1[-1] != "A" else "B")
    r_tampered = app.client.get(
        f"{url}?limit=2&cursor={tampered}", headers=auth_header("admin-document")
    )
    _assert_error_response(r_tampered, 400, "INVALID_REQUEST")

    # Cursor can be combined with same filter on next page.
    r_filtered1 = app.client.get(
        f"{url}?run_status=COMPLETED&limit=1", headers=auth_header("admin-document")
    )
    assert r_filtered1.status_code == 200, r_filtered1.text
    cursor_filtered = r_filtered1.json()["page"]["next_cursor"]
    assert cursor_filtered
    r_filtered2 = app.client.get(
        f"{url}?run_status=COMPLETED&limit=1&cursor={cursor_filtered}",
        headers=auth_header("admin-document"),
    )
    assert r_filtered2.status_code == 200, r_filtered2.text
    assert [i["parser_run_id"] for i in r_filtered2.json()["items"]] == [EXT_IDS["hist_1"]]

    for suffix in (
        "?limit=0",
        "?limit=51",
        "?limit=1&limit=2",
        "?run_status=COMPLETED&run_status=FAILED",
        "?sort=started_at",
        "?artifact_type=PARSE_JSON",
    ):
        r_bad = app.client.get(url + suffix, headers=auth_header("admin-document"))
        _assert_error_response(r_bad, 400, "INVALID_REQUEST")


def test_history_list_admin_only_visibility_and_mapping_failure(app):
    url = "/document-versions/VER-HIST/parser-runs"
    # Ordinary BFF tokens (including forged admin claims / non-allowlisted admin) -> 403(b).
    for token in ("front-full", "front-document", "front-forged-admin", "non-allowlisted-admin"):
        r = app.client.get(url, headers=auth_header(token))
        _assert_error_response(r, 403, "FORBIDDEN", expect_challenge=False)

    # Scope failure occurs before admin history denial: 403(a) challenge.
    for token in ("front-v4", "front-wildcard", "admin-v4"):
        r = app.client.get(url, headers=auth_header(token))
        _assert_error_response(
            r, 403, "FORBIDDEN", expect_challenge=True, challenge_scope="product.document.read"
        )

    _assert_error_response(app.client.get(url), 401, "MISSING_CREDENTIALS")
    _assert_error_response(app.client.get(url, headers=auth_header("bad-token")), 401, "INVALID_TOKEN")
    _assert_error_response(app.client.get(url, headers=auth_header("expired-admin")), 401, "INVALID_TOKEN")

    # Admin BFF with document scope (with or without artifact scope) can list history.
    for token in ("admin-document", "admin-full", "admin-artifact"):
        r = app.client.get(url, headers=auth_header(token))
        assert r.status_code == 200, r.text

    # Hidden and detached documents: 403(b) for Admin BFF as well.
    for version_id in ("VER-HIDDEN", "VER-UNLINKED", "VER-NOPE"):
        r = app.client.get(
            f"/document-versions/{version_id}/parser-runs", headers=auth_header("admin-document")
        )
        _assert_error_response(r, 403, "FORBIDDEN", expect_challenge=False)

    # Invalid version_id syntax -> 400.
    r_bad = app.client.get(
        "/document-versions/-bad/parser-runs", headers=auth_header("admin-document")
    )
    _assert_error_response(r_bad, 400, "INVALID_REQUEST")

    # Visible version with a Run missing external mapping -> 503, never leak internal ID.
    r_unmapped = app.client.get(
        "/document-versions/VER-UNMAPPED/parser-runs", headers=auth_header("admin-document")
    )
    body = _assert_error_response(r_unmapped, 503, "DEPENDENCY_UNAVAILABLE")
    assert "ar-unmapped-1" not in json.dumps(body)


def test_admin_history_reads_fail_closed_on_broken_current_pointer(store, tmp_path):
    doc = store.get_document("DOC-PRI")
    assert doc is not None
    broken = doc.model_copy(update={"current_version_id": "VER-MISSING"})
    store.save_document(broken)
    local_app = make_wo04_app(store, tmp_path)
    r_run = local_app.client.get(
        f"/parser-runs/{EXT_IDS['hist_1']}", headers=auth_header("admin-document")
    )
    _assert_error_response(r_run, 503, "DEPENDENCY_UNAVAILABLE")
    r_history = local_app.client.get(
        "/document-versions/VER-HIST/parser-runs", headers=auth_header("admin-document")
    )
    _assert_error_response(r_history, 503, "DEPENDENCY_UNAVAILABLE")


# -------------------------------------------------------- audit / read-only / regression
def test_audit_events_are_minimal_and_never_contain_internal_ids(app, store):
    app.audit.events.clear()
    r1 = app.client.get(
        f"/parser-runs/{EXT_IDS['current_pass_warn']}", headers=auth_header("front-document")
    )
    assert r1.status_code == 200
    r2 = app.client.get(
        f"/parser-runs/{EXT_IDS['current_pass_warn']}/artifacts?artifact_type=PARSE_JSON",
        headers=auth_header("front-artifact"),
    )
    assert r2.status_code == 200
    r3 = app.client.get(
        "/document-versions/VER-HIST/parser-runs", headers=auth_header("admin-document")
    )
    assert r3.status_code == 200
    events = app.audit.events
    assert len(events) == 3
    api05, api06, history = events
    assert api05["event_type"] == "read_parser_run"
    assert api05["api"] == "API-05"
    assert api05["target_parser_run_id"] == EXT_IDS["current_pass_warn"]
    assert api05["result_count"] == 1
    assert api05["correlation_id"] == r1.headers["X-Correlation-ID"]
    assert api06["event_type"] == "read_parser_run_artifacts"
    assert api06["api"] == "API-06"
    assert api06["target_parser_run_id"] == EXT_IDS["current_pass_warn"]
    assert api06["artifact_type"] == "PARSE_JSON"
    assert api06["result_count"] == 1
    assert history["event_type"] == "read_parser_runs"
    assert history["api"] == "WO04_HISTORY"
    assert history["target_version_id"] == "VER-HIST"
    assert history["run_status"] is None
    assert history["result_count"] == 4
    all_events = json.dumps(events, ensure_ascii=False)
    _assert_no_sensitive(all_events)
    for forbidden_field in ("token", "authorization", "client_secret", "storage_relpath", "warnings"):
        assert forbidden_field not in all_events.lower()


def test_read_only_store_snapshot_unchanged_after_requests(app, store):
    before = _store_snapshot(store)
    requests = [
        (f"/parser-runs/{EXT_IDS['current_pass_warn']}", "front-document"),
        (f"/parser-runs/{EXT_IDS['current_pass_warn']}/artifacts?limit=2", "front-artifact"),
        (f"/parser-runs/{EXT_IDS['hist_1']}", "admin-document"),
        (f"/parser-runs/{EXT_IDS['arch']}/artifacts", "admin-artifact"),
        ("/document-versions/VER-HIST/parser-runs?limit=2", "admin-document"),
        ("/document-versions/VER-UNMAPPED/parser-runs", "admin-document"),
        (f"/parser-runs/{EXT_IDS['bad_assoc']}/artifacts", "admin-artifact"),
        (f"/parser-runs/{EXT_IDS['hidden']}", "admin-document"),
    ]
    for url, token in requests:
        app.client.get(url, headers=auth_header(token))
    after = _store_snapshot(store)
    assert before == after


def test_api01_to_api04_regression_smoke_with_wo04_app(app, store):
    product = store.get_product("PRD-A")
    assert product is not None and product.product_business_key
    headers = auth_header("front-full")
    r_products = app.client.get("/products", headers=headers)
    assert r_products.status_code == 200, r_products.text
    assert any(item["product_business_key"] == product.product_business_key for item in r_products.json()["items"])
    r_product = app.client.get(f"/products/{product.product_business_key}", headers=headers)
    assert r_product.status_code == 200, r_product.text
    r_docs = app.client.get(
        f"/products/{product.product_business_key}/documents", headers=headers
    )
    assert r_docs.status_code == 200, r_docs.text
    assert r_docs.json()["page"]["limit"] == 20
    r_versions = app.client.get("/documents/DOC-PRI/versions", headers=headers)
    assert r_versions.status_code == 200, r_versions.text
    assert any(item["version_id"] == "VER-CURRENT" and item["is_current"] for item in r_versions.json()["items"])


def test_parser_run_id_mapping_validation():
    mapping = ParserRunIdMapping(DEFAULT_MAPPING)
    assert len(mapping) == len(DEFAULT_MAPPING)
    assert mapping.to_internal(EXT_IDS["current_pass_warn"]) == INTERNAL_IDS["current_pass_warn"]
    assert mapping.to_external(INTERNAL_IDS["current_pass_warn"]) == EXT_IDS["current_pass_warn"]
    assert mapping.to_internal("pr_" + "f" * 32) is None

    with pytest.raises(ValueError):
        ParserRunIdMapping({"not-a-valid-id": "ar-1"})
    with pytest.raises(ValueError):
        ParserRunIdMapping({EXT_IDS["current_pass"]: "ar-dup", EXT_IDS["current_pass_warn"]: "ar-dup"})
    with pytest.raises(ValueError):
        ParserRunIdMapping({EXT_IDS["current_pass"]: ""})
