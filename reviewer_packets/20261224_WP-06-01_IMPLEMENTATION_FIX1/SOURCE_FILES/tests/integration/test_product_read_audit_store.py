"""Integration tests for product.read + WP-06-01 ACC-backed audit store."""

from __future__ import annotations

import json
import logging
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from _product_read_auth_doubles import (
    AUTH_HEADERS,
    OTHER_TEST_TOKEN,
    TEST_CLIENT_ID,
    TEST_TOKEN,
    CountingProductReadRepository,
    SyntheticFixedTokenVerifier,
    bearer_headers,
)

from icpdf.api.app import create_app
from icpdf.api.audit_store import (
    AuditCommitCoordinator,
    LocalImmutableObjectStore,
    RetentionPolicy,
)
from icpdf.api.models import IdentityStatus, ProductReadResponse
from icpdf.api.repository import ProductNotFoundError, ProductReadRepository

DOC_ID = "doc-synthetic-audit-store-001"


class ExplodingRepository(ProductReadRepository):
    def get_by_document_id(self, document_id: str) -> object:
        raise RuntimeError("synthetic repository failure with sensitive-like detail")


def _record() -> ProductReadResponse:
    return ProductReadResponse(
        uid="uid-synthetic-audit-store-0001",
        pbk1="pbk1_syntheticauditstore00000000000000000000000000000000000000000000",
        brand="synthetic brand",
        mpn="synthetic-mpn",
        identity_status=IdentityStatus(brand_status="CONFIRMED", mpn_status="CONFIRMED"),
        document_id=DOC_ID,
        document_version=None,
        normalizer_version="synthetic-normalizer-v0",
    )


def _make_store(tmp_path: Path, *, retention_days: int = 180):
    object_store = LocalImmutableObjectStore(tmp_path / "objects")
    store = AuditCommitCoordinator(
        tmp_path / "acc.sqlite3",
        object_store,
        retention_policy=RetentionPolicy(retention_days),
    )
    return store


def _client(
    store,
    *,
    repository=None,
    verifier=None,
) -> TestClient:
    repo = repository or CountingProductReadRepository({DOC_ID: _record()})
    app = create_app(
        repo,
        token_verifier=verifier or SyntheticFixedTokenVerifier(),
        audit_store=store,
    )
    return TestClient(app, headers=AUTH_HEADERS)


def test_success_writes_pre_then_closed_terminal_and_verifies(tmp_path: Path) -> None:
    store = _make_store(tmp_path)
    repo = CountingProductReadRepository({DOC_ID: _record()})
    client = _client(store, repository=repo)
    response = client.get(f"/product/read/{DOC_ID}")
    assert response.status_code == 200
    assert repo.call_count == 1

    events = store.list_events()
    assert [event["event_type"] for event in events] == ["PRE", "TERMINAL"]
    pre, term = events
    assert pre["operation"] == "product.read"
    assert pre["correlation_id"] == term["correlation_id"]
    assert pre["outcome"] == "started"
    assert pre["reason"] == "request_started"
    assert pre["status_code"] == 0
    assert term["outcome"] == "success"
    assert term["reason"] == "read_succeeded"
    assert term["status_code"] == 200
    assert term["original_pre_seq"] == pre["seq"]
    assert term["_record"]["closure_type"] == "NORMAL_TERMINAL"
    assert term["_record"]["terminal_status"] == "SUCCESS"
    for event in events:
        assert event["caller_client_id"] == TEST_CLIENT_ID
        assert event["client_ip"] == "testclient"
        assert event["request_parameter_names"] == ["document_id"]
        assert event["retention_days"] == 180
        assert event["retention_until"].endswith("Z")
        assert event["timestamp"] == event["created_at"]

    report = store.read_verify()
    assert report.ok
    assert report.high_water_mark == 2
    assert report.event_count == 2
    assert report.pre_count == 1
    assert report.terminal_count == 1
    assert report.closure_count == 1
    assert report.dangling_pre == ()
    assert report.sequence_gaps == ()
    assert report.retention_days == 180

    serialized = json.dumps(events, sort_keys=True)
    assert DOC_ID not in serialized
    assert TEST_TOKEN not in serialized
    assert AUTH_HEADERS["Authorization"] not in serialized
    assert "synthetic brand" not in serialized
    assert "pbk1_syntheticauditstore" not in serialized
    assert "secret" not in serialized.lower()
    assert "evidence_id" not in serialized


