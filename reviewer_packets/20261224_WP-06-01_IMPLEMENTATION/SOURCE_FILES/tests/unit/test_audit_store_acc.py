"""Unit tests for the WP-06-01 local ACC reference implementation."""

from __future__ import annotations

import json
import os
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from icpdf.api.audit_store import (
    AuditCommitCoordinator,
    AuditUnavailableError,
    ClosureConflictError,
    IdempotencyConflictError,
    LocalImmutableObjectStore,
    NotLeaderError,
    RecoveryRequiredError,
    RetentionPolicy,
    VerifyReport,
)


def _coordinator(
    tmp_path: Path,
    *,
    leader_id: str = "test-acc-leader",
    retention_days: int = 180,
    lease_seconds: float = 30.0,
    request_lease_seconds: float = 300.0,
) -> tuple[AuditCommitCoordinator, LocalImmutableObjectStore]:
    object_store = LocalImmutableObjectStore(tmp_path / "objects")
    acc = AuditCommitCoordinator(
        tmp_path / "acc.sqlite3",
        object_store,
        leader_id=leader_id,
        retention_policy=RetentionPolicy(retention_days),
        lease_seconds=lease_seconds,
        request_lease_seconds=request_lease_seconds,
    )
    return acc, object_store


def _pre(acc: AuditCommitCoordinator, key: str = "pre-1", now: float | None = None):
    return acc.append_pre(
        idempotency_key=key,
        operation="product.read",
        correlation_id=f"corr-{key}",
        caller_client_id="client-synthetic",
        client_ip="127.0.0.1",
        request_parameter_names=("document_id",),
        now=now,
    )


def _terminal(
    acc: AuditCommitCoordinator,
    pre_seq: int,
    key: str = "term-1",
    *,
    outcome: str = "success",
    reason: str = "read_succeeded",
    status_code: int = 200,
    now: float | None = None,
):
    return acc.append_terminal(
        original_pre_seq=pre_seq,
        idempotency_key=key,
        operation="product.read",
        correlation_id=f"corr-{key}",
        outcome=outcome,
        reason=reason,
        status_code=status_code,
        caller_client_id="client-synthetic",
        client_ip="127.0.0.1",
        request_parameter_names=("document_id",),
        now=now,
    )


def test_pre_terminal_pair_is_globally_sequenced_and_verifies(tmp_path: Path) -> None:
    acc, _ = _coordinator(tmp_path)
    pre = _pre(acc)
    term = _terminal(acc, pre.seq)
    assert pre.seq == 1
    assert term.seq == 2
    assert pre.commit_seq == 1
    assert term.commit_seq == 2
    report = acc.read_verify()
    assert report.ok
    assert report.high_water_mark == 2
    assert report.commit_seq == 2
    assert report.pre_count == 1
    assert report.terminal_count == 1
    assert report.closure_count == 1
    assert report.dangling_pre == ()
    assert report.sequence_gaps == ()
    assert report.retention_days == 180
    assert report.retention_until_records == tuple(
        sorted(report.retention_until_records)
    )
    assert all(record[1].endswith("Z") for record in report.retention_until_records)
    assert report.object_integrity_errors == ()
    assert report.manifest_integrity_errors == ()
    assert report.closure_integrity_errors == ()


def test_d15_fields_are_preserved_and_sensitive_values_are_not_stored(tmp_path: Path) -> None:
    acc, _ = _coordinator(tmp_path)
    pre = acc.append_pre(
        idempotency_key="pre-d15",
        operation="product.read",
        correlation_id="corr-d15",
        caller_client_id="client-d15",
        client_ip="203.0.113.10",
        request_parameter_names=("document_id",),
    )
    term = acc.append_terminal(
        original_pre_seq=pre.seq,
        idempotency_key="term-d15",
        operation="product.read",
        correlation_id="corr-d15",
        outcome="success",
        reason="read_succeeded",
        status_code=200,
        caller_client_id="client-d15",
        client_ip="203.0.113.10",
        request_parameter_names=("document_id",),
    )
    pre_event = acc.get_event(pre.seq)
    term_event = acc.get_event(term.seq)
    assert pre_event is not None and term_event is not None
    for event in (pre_event, term_event):
        assert event["operation"] == "product.read"
        assert event["correlation_id"] == "corr-d15"
        assert event["caller_client_id"] == "client-d15"
        assert event["client_ip"] == "203.0.113.10"
        assert event["request_parameter_names"] == ["document_id"]
        assert event["seq"] in (1, 2)
        assert event["event_id"]
        assert event["created_at"].endswith("Z")
        assert event["retention_days"] == 180
        assert event["retention_until"].endswith("Z")
    assert term_event["outcome"] == "success"
    assert term_event["reason"] == "read_succeeded"
    assert term_event["status_code"] == 200
    assert term_event["original_pre_seq"] == pre.seq
    serialized = json.dumps(acc.list_events(), sort_keys=True)
    assert "document_id" in serialized  # the allow-listed name, not a value
    assert "doc-synthetic-value-must-not-appear" not in serialized
    assert "Authorization" not in serialized
    assert "secret" not in serialized.lower()


