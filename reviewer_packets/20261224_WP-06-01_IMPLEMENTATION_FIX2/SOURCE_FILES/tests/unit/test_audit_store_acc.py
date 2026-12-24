"""Unit tests for the WP-06-01 local ACC reference implementation."""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from icpdf.api.audit_store import (
    AuditCommitCoordinator,
    AuditIntegrityError,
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


def _update_events_sql(acc: AuditCommitCoordinator, sql: str, params: tuple) -> None:
    conn = sqlite3.connect(str(acc.db_path), isolation_level=None)
    try:
        conn.execute("BEGIN IMMEDIATE")
        conn.execute(sql, params)
        conn.execute("COMMIT")
    finally:
        conn.close()


def test_sqlite_event_json_tamper_fails_read_verify_and_get_event(
    tmp_path: Path,
) -> None:
    acc, _ = _coordinator(tmp_path)
    pre = _pre(acc, "pre-tamper-json", now=1_700_000_000.0)
    term = _terminal(acc, pre.seq, "term-tamper-json", now=1_700_000_010.0)
    assert acc.read_verify().ok is True
    assert acc.get_event(pre.seq) is not None

    original = acc.get_event(pre.seq)
    assert original is not None
    tampered = {k: v for k, v in original.items() if k != "_record"}
    tampered["caller_client_id"] = "tampered-unverified-marker"
    tampered_json = json.dumps(tampered, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    _update_events_sql(
        acc,
        "UPDATE events SET event_json = ? WHERE seq = ?",
        (tampered_json, pre.seq),
    )

    report = acc.read_verify()
    assert report.ok is False
    assert any(
        f"seq={pre.seq}: event_json differs from immutable object" in error
        for error in report.object_integrity_errors
    )

    with pytest.raises(AuditIntegrityError) as excinfo:
        acc.get_event(pre.seq)
    assert "tampered-unverified-marker" not in str(excinfo.value)
    with pytest.raises(AuditIntegrityError):
        acc.list_events()

    # Untouched record is still verifiable and returned normally.
    assert acc.get_event(term.seq)["seq"] == term.seq


def test_sqlite_payload_hash_tamper_and_rehashed_json_detected(
    tmp_path: Path,
) -> None:
    acc, _ = _coordinator(tmp_path)
    pre = _pre(acc, "pre-tamper-hash", now=1_700_000_000.0)

    # Case A: only payload_hash column altered while event_json/object stay intact.
    _update_events_sql(
        acc,
        "UPDATE events SET payload_hash = ? WHERE seq = ?",
        ("0" * 64, pre.seq),
    )
    report = acc.read_verify()
    assert report.ok is False
    assert any("payload_hash mismatch" in e for e in report.object_integrity_errors)
    with pytest.raises(AuditIntegrityError):
        acc.get_event(pre.seq)

    # Case B: attacker alters both event_json and payload_hash consistently,
    # but cannot update the immutable object; byte comparison must catch it.
    stored = json.loads(
        acc._get_event_row(pre.seq)["event_json"]  # type: ignore[index]
    )
    stored["client_ip"] = "203.0.113.99"
    forged_json = json.dumps(
        stored, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    forged_hash = hashlib.sha256(forged_json.encode("utf-8")).hexdigest()
    _update_events_sql(
        acc,
        "UPDATE events SET event_json = ?, payload_hash = ? WHERE seq = ?",
        (forged_json, forged_hash, pre.seq),
    )
    report2 = acc.read_verify()
    assert report2.ok is False
    assert any(
        "event_json differs from immutable object" in e
        for e in report2.object_integrity_errors
    )
    with pytest.raises(AuditIntegrityError):
        acc.get_event(pre.seq)


def test_recovery_and_abort_records_pass_integrity_crosscheck(
    tmp_path: Path,
) -> None:
    acc, _ = _coordinator(tmp_path)
    pre_closed = _pre(acc, "pre-closed", now=1_700_000_000.0)
    _terminal(acc, pre_closed.seq, "term-closed", now=1_700_000_005.0)
    _pre(acc, "pre-dangling", now=1_700_000_020.0)

    recovered = acc.recover_stale_pres(now=1_700_000_400.0)
    assert len(recovered) == 1
    assert acc.read_verify().ok is True
    for event in acc.list_events():
        assert event["seq"] >= 1

    # Inject a failed write after object materialization? Use non-object failure
    # by directly verifying a CONTROL_ABORT produced by recovery of an open intent.
    acc2_root = tmp_path / "abort_case"
    acc2_root.mkdir()
    acc2, obj_store = _coordinator(acc2_root)

    original_put = obj_store.put_if_absent

    def failing_put(key: str, data: bytes) -> object:
        if key.startswith("events/"):
            raise RuntimeError("simulated object write failure")
        return original_put(key, data)

    obj_store.put_if_absent = failing_put  # type: ignore[method-assign]
    try:
        with pytest.raises(Exception):
            _pre(acc2, "pre-abort")
    finally:
        obj_store.put_if_absent = original_put  # type: ignore[method-assign]

    assert acc2.read_verify().ok is True
    abort_events = [e for e in acc2.list_events() if e["event_type"] == "CONTROL_ABORT"]
    assert len(abort_events) == 1
    assert acc2.get_event(abort_events[0]["seq"])["event_type"] == "CONTROL_ABORT"


def test_t1_rejects_open_intent_from_stale_fencing_token(tmp_path: Path) -> None:
    object_store = LocalImmutableObjectStore(tmp_path / "objects")
    db_path = tmp_path / "acc.sqlite3"
    shared_leader = "shared-leader-id"
    acc_a = AuditCommitCoordinator(
        db_path,
        object_store,
        leader_id=shared_leader,
        lease_seconds=10.0,
    )
    acc_b = AuditCommitCoordinator(
        db_path,
        object_store,
        leader_id=shared_leader,
        lease_seconds=10.0,
    )
    with acc_a._transaction() as conn:
        initial_row = conn.execute(
            "SELECT fencing_token, lease_expires_at FROM acc_state WHERE singleton = 1"
        ).fetchone()
        token_a = int(initial_row["fencing_token"])
        lease_expires_at = float(initial_row["lease_expires_at"])

    takeover_done = False
    original_put = object_store.put_if_absent

    def takeover_during_object_write(key: str, data: bytes) -> object:
        nonlocal takeover_done
        ref = original_put(key, data)
        if key.startswith("events/") and not takeover_done:
            takeover_done = True
            acc_b.acquire_leadership(now=lease_expires_at + 1.0)
        return ref

    object_store.put_if_absent = takeover_during_object_write  # type: ignore[method-assign]
    try:
        with pytest.raises(NotLeaderError, match="fencing epoch"):
            _pre(acc_a, "pre-stale-fencing")
    finally:
        object_store.put_if_absent = original_put  # type: ignore[method-assign]

    assert takeover_done is True
    # T1 rolled back: no PRE committed, sequence high-water mark still 0.
    with acc_b._transaction() as conn:
        committed = conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]
        state = conn.execute(
            "SELECT high_water_mark, open_intent_id FROM acc_state WHERE singleton = 1"
        ).fetchone()
    assert int(committed) == 0
    assert int(state["high_water_mark"]) == 0
    assert state["open_intent_id"] is not None

    # Recovery closes the stale intent with CONTROL_ABORT without reusing epoch 1.
    acc_b.recover_pending()
    report = acc_b.read_verify()
    assert report.ok is True
    assert report.dangling_pre == ()
    assert report.high_water_mark == 1
    event1 = acc_b.get_event(1)
    assert event1 is not None
    assert event1["event_type"] == "CONTROL_ABORT"
def test_sqlite_status_column_tamper_fails_verify_and_get_event(tmp_path: Path) -> None:
    acc, _ = _coordinator(tmp_path)
    pre = _pre(acc, "pre-status-tamper")
    _terminal(acc, pre.seq, "term-status-tamper")
    assert acc.read_verify().ok is True

    # status is not in event_json; it is bound by the immutable Manifest.
    _update_events_sql(
        acc,
        "UPDATE events SET status = ? WHERE seq = ?",
        ("COMMITTED_ABORTED", pre.seq),
    )
    report = acc.read_verify()
    assert report.ok is False
    assert report.object_integrity_errors == ()
    assert any(
        f"seq={pre.seq}: status differs from manifest" in e
        for e in report.manifest_integrity_errors
    )
    with pytest.raises(AuditIntegrityError) as excinfo:
        acc.get_event(pre.seq)
    assert "status differs from manifest" in str(excinfo.value)
    with pytest.raises(AuditIntegrityError):
        acc.list_events()


def test_sqlite_commit_seq_column_tamper_fails_verify_and_get_event(
    tmp_path: Path,
) -> None:
    acc, _ = _coordinator(tmp_path)
    pre = _pre(acc, "pre-cs-tamper")
    term = _terminal(acc, pre.seq, "term-cs-tamper")
    assert acc.read_verify().ok is True

    # Point event seq=1 at the existing manifest for commit_seq=2.
    _update_events_sql(
        acc,
        "UPDATE events SET commit_seq = ? WHERE seq = ?",
        (term.commit_seq, pre.seq),
    )
    report = acc.read_verify()
    assert report.ok is False
    assert report.object_integrity_errors == ()
    assert any(
        f"seq={pre.seq}:" in e for e in report.manifest_integrity_errors
    )
    with pytest.raises(AuditIntegrityError):
        acc.get_event(pre.seq)
    with pytest.raises(AuditIntegrityError):
        acc.list_events()

    # Also test a non-existent commit_seq.
    _update_events_sql(
        acc,
        "UPDATE events SET commit_seq = ? WHERE seq = ?",
        (999, pre.seq),
    )
    report_missing = acc.read_verify()
    assert report_missing.ok is False
    assert any(
        "manifest row missing" in e for e in report_missing.manifest_integrity_errors
    )
    with pytest.raises(AuditIntegrityError):
        acc.get_event(pre.seq)


def test_manifest_records_tamper_detected_against_object(tmp_path: Path) -> None:
    acc, _ = _coordinator(tmp_path)
    pre = _pre(acc, "pre-mrec-tamper")
    _terminal(acc, pre.seq, "term-mrec-tamper")
    clean = acc.get_event(pre.seq)
    assert clean is not None
    # Unverified SQLite-only idempotency_key is not exposed as verified metadata.
    assert "idempotency_key" not in clean["_record"]

    with acc._transaction() as conn:
        mrow = conn.execute(
            "SELECT manifest_body, manifest_sha256 FROM pending_manifest WHERE commit_seq = ?",
            (pre.commit_seq,),
        ).fetchone()
    body = json.loads(str(mrow["manifest_body"]))
    body["records"][0]["status"] = "COMMITTED_ABORTED"
    forged_body = json.dumps(body, sort_keys=True, separators=(",", ":"))
    forged_sha = hashlib.sha256(forged_body.encode("utf-8")).hexdigest()

    conn = sqlite3.connect(str(acc.db_path), isolation_level=None)
    try:
        conn.execute("BEGIN IMMEDIATE")
        conn.execute(
            "UPDATE pending_manifest SET manifest_body = ?, manifest_sha256 = ? "
            "WHERE commit_seq = ?",
            (forged_body, forged_sha, pre.commit_seq),
        )
        conn.execute("COMMIT")
    finally:
        conn.close()

    report = acc.read_verify()
    assert report.ok is False
    assert report.manifest_integrity_errors
    with pytest.raises(AuditIntegrityError):
        acc.get_event(pre.seq)


@pytest.mark.parametrize(
    ("column", "bad_value"),
    [
        ("created_at", "2030-01-01T00:00:00Z"),
        ("retention_until", "2099-01-01T00:00:00Z"),
        ("terminal_status", "FAILED"),
        ("closure_type", "RECOVERY_CLOSURE"),
        ("original_pre_seq", 999),
    ],
)
def test_other_record_metadata_columns_are_crosschecked(
    tmp_path: Path, column: str, bad_value: object
) -> None:
    acc, _ = _coordinator(tmp_path)
    pre = _pre(acc, f"pre-col-{column}")
    term = _terminal(acc, pre.seq, f"term-col-{column}")
    target_seq = term.seq if column in {"terminal_status", "closure_type", "original_pre_seq"} else pre.seq

    _update_events_sql(
        acc,
        f"UPDATE events SET {column} = ? WHERE seq = ?",
        (bad_value, target_seq),
    )
    report = acc.read_verify()
    assert report.ok is False
    with pytest.raises(AuditIntegrityError) as excinfo:
        acc.get_event(target_seq)
    assert "integrity verification failed" in str(excinfo.value)
    with pytest.raises(AuditIntegrityError):
        acc.list_events()