def test_resource_not_found_writes_pre_and_closed_rejected_terminal(tmp_path: Path) -> None:
    store = _make_store(tmp_path)
    client = _client(store)
    response = client.get("/product/read/doc-does-not-exist-synthetic")
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "FORBIDDEN"
    events = store.list_events()
    assert [event["event_type"] for event in events] == ["PRE", "TERMINAL"]
    pre, term = events
    assert term["outcome"] == "rejected"
    assert term["reason"] == "resource_not_found"
    assert term["status_code"] == 403
    assert term["original_pre_seq"] == pre["seq"]
    assert term["_record"]["closure_type"] == "NORMAL_TERMINAL"
    assert store.read_verify().ok
    assert DOC_ID not in json.dumps(events, sort_keys=True)
    assert "doc-does-not-exist-synthetic" not in json.dumps(events, sort_keys=True)


def test_internal_repository_error_after_pre_closes_with_failed_terminal(
    tmp_path: Path,
) -> None:
    store = _make_store(tmp_path)
    client = _client(store, repository=ExplodingRepository())
    response = client.get(f"/product/read/{DOC_ID}")
    assert response.status_code == 500
    assert response.content == b""
    events = store.list_events()
    assert [event["event_type"] for event in events] == ["PRE", "TERMINAL"]
    pre, term = events
    assert term["outcome"] == "server_error"
    assert term["reason"] == "internal_error"
    assert term["status_code"] == 500
    assert term["original_pre_seq"] == pre["seq"]
    assert term["_record"]["closure_type"] == "NORMAL_TERMINAL"
    assert term["_record"]["terminal_status"] == "FAILED"
    assert store.read_verify().ok
    serialized = json.dumps(events, sort_keys=True)
    assert "synthetic repository failure" not in serialized
    assert DOC_ID not in serialized


@pytest.mark.parametrize(
    ("request_kwargs", "expected_status", "expected_reason", "expected_caller"),
    [
        (
            {"headers": {}},
            401,
            "missing_credentials",
            None,
        ),
        (
            {"headers": {"Authorization": "Bearer"}},
            400,
            "invalid_request",
            None,
        ),
        (
            {"headers": bearer_headers(OTHER_TEST_TOKEN)},
            401,
            "invalid_token",
            None,
        ),
    ],
)
def test_pre_authentication_rejections_write_unpaired_terminal_only(
    tmp_path: Path,
    request_kwargs: dict[str, object],
    expected_status: int,
    expected_reason: str,
    expected_caller: str | None,
) -> None:
    store = _make_store(tmp_path)
    client = _client(store)
    client.headers.pop("Authorization", None)
    response = client.get(f"/product/read/{DOC_ID}", **request_kwargs)
    assert response.status_code == expected_status
    events = store.list_events()
    assert len(events) == 1
    term = events[0]
    assert term["event_type"] == "TERMINAL"
    assert term["outcome"] == "rejected"
    assert term["reason"] == expected_reason
    assert term["status_code"] == expected_status
    assert term["_record"]["original_pre_seq"] is None
    assert term["_record"]["closure_type"] is None
    assert term.get("caller_client_id") == expected_caller
    report = store.read_verify()
    assert report.ok
    assert report.pre_count == 0
    assert report.terminal_count == 1
    assert report.closure_count == 0
    assert report.dangling_pre == ()
    serialized = json.dumps(events, sort_keys=True)
    assert DOC_ID not in serialized
    assert OTHER_TEST_TOKEN not in serialized
    assert TEST_TOKEN not in serialized