def test_pre_retry_is_idempotent_and_rejects_different_content(tmp_path: Path) -> None:
    acc, _ = _coordinator(tmp_path)
    first = _pre(acc, "pre-idem")
    second = _pre(acc, "pre-idem")
    assert second.seq == first.seq
    assert second.reused is True
    assert first.reused is False
    assert acc.read_verify().high_water_mark == 1
    with pytest.raises(IdempotencyConflictError):
        acc.append_pre(
            idempotency_key="pre-idem",
            operation="product.read",
            correlation_id="different-correlation",
            caller_client_id="client-synthetic",
            client_ip="127.0.0.1",
            request_parameter_names=("document_id",),
        )
    assert acc.read_verify().high_water_mark == 1


def test_terminal_retry_is_idempotent_and_different_proposal_creates_conflict(
    tmp_path: Path,
) -> None:
    acc, _ = _coordinator(tmp_path)
    pre = _pre(acc, "pre-conflict")
    first = _terminal(acc, pre.seq, "term-first")
    retry = _terminal(acc, pre.seq, "term-first")
    assert retry.seq == first.seq
    assert retry.reused is True
    with pytest.raises(ClosureConflictError) as exc_info:
        _terminal(
            acc,
            pre.seq,
            "term-second",
            outcome="rejected",
            reason="resource_not_found",
            status_code=403,
        )
    assert exc_info.value.conflict_seq == 3
    report = acc.read_verify()
    assert report.ok
    assert report.high_water_mark == 3
    assert report.conflict_count == 1
    assert report.closure_count == 1
    conflict = acc.get_event(3)
    assert conflict is not None
    assert conflict["event_type"] == "CONFLICT"
    assert conflict["original_pre_seq"] == pre.seq
    assert conflict["existing_closure"]["effective_event_seq"] == first.seq


def test_recovery_closure_arbitrates_unique_effective_closure(tmp_path: Path) -> None:
    acc, _ = _coordinator(tmp_path)
    pre = _pre(acc, "pre-recovery")
    closure = acc.create_recovery_closure(
        original_pre_seq=pre.seq,
        idempotency_key="recovery:1:lease_expired",
        terminal_status="INTERRUPTED",
        reason="pre_lease_expired",
        closure_actor="recovery-worker",
        closure_source="lease_expired",
    )
    assert closure.seq == 2
    with pytest.raises(ClosureConflictError) as exc_info:
        _terminal(acc, pre.seq, "late-terminal")
    assert exc_info.value.conflict_seq == 3
    report = acc.read_verify()
    assert report.ok
    assert report.recovery_closure_count == 1
    assert report.conflict_count == 1
    assert report.dangling_pre == ()


def test_recover_stale_pres_creates_interrupted_recovery_closure(tmp_path: Path) -> None:
    acc, _ = _coordinator(tmp_path, request_lease_seconds=5.0)
    pre = _pre(acc, "pre-stale", now=1_000.0)
    assert pre.seq == 1
    assert acc.read_verify().dangling_pre == (1,)
    fresh = _pre(acc, "pre-fresh", now=1_004.0)
    results = acc.recover_stale_pres(now=1_006.0)
    assert [result.seq for result in results] == [3]
    assert results[0].event_type == "RECOVERY_CLOSURE"
    assert acc.read_verify().dangling_pre == (fresh.seq,)
    event = acc.get_event(3)
    assert event is not None
    assert event["terminal_status"] == "INTERRUPTED"
    assert event["original_pre_seq"] == 1
    assert event["closure_source"] == "lease_expired"