def test_scope_rejection_writes_unpaired_terminal_and_never_reads_repository(
    tmp_path: Path,
) -> None:
    store = _make_store(tmp_path)
    repo = CountingProductReadRepository({DOC_ID: _record()})
    client = _client(
        store,
        repository=repo,
        verifier=SyntheticFixedTokenVerifier(scopes=frozenset()),
    )
    response = client.get(f"/product/read/{DOC_ID}")
    assert response.status_code == 403
    assert repo.call_count == 0
    events = store.list_events()
    assert len(events) == 1
    term = events[0]
    assert term["event_type"] == "TERMINAL"
    assert term["reason"] == "insufficient_scope"
    assert term["status_code"] == 403
    assert term["caller_client_id"] == TEST_CLIENT_ID
    assert term["_record"]["original_pre_seq"] is None
    assert store.read_verify().ok
    assert DOC_ID not in json.dumps(events, sort_keys=True)


def test_verifier_not_configured_writes_unpaired_terminal_and_never_reads(
    tmp_path: Path,
) -> None:
    store = _make_store(tmp_path)
    repo = CountingProductReadRepository({DOC_ID: _record()})
    app = create_app(repo, token_verifier=None, audit_store=store)
    client = TestClient(app, headers=AUTH_HEADERS)
    response = client.get(f"/product/read/{DOC_ID}")
    assert response.status_code == 500
    assert response.content == b""
    assert repo.call_count == 0
    events = store.list_events()
    assert len(events) == 1
    assert events[0]["reason"] == "verifier_not_configured"
    assert events[0]["_record"]["original_pre_seq"] is None
    assert store.read_verify().ok