def test_retention_policy_is_configurable_and_not_hardcoded(tmp_path: Path) -> None:
    acc, _ = _coordinator(tmp_path, retention_days=30)
    created = 1_767_225_600.0  # 2026-01-01T00:00:00Z
    pre = _pre(acc, "pre-retention", now=created)
    assert pre.retention_until == "2026-01-31T00:00:00Z"
    report = acc.read_verify()
    assert report.retention_days == 30
    assert report.retention_until_records == ((1, "2026-01-31T00:00:00Z"),)
    assert acc.list_retention_due(now=created + 15 * 86400) == []
    assert acc.list_retention_due(now=created + 31 * 86400) == [
        {"seq": 1, "event_type": "PRE", "retention_until": "2026-01-31T00:00:00Z"}
    ]
    with pytest.raises(ValueError):
        RetentionPolicy(0)
    with pytest.raises(ValueError):
        RetentionPolicy(36501)
    with pytest.raises(ValueError):
        RetentionPolicy(True)  # type: ignore[arg-type]


def test_leader_fencing_rejects_stale_leader(tmp_path: Path) -> None:
    first, _ = _coordinator(tmp_path, leader_id="leader-a", lease_seconds=10.0)
    second, _ = _coordinator(tmp_path, leader_id="leader-b", lease_seconds=10.0)
    now = time.time()
    # The first instance acquired leadership during construction.
    token_a = first.acquire_leadership(now=now)
    assert token_a == 1
    with pytest.raises(NotLeaderError):
        second.acquire_leadership(now=now + 1.0)
    token_b = second.acquire_leadership(now=now + 20.0)
    assert token_b == 2
    with pytest.raises(NotLeaderError):
        _pre(first, "stale-leader-pre", now=now + 21.0)
    assert second.read_verify().high_water_mark == 0


def test_open_intent_blocks_new_commits_until_recovery(tmp_path: Path) -> None:
    acc, object_store = _coordinator(tmp_path)
    original_put = object_store.put_if_absent

    def crash_after_intent(key: str, data: bytes):
        if key.startswith("events/"):
            raise KeyboardInterrupt("simulated process interruption after T0")
        return original_put(key, data)

    object_store.put_if_absent = crash_after_intent  # type: ignore[method-assign]
    with pytest.raises(KeyboardInterrupt):
        _pre(acc, "pre-interrupted")
    # T0 left an OPEN intent; a subsequent append must not overwrite it.
    object_store.put_if_absent = original_put  # type: ignore[method-assign]
    with pytest.raises(RecoveryRequiredError):
        _pre(acc, "pre-blocked")
    recovered = acc.recover_pending()
    assert len(recovered) == 1
    assert recovered[0].event_type == "CONTROL_ABORT"
    assert recovered[0].seq == 1
    report = acc.read_verify()
    assert report.ok
    assert report.control_abort_count == 1
    assert report.high_water_mark == 1
    assert report.dangling_pre == ()


def test_object_write_failure_is_closed_with_control_abort(tmp_path: Path) -> None:
    acc, object_store = _coordinator(tmp_path)
    original_put = object_store.put_if_absent

    def fail_event_write(key: str, data: bytes):
        if key.startswith("events/"):
            raise OSError("synthetic object store write failure")
        return original_put(key, data)

    object_store.put_if_absent = fail_event_write  # type: ignore[method-assign]
    with pytest.raises(AuditUnavailableError):
        _pre(acc, "pre-write-failure")
    object_store.put_if_absent = original_put  # type: ignore[method-assign]
    report = acc.read_verify()
    assert report.ok
    assert report.control_abort_count == 1
    assert report.high_water_mark == 1
    event = acc.get_event(1)
    assert event is not None
    assert event["event_type"] == "CONTROL_ABORT"
    assert "synthetic object store write failure" not in json.dumps(event)


def test_crash_after_t1_manifest_is_recovered_from_transaction_log(tmp_path: Path) -> None:
    acc, _ = _coordinator(tmp_path)
    original_confirm = acc._materialize_and_confirm

    def crash_before_manifest(commit_seq: int, now_ts: float) -> None:
        raise KeyboardInterrupt("simulated crash before manifest confirmation")

    acc._materialize_and_confirm = crash_before_manifest  # type: ignore[method-assign]
    with pytest.raises(KeyboardInterrupt):
        _pre(acc, "pre-pending-manifest")
    acc._materialize_and_confirm = original_confirm  # type: ignore[method-assign]
    with pytest.raises(RecoveryRequiredError):
        _pre(acc, "pre-blocked-by-pending")
    recovered = acc.recover_pending()
    assert recovered and recovered[0].seq == 1
    report = acc.read_verify()
    assert report.manifest_integrity_errors == ()
    assert report.object_integrity_errors == ()
    assert report.dangling_pre == (1,)
    _terminal(acc, 1, "term-after-recovery")
    final_report = acc.read_verify()
    assert final_report.ok
    assert final_report.high_water_mark == 2
    assert final_report.dangling_pre == ()


def test_new_leader_recovers_pending_intent_after_lease_expiry(tmp_path: Path) -> None:
    first, _ = _coordinator(tmp_path, leader_id="leader-1", lease_seconds=10.0)
    original_put = first.object_store.put_if_absent

    def crash(key: str, data: bytes):
        if key.startswith("events/"):
            raise KeyboardInterrupt("simulated crash")
        return original_put(key, data)

    first.object_store.put_if_absent = crash  # type: ignore[method-assign]
    with pytest.raises(KeyboardInterrupt):
        _pre(first, "pre-leader-crash")
    first.object_store.put_if_absent = original_put  # type: ignore[method-assign]
    now = time.time()
    second, _ = _coordinator(tmp_path, leader_id="leader-2", lease_seconds=10.0)
    assert second.acquire_leadership(now=now + 20.0) == 2
    recovered = second.recover_pending(now=now + 21.0)
    assert recovered[0].event_type == "CONTROL_ABORT"
    assert second.read_verify().ok
    with pytest.raises(NotLeaderError):
        _pre(first, "stale-after-fencing", now=now + 22.0)


def test_integrity_verification_detects_missing_object(tmp_path: Path) -> None:
    acc, object_store = _coordinator(tmp_path)
    pre = _pre(acc, "pre-tamper")
    _terminal(acc, pre.seq, "term-tamper")
    assert acc.read_verify().ok
    object_path = object_store.root / Path(pre.object_key)
    os.chmod(object_path, 0o600)
    object_path.unlink()
    report = acc.read_verify()
    assert not report.ok
    assert any("object missing" in error for error in report.object_integrity_errors)


def test_concurrent_commits_are_serialized_without_gaps_or_double_closure(
    tmp_path: Path,
) -> None:
    acc, _ = _coordinator(tmp_path)

    def one_request(index: int) -> tuple[int, int]:
        pre = _pre(acc, f"pre-concurrent-{index}")
        term = _terminal(acc, pre.seq, f"term-concurrent-{index}")
        return pre.seq, term.seq

    with ThreadPoolExecutor(max_workers=8) as pool:
        pairs = list(pool.map(one_request, range(12)))
    pre_seqs = sorted(pre_seq for pre_seq, _ in pairs)
    term_seqs = sorted(term_seq for _, term_seq in pairs)
    assert sorted(pre_seqs + term_seqs) == list(range(1, 25))
    assert set(pre_seqs).isdisjoint(term_seqs)
    for pre_seq, term_seq in pairs:
        assert term_seq > pre_seq
    report = acc.read_verify()
    assert report.ok
    assert report.high_water_mark == 24
    assert report.event_count == 24
    assert report.closure_count == 12
    assert report.dangling_pre == ()
    assert report.sequence_gaps == ()


def test_verify_report_serializes_to_plain_dict(tmp_path: Path) -> None:
    acc, _ = _coordinator(tmp_path)
    report: VerifyReport = acc.read_verify()
    data = report.as_dict()
    assert isinstance(data["dangling_pre"], list)
    assert isinstance(data["retention_until_records"], list)
    assert data["ok"] is True