def test_pre_write_failure_fails_closed_before_repository_read(
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    store = _make_store(tmp_path)

    class PreFailingStore:
        def __init__(self, inner) -> None:
            self.inner = inner
            self.terminal_calls = 0

        def append_pre(self, **kwargs):
            raise RuntimeError("synthetic pre audit outage with sensitive-like detail")

        def append_terminal(self, **kwargs):
            self.terminal_calls += 1
            return self.inner.append_terminal(**kwargs)

    wrapper = PreFailingStore(store)
    repo = CountingProductReadRepository({DOC_ID: _record()})
    client = _client(wrapper, repository=repo)
    with caplog.at_level(logging.ERROR, logger="icpdf.api.audit"):
        response = client.get(f"/product/read/{DOC_ID}")
    assert response.status_code == 500
    assert response.content == b""
    assert repo.call_count == 0
    assert wrapper.terminal_calls == 0
    assert store.read_verify().high_water_mark == 0
    assert "audit_write_failed" in caplog.text
    assert "request_started" in caplog.text
    assert "synthetic pre audit outage" not in caplog.text
    assert DOC_ID not in caplog.text


def test_terminal_write_failure_on_success_fails_closed_and_leaves_recoverable_pre(
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    store = _make_store(tmp_path, retention_days=90)

    class TerminalFailingStore:
        def __init__(self, inner) -> None:
            self.inner = inner

        def append_pre(self, **kwargs):
            return self.inner.append_pre(**kwargs)

        def append_terminal(self, **kwargs):
            raise RuntimeError("synthetic terminal audit outage")

    repo = CountingProductReadRepository({DOC_ID: _record()})
    client = _client(TerminalFailingStore(store), repository=repo)
    with caplog.at_level(logging.ERROR, logger="icpdf.api.audit"):
        response = client.get(f"/product/read/{DOC_ID}")
    assert response.status_code == 500
    assert response.content == b""
    assert repo.call_count == 1
    assert "audit_write_failed" in caplog.text
    assert "read_succeeded" in caplog.text
    events = store.list_events()
    assert [event["event_type"] for event in events] == ["PRE"]
    assert events[0]["retention_days"] == 90
    report = store.read_verify()
    assert not report.ok
    assert report.dangling_pre == (1,)
    lease_expires_at = float(events[0]["lease_expires_at"])
    recovery_now = lease_expires_at + 1.0
    store.acquire_leadership(now=recovery_now)
    recovered = store.recover_stale_pres(now=recovery_now)
    assert len(recovered) == 1
    assert recovered[0].event_type == "RECOVERY_CLOSURE"
    final_report = store.read_verify()
    assert final_report.ok
    assert final_report.dangling_pre == ()
    assert final_report.recovery_closure_count == 1
    closure = store.get_event(recovered[0].seq)
    assert closure is not None
    assert closure["terminal_status"] == "INTERRUPTED"
    assert closure["original_pre_seq"] == 1


def test_terminal_write_failure_on_rejected_path_preserves_contract_response(
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    store = _make_store(tmp_path)

    class TerminalFailingStore:
        def __init__(self, inner) -> None:
            self.inner = inner

        def append_pre(self, **kwargs):
            return self.inner.append_pre(**kwargs)

        def append_terminal(self, **kwargs):
            raise RuntimeError("synthetic terminal audit outage on rejected path")

    client = _client(TerminalFailingStore(store))
    with caplog.at_level(logging.ERROR, logger="icpdf.api.audit"):
        response = client.get("/product/read/doc-does-not-exist-synthetic")
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "FORBIDDEN"
    assert "audit_write_failed" in caplog.text
    assert "resource_not_found" in caplog.text
    assert "synthetic terminal audit outage" not in caplog.text
    assert "doc-does-not-exist-synthetic" not in caplog.text
    report = store.read_verify()
    assert not report.ok
    assert report.dangling_pre == (1,)


def test_create_app_rejects_dual_audit_backends(tmp_path: Path) -> None:
    store = _make_store(tmp_path)
    repo = CountingProductReadRepository({DOC_ID: _record()})
    sink = object()
    with pytest.raises(ValueError):
        create_app(repo, audit_sink=sink, audit_store=store)  # type: ignore[arg-type]


def test_store_writes_no_data_for_normalized_contract_parameter_values(
    tmp_path: Path,
) -> None:
    store = _make_store(tmp_path)
    client = _client(store)
    response = client.get(
        f"/product/read/{DOC_ID}?document_id={DOC_ID}&extra=must-not-be-audited",
        headers={"X-Untrusted-Metadata": "authorization=must-not-be-audited"},
    )
    assert response.status_code == 200
    serialized = json.dumps(store.list_events(), sort_keys=True)
    assert DOC_ID not in serialized
    assert "must-not-be-audited" not in serialized
    assert "X-Untrusted-Metadata" not in serialized
    assert "Authorization" not in serialized
    assert "document_id" in serialized
    assert store.read_verify().ok


def test_concurrent_product_reads_produce_ordered_closed_audit_records(
    tmp_path: Path,
) -> None:
    from concurrent.futures import ThreadPoolExecutor

    store = _make_store(tmp_path)
    repo = CountingProductReadRepository({DOC_ID: _record()})
    app = create_app(
        repo,
        token_verifier=SyntheticFixedTokenVerifier(),
        audit_store=store,
    )

    def one_read(index: int) -> int:
        with TestClient(app, headers=AUTH_HEADERS) as client:
            response = client.get(f"/product/read/{DOC_ID}")
            return response.status_code

    with ThreadPoolExecutor(max_workers=4) as pool:
        statuses = list(pool.map(one_read, range(8)))
    assert statuses == [200] * 8
    report = store.read_verify()
    assert report.ok
    assert report.high_water_mark == 16
    assert report.pre_count == 8
    assert report.terminal_count == 8
    assert report.closure_count == 8
    assert report.dangling_pre == ()
    assert report.sequence_gaps == ()
    assert len({event["correlation_id"] for event in store.list_events()}) == 8