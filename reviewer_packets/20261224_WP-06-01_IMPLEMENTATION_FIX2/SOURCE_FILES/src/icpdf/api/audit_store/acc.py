"""Local ACC (Audit Commit Coordinator) reference implementation.

The coordinator serializes commits through a SQLite transaction log, enforces
a single active leader with a monotonically increasing fencing token, uses a
single-flight ``open_intent`` slot, materializes immutable objects and ordered
commit manifests, and arbitrates terminal/recovery closures through a unique
``original_pre_seq`` constraint.

It is intentionally a non-production reference implementation: local files are
write-once but are not cloud ComplianceMode WORM. See
``docs/WP-06-01_INDEPENDENT_AUDIT_STORAGE_IMPLEMENTATION.md`` for the deployment
boundary.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
import threading
import time
import uuid
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterator

from icpdf.api.audit_store.models import (
    GENESIS_HASH,
    AppendResult,
    AuditIntegrityError,
    AuditUnavailableError,
    ClosureConflictError,
    IdempotencyConflictError,
    NotLeaderError,
    ObjectConflictError,
    RecoveryRequiredError,
    RetentionPolicy,
    VerifyReport,
    iso_time,
    normalize_request_parameter_names,
    time_from_value,
    validate_event_metadata,
)
from icpdf.api.audit_store.object_store import AuditObjectStore, sha256_bytes
from icpdf.api.audit_store.schema import load_schema_sql

_DB_LOCKS_GUARD = threading.Lock()
_DB_LOCKS: dict[str, threading.RLock] = {}

# Metadata fields added to the business content dict by _build_payload (and
# the equivalent wrapper for CONTROL_ABORT). Stripping exactly these keys from
# the stored event JSON recovers the canonical business content whose SHA-256
# is persisted as events.payload_hash.
_WRAPPER_METADATA_FIELDS = frozenset(
    {
        "seq",
        "event_id",
        "object_key",
        "created_at",
        "timestamp",
        "retention_days",
        "retention_until",
        "lease_expires_at",
    }
)


def _lock_for(db_path: Path) -> threading.RLock:
    key = str(db_path)
    with _DB_LOCKS_GUARD:
        lock = _DB_LOCKS.get(key)
        if lock is None:
            lock = threading.RLock()
            _DB_LOCKS[key] = lock
        return lock


def canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _content_hash(content: dict[str, Any]) -> str:
    return hashlib.sha256(canonical_json(content).encode("utf-8")).hexdigest()


def _derive_terminal_status(outcome: str) -> str:
    mapping = {
        "success": "SUCCESS",
        "rejected": "REJECTED",
        "server_error": "FAILED",
    }
    try:
        return mapping[outcome]
    except KeyError:
        raise ValueError(f"cannot derive terminal_status from outcome {outcome!r}") from None


@dataclass(frozen=True)
class _RecordSpec:
    event_type: str
    content: dict[str, Any]
    object_prefix: str
    original_pre_seq: int | None = None
    terminal_status: str | None = None
    closure_type: str | None = None
    closure_actor: str | None = None
    closure_source: str | None = None
    recovery_event_id: str | None = None
    require_existing_pre: bool = False
    enforce_unique_closure: bool = False


class AuditCommitCoordinator:
    """Single-leader local ACC backed by SQLite + write-once objects."""

    def __init__(
        self,
        db_path: str | Path,
        object_store: AuditObjectStore,
        *,
        leader_id: str | None = None,
        retention_policy: RetentionPolicy | None = None,
        lease_seconds: float = 30.0,
        request_lease_seconds: float = 300.0,
    ) -> None:
        if lease_seconds <= 0:
            raise ValueError("lease_seconds must be positive")
        if request_lease_seconds <= 0:
            raise ValueError("request_lease_seconds must be positive")
        self.db_path = Path(db_path).resolve()
        self.object_store = object_store
        self.leader_id = leader_id or f"acc-{uuid.uuid4().hex[:12]}"
        self.retention_policy = retention_policy or RetentionPolicy()
        self.lease_seconds = float(lease_seconds)
        self.request_lease_seconds = float(request_lease_seconds)
        self._lock = _lock_for(self.db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    # ------------------------------------------------------------------
    # database / lease helpers
    # ------------------------------------------------------------------
    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(
            str(self.db_path),
            timeout=30.0,
            isolation_level=None,
            check_same_thread=False,
        )
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("PRAGMA busy_timeout=30000")
        conn.execute("PRAGMA synchronous=FULL")
        return conn

    @contextmanager
    def _transaction(self, immediate: bool = False) -> Iterator[sqlite3.Connection]:
        conn = self._connect()
        try:
            conn.execute("BEGIN IMMEDIATE" if immediate else "BEGIN")
            yield conn
            conn.execute("COMMIT")
        except BaseException:
            try:
                conn.execute("ROLLBACK")
            except sqlite3.Error:
                pass
            raise
        finally:
            conn.close()

    def _initialize(self) -> None:
        schema = load_schema_sql()
        with self._lock:
            conn = self._connect()
            try:
                conn.execute("PRAGMA journal_mode=WAL")
                conn.executescript(schema)
                conn.execute("BEGIN IMMEDIATE")
                row = conn.execute(
                    "SELECT singleton FROM acc_state WHERE singleton = 1"
                ).fetchone()
                if row is None:
                    conn.execute(
                        "INSERT INTO acc_state (singleton, high_water_mark, commit_seq, "
                        "head_hash, fencing_token, leader_id, lease_expires_at, open_intent_id) "
                        "VALUES (1, 0, 0, ?, 0, NULL, NULL, NULL)",
                        (GENESIS_HASH,),
                    )
                try:
                    self._acquire_leader_in_tx(conn, time.time())
                except NotLeaderError:
                    # A standby instance may be constructed while another
                    # leader holds a valid lease; it can call
                    # acquire_leadership() after the lease expires.
                    pass
                conn.execute("COMMIT")
            except BaseException:
                try:
                    conn.execute("ROLLBACK")
                except sqlite3.Error:
                    pass
                raise
            finally:
                conn.close()

    @staticmethod
    def _now_ts(now: float | None) -> float:
        return time.time() if now is None else float(now)

    @staticmethod
    def _state(conn: sqlite3.Connection) -> sqlite3.Row:
        row = conn.execute(
            "SELECT * FROM acc_state WHERE singleton = 1"
        ).fetchone()
        if row is None:
            raise AuditUnavailableError("ACC state row is missing")
        return row

    def _acquire_leader_in_tx(
        self, conn: sqlite3.Connection, now_ts: float
    ) -> int:
        state = self._state(conn)
        lease_expires_at = state["lease_expires_at"]
        if (
            state["leader_id"] == self.leader_id
            and lease_expires_at is not None
            and lease_expires_at > now_ts
        ):
            conn.execute(
                "UPDATE acc_state SET lease_expires_at = ? WHERE singleton = 1",
                (now_ts + self.lease_seconds,),
            )
            return int(state["fencing_token"])
        if (
            state["leader_id"] is None
            or lease_expires_at is None
            or lease_expires_at <= now_ts
        ):
            new_token = int(state["fencing_token"]) + 1
            conn.execute(
                "UPDATE acc_state SET leader_id = ?, lease_expires_at = ?, "
                "fencing_token = ? WHERE singleton = 1",
                (self.leader_id, now_ts + self.lease_seconds, new_token),
            )
            conn.execute(
                "INSERT INTO transaction_log (seq, commit_seq, record_type, status, detail, created_at) "
                "VALUES (NULL, NULL, 'LEADER_ACQUIRED', 'COMMITTED', ?, ?)",
                (f"leader={self.leader_id};fencing_token={new_token}", iso_time(now_ts)),
            )
            return new_token
        raise NotLeaderError(
            f"ACC leader lease is held by another leader until {lease_expires_at}"
        )

    def _ensure_leader(self, conn: sqlite3.Connection, now_ts: float) -> int:
        state = self._state(conn)
        lease_expires_at = state["lease_expires_at"]
        if (
            state["leader_id"] != self.leader_id
            or lease_expires_at is None
            or lease_expires_at <= now_ts
        ):
            raise NotLeaderError(
                "this ACC instance does not hold the current leader lease"
            )
        conn.execute(
            "UPDATE acc_state SET lease_expires_at = ? WHERE singleton = 1",
            (max(float(lease_expires_at), now_ts + self.lease_seconds),),
        )
        return int(state["fencing_token"])

    def acquire_leadership(self, *, now: float | None = None) -> int:
        """Acquire or renew the single leader lease; return fencing token."""

        now_ts = self._now_ts(now)
        with self._lock:
            with self._transaction(immediate=True) as conn:
                return self._acquire_leader_in_tx(conn, now_ts)

    # ------------------------------------------------------------------
    # payload / result helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _result_from_row(row: sqlite3.Row, *, reused: bool = False) -> AppendResult:
        return AppendResult(
            seq=int(row["seq"]),
            commit_seq=int(row["commit_seq"]),
            event_id=str(row["event_id"]),
            event_type=str(row["event_type"]),
            idempotency_key=str(row["idempotency_key"] or ""),
            payload_hash=str(row["payload_hash"]),
            object_key=str(row["object_key"]),
            object_sha256=str(row["object_sha256"]),
            retention_until=str(row["retention_until"]),
            created_at=str(row["created_at"]),
            reused=reused,
        )

    @staticmethod
    def _row_for_seq(conn: sqlite3.Connection, seq: int) -> sqlite3.Row | None:
        return conn.execute("SELECT * FROM events WHERE seq = ?", (seq,)).fetchone()

    @staticmethod
    def _existing_by_idempotency(
        conn: sqlite3.Connection, idempotency_key: str
    ) -> sqlite3.Row | None:
        return conn.execute(
            "SELECT * FROM events WHERE idempotency_key = ? LIMIT 1",
            (idempotency_key,),
        ).fetchone()

    def _check_existing(
        self, conn: sqlite3.Connection, idempotency_key: str, content_hash: str
    ) -> AppendResult | None:
        existing = self._existing_by_idempotency(conn, idempotency_key)
        if existing is None:
            return None
        if existing["payload_hash"] != content_hash:
            raise IdempotencyConflictError(
                "idempotency key already used with a different payload hash"
            )
        return self._result_from_row(existing, reused=True)

    @staticmethod
    def _build_payload(
        spec: _RecordSpec,
        *,
        seq: int,
        event_id: str,
        object_key: str,
        created_at: str,
        retention_until: str,
        retention_days: int,
        lease_expires_at: float | None,
    ) -> dict[str, Any]:
        payload = dict(spec.content)
        payload.update(
            {
                "seq": seq,
                "event_id": event_id,
                "object_key": object_key,
                "created_at": created_at,
                "timestamp": created_at,
                "retention_days": retention_days,
                "retention_until": retention_until,
            }
        )
        if lease_expires_at is not None:
            payload["lease_expires_at"] = lease_expires_at
        return payload

    # ------------------------------------------------------------------
    # append APIs
    # ------------------------------------------------------------------
    def append_pre(
        self,
        *,
        idempotency_key: str,
        operation: str,
        correlation_id: str,
        caller_client_id: str | None = None,
        client_ip: str | None = None,
        request_parameter_names: tuple[str, ...] | list[str] = (),
        event_id: str | None = None,
        now: float | None = None,
    ) -> AppendResult:
        names = normalize_request_parameter_names(tuple(request_parameter_names))
        content: dict[str, Any] = {
            "event_type": "PRE",
            "operation": operation,
            "correlation_id": correlation_id,
            "outcome": "started",
            "reason": "request_started",
            "status_code": 0,
            "request_parameter_names": list(names),
            "request_lease_seconds": self.request_lease_seconds,
        }
        if caller_client_id is not None:
            content["caller_client_id"] = caller_client_id
        if client_ip is not None:
            content["client_ip"] = client_ip
        spec = _RecordSpec(
            event_type="PRE",
            content=content,
            object_prefix="events",
        )
        return self._commit_record(spec, idempotency_key=idempotency_key, event_id=event_id, now=now)

    def append_terminal(
        self,
        *,
        original_pre_seq: int | None,
        idempotency_key: str,
        operation: str,
        correlation_id: str,
        outcome: str,
        reason: str,
        status_code: int,
        caller_client_id: str | None = None,
        client_ip: str | None = None,
        request_parameter_names: tuple[str, ...] | list[str] = (),
        terminal_status: str | None = None,
        closure_type: str | None = None,
        closure_actor: str | None = None,
        closure_source: str | None = None,
        recovery_event_id: str | None = None,
        event_id: str | None = None,
        now: float | None = None,
    ) -> AppendResult:
        names = normalize_request_parameter_names(tuple(request_parameter_names))
        resolved_status = terminal_status or _derive_terminal_status(outcome)
        validate_event_metadata("TERMINAL", resolved_status)
        if original_pre_seq is not None:
            resolved_closure_type = closure_type or "NORMAL_TERMINAL"
            if resolved_closure_type != "NORMAL_TERMINAL":
                raise ValueError(
                    "append_terminal only creates NORMAL_TERMINAL closures; "
                    "use create_recovery_closure() for recovery closures"
                )
        else:
            resolved_closure_type = None
        content: dict[str, Any] = {
            "event_type": "TERMINAL",
            "operation": operation,
            "correlation_id": correlation_id,
            "outcome": outcome,
            "reason": reason,
            "status_code": status_code,
            "terminal_status": resolved_status,
            "request_parameter_names": list(names),
        }
        if caller_client_id is not None:
            content["caller_client_id"] = caller_client_id
        if client_ip is not None:
            content["client_ip"] = client_ip
        if original_pre_seq is not None:
            content["original_pre_seq"] = int(original_pre_seq)
            content["closure_type"] = resolved_closure_type
        if closure_actor is not None:
            content["closure_actor"] = closure_actor
        if closure_source is not None:
            content["closure_source"] = closure_source
        if recovery_event_id is not None:
            content["recovery_event_id"] = recovery_event_id
        content_hash = _content_hash(content)

        if original_pre_seq is not None:
            conflict = self._precheck_closure(
                original_pre_seq=int(original_pre_seq),
                idempotency_key=idempotency_key,
                content_hash=content_hash,
                conflict_reason="closure_conflict",
                rejected_event_type="TERMINAL",
                now=now,
            )
            if conflict is not None:
                existing, conflict_seq = conflict
                if existing is not None:
                    return existing
                raise ClosureConflictError(
                    "original_pre_seq already has a different effective closure",
                    conflict_seq=conflict_seq,
                )
        spec = _RecordSpec(
            event_type="TERMINAL",
            content=content,
            object_prefix="events",
            original_pre_seq=int(original_pre_seq) if original_pre_seq is not None else None,
            terminal_status=resolved_status,
            closure_type=resolved_closure_type,
            closure_actor=closure_actor,
            closure_source=closure_source,
            recovery_event_id=recovery_event_id,
            require_existing_pre=original_pre_seq is not None,
            enforce_unique_closure=original_pre_seq is not None,
        )
        return self._commit_record(spec, idempotency_key=idempotency_key, event_id=event_id, now=now)

    def create_recovery_closure(
        self,
        *,
        original_pre_seq: int,
        idempotency_key: str,
        terminal_status: str,
        reason: str,
        closure_actor: str,
        closure_source: str,
        recovery_event_id: str | None = None,
        event_id: str | None = None,
        now: float | None = None,
    ) -> AppendResult:
        if terminal_status not in {"INTERRUPTED", "OUTCOME_UNKNOWN"}:
            raise ValueError(
                "recovery closure without an existing terminal must be "
                "INTERRUPTED or OUTCOME_UNKNOWN"
            )
        original_pre_seq = int(original_pre_seq)
        content: dict[str, Any] = {
            "event_type": "RECOVERY_CLOSURE",
            "original_pre_seq": original_pre_seq,
            "terminal_status": terminal_status,
            "closure_type": "RECOVERY_CLOSURE",
            "closure_actor": closure_actor,
            "closure_source": closure_source,
            "reason": reason,
        }
        if recovery_event_id is not None:
            content["recovery_event_id"] = recovery_event_id
        content_hash = _content_hash(content)
        conflict = self._precheck_closure(
            original_pre_seq=original_pre_seq,
            idempotency_key=idempotency_key,
            content_hash=content_hash,
            conflict_reason="recovery_closure_conflict",
            rejected_event_type="RECOVERY_CLOSURE",
            now=now,
        )
        if conflict is not None:
            existing, conflict_seq = conflict
            if existing is not None:
                return existing
            raise ClosureConflictError(
                "original_pre_seq already has a different effective closure",
                conflict_seq=conflict_seq,
            )
        spec = _RecordSpec(
            event_type="RECOVERY_CLOSURE",
            content=content,
            object_prefix="closures",
            original_pre_seq=original_pre_seq,
            terminal_status=terminal_status,
            closure_type="RECOVERY_CLOSURE",
            closure_actor=closure_actor,
            closure_source=closure_source,
            recovery_event_id=recovery_event_id,
            require_existing_pre=True,
            enforce_unique_closure=True,
        )
        return self._commit_record(spec, idempotency_key=idempotency_key, event_id=event_id, now=now)

    # ------------------------------------------------------------------
    # closure conflict handling
    # ------------------------------------------------------------------
    def _precheck_closure(
        self,
        *,
        original_pre_seq: int,
        idempotency_key: str,
        content_hash: str,
        conflict_reason: str,
        rejected_event_type: str,
        now: float | None,
    ) -> tuple[AppendResult | None, int | None] | None:
        with self._lock:
            with self._transaction(immediate=False) as conn:
                closure = conn.execute(
                    "SELECT * FROM closures WHERE original_pre_seq = ?",
                    (original_pre_seq,),
                ).fetchone()
                if closure is None:
                    return None
                if (
                    closure["idempotency_key"] == idempotency_key
                    and closure["content_hash"] == content_hash
                ):
                    row = self._row_for_seq(conn, int(closure["effective_event_seq"]))
                    if row is None:
                        raise AuditIntegrityError(
                            "closure references missing effective event"
                        )
                    return self._result_from_row(row, reused=True), None
                existing_info = {
                    "effective_event_seq": int(closure["effective_event_seq"]),
                    "terminal_status": closure["terminal_status"],
                    "closure_type": closure["closure_type"],
                    "idempotency_key": closure["idempotency_key"],
                    "content_hash": closure["content_hash"],
                }
        conflict_result = self._record_conflict(
            original_pre_seq=original_pre_seq,
            existing_closure=existing_info,
            rejected_event_type=rejected_event_type,
            rejected_idempotency_key=idempotency_key,
            rejected_content_hash=content_hash,
            reason=conflict_reason,
            now=now,
        )
        return None, conflict_result.seq

    def _record_conflict(
        self,
        *,
        original_pre_seq: int,
        existing_closure: dict[str, Any],
        rejected_event_type: str,
        rejected_idempotency_key: str,
        rejected_content_hash: str,
        reason: str,
        now: float | None,
    ) -> AppendResult:
        content = {
            "event_type": "CONFLICT",
            "original_pre_seq": original_pre_seq,
            "existing_closure": existing_closure,
            "rejected_event_type": rejected_event_type,
            "rejected_idempotency_key": rejected_idempotency_key,
            "rejected_content_hash": rejected_content_hash,
            "reason": reason,
        }
        spec = _RecordSpec(
            event_type="CONFLICT",
            content=content,
            object_prefix="conflicts",
        )
        return self._commit_record(
            spec,
            idempotency_key=f"conflict:{original_pre_seq}:{uuid.uuid4().hex}",
            event_id=None,
            now=now,
        )

    # ------------------------------------------------------------------
    # core commit protocol
    # ------------------------------------------------------------------
    def _commit_record(
        self,
        spec: _RecordSpec,
        *,
        idempotency_key: str,
        event_id: str | None,
        now: float | None,
    ) -> AppendResult:
        validate_event_metadata(spec.event_type, spec.terminal_status)
        if spec.enforce_unique_closure and spec.original_pre_seq is None:
            raise ValueError("closure records require original_pre_seq")
        content_hash = _content_hash(spec.content)
        now_ts = self._now_ts(now)
        now_iso = iso_time(now_ts)
        retention_until = self.retention_policy.retention_until(
            time_from_value(now_ts)
        )
        lease_expires_at = (
            now_ts + self.request_lease_seconds if spec.event_type == "PRE" else None
        )

        with self._lock:
            # T0: reserve global seq and persist the single-flight intent.
            with self._transaction(immediate=True) as conn:
                token = self._ensure_leader(conn, now_ts)
                state = self._state(conn)
                existing = self._check_existing(conn, idempotency_key, content_hash)
                if existing is not None:
                    return existing
                if state["open_intent_id"] is not None:
                    raise RecoveryRequiredError(
                        "ACC has an existing open intent/pending manifest; "
                        "run recover_pending() before new commits"
                    )
                if spec.enforce_unique_closure:
                    closure = conn.execute(
                        "SELECT * FROM closures WHERE original_pre_seq = ?",
                        (spec.original_pre_seq,),
                    ).fetchone()
                    if closure is not None:
                        raise ClosureConflictError(
                            "original_pre_seq already has an effective closure"
                        )
                if spec.require_existing_pre:
                    pre = self._row_for_seq(conn, int(spec.original_pre_seq or -1))
                    if pre is None or pre["event_type"] != "PRE":
                        raise AuditIntegrityError(
                            "terminal/recovery closure requires an existing PRE event"
                        )
                seq = int(state["high_water_mark"]) + 1
                commit_seq = int(state["commit_seq"]) + 1
                intent_id = str(uuid.uuid4())
                resolved_event_id = event_id or str(uuid.uuid4())
                object_key = (
                    f"{spec.object_prefix}/{seq:020d}-{resolved_event_id}.json"
                )
                payload = self._build_payload(
                    spec,
                    seq=seq,
                    event_id=resolved_event_id,
                    object_key=object_key,
                    created_at=now_iso,
                    retention_until=retention_until,
                    retention_days=self.retention_policy.retention_days,
                    lease_expires_at=lease_expires_at,
                )
                payload_json = canonical_json(payload)
                object_sha256 = sha256_bytes(payload_json.encode("utf-8"))
                conn.execute(
                    "INSERT INTO open_intent (slot, intent_id, seq, event_id, event_type, "
                    "idempotency_key, content_hash, payload_json, object_key, object_sha256, "
                    "state, fencing_token, created_at, retention_until) "
                    "VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'OPEN', ?, ?, ?)",
                    (
                        intent_id,
                        seq,
                        resolved_event_id,
                        spec.event_type,
                        idempotency_key,
                        content_hash,
                        payload_json,
                        object_key,
                        object_sha256,
                        token,
                        now_iso,
                        retention_until,
                    ),
                )
                conn.execute(
                    "UPDATE acc_state SET open_intent_id = ? WHERE singleton = 1",
                    (intent_id,),
                )
                conn.execute(
                    "INSERT INTO transaction_log (seq, commit_seq, record_type, status, detail, created_at) "
                    "VALUES (?, NULL, 'INTENT_OPEN', 'OPEN', ?, ?)",
                    (seq, f"intent={intent_id};event_type={spec.event_type}", now_iso),
                )

            # Persist the immutable event object before T1.
            try:
                ref = self.object_store.put_if_absent(
                    object_key, payload_json.encode("utf-8")
                )
                if ref.sha256 != object_sha256:
                    raise AuditIntegrityError(
                        "object store returned a different SHA-256 than the intent"
                    )
            except Exception as exc:
                # A failed object write is closed by a committed CONTROL_ABORT
                # at the reserved seq. If closing also fails, the intent stays
                # open and requires recover_pending().
                try:
                    self._abort_open_intent(
                        intent_id=intent_id,
                        reason=f"object_write_failed:{type(exc).__name__}",
                        now_ts=now_ts,
                    )
                except Exception as abort_exc:
                    raise AuditUnavailableError(
                        "audit object write failed and abort closure also failed"
                    ) from abort_exc
                if isinstance(exc, ObjectConflictError):
                    raise
                raise AuditUnavailableError("audit object write failed") from exc

            # T1: linearization point, insert committed event/closure and
            # create the pending manifest.
            with self._transaction(immediate=True) as conn:
                token = self._ensure_leader(conn, now_ts)
                state = self._state(conn)
                intent = conn.execute(
                    "SELECT * FROM open_intent WHERE slot = 1"
                ).fetchone()
                if (
                    intent is None
                    or intent["intent_id"] != intent_id
                    or intent["state"] != "OPEN"
                ):
                    raise AuditIntegrityError(
                        "open intent disappeared or changed state before T1"
                    )
                if state["open_intent_id"] != intent_id:
                    raise AuditIntegrityError("ACC open_intent pointer mismatch")
                if int(intent["fencing_token"]) != int(token):
                    raise NotLeaderError(
                        "open intent belongs to a different fencing epoch than the "
                        "current leader token; run recover_pending() instead"
                    )
                if int(intent["seq"]) != int(state["high_water_mark"]) + 1:
                    raise AuditIntegrityError("reserved seq is not high_water_mark + 1")
                # T0 holds the global lock and single-flight open intent, so
                # no other commit can create a conflicting closure or a
                # duplicate idempotency event between T0 and T1. Re-checking
                # here is defensive only; a conflict indicates corrupted
                # state and leaves recovery to recover_pending().
                existing = self._existing_by_idempotency(conn, idempotency_key)
                if existing is not None:
                    raise AuditIntegrityError(
                        "idempotency key appeared while intent was open; recovery required"
                    )
                if spec.enforce_unique_closure:
                    closure = conn.execute(
                        "SELECT * FROM closures WHERE original_pre_seq = ?",
                        (spec.original_pre_seq,),
                    ).fetchone()
                    if closure is not None:
                        raise ClosureConflictError(
                            "original_pre_seq closure appeared while intent was open; "
                            "recovery required"
                        )
                self._normal_commit_in_tx(
                    conn,
                    intent=intent,
                    spec=spec,
                    content_hash=content_hash,
                    token=token,
                    now_iso=now_iso,
                )

            commit_seq = int(self._state_from_db()["commit_seq"])
            self._materialize_and_confirm(commit_seq, now_ts)
            row = self._get_event_row(seq)
            if row is None:
                raise AuditIntegrityError("committed event row missing after T1")
            return self._result_from_row(row)

    def _normal_commit_in_tx(
        self,
        conn: sqlite3.Connection,
        *,
        intent: sqlite3.Row,
        spec: _RecordSpec,
        content_hash: str,
        token: int,
        now_iso: str,
    ) -> None:
        state = self._state(conn)
        seq = int(intent["seq"])
        commit_seq = int(state["commit_seq"]) + 1
        event_status = (
            "COMMITTED_ABORTED" if spec.event_type == "CONTROL_ABORT" else "COMMITTED"
        )
        conn.execute(
            "INSERT INTO events (seq, event_id, event_type, status, original_pre_seq, "
            "terminal_status, closure_type, closure_actor, closure_source, recovery_event_id, "
            "payload_hash, object_key, object_sha256, idempotency_key, created_at, "
            "retention_until, lease_expires_at, commit_seq, event_json) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                seq,
                intent["event_id"],
                spec.event_type,
                event_status,
                spec.original_pre_seq,
                spec.terminal_status,
                spec.closure_type,
                spec.closure_actor,
                spec.closure_source,
                spec.recovery_event_id,
                content_hash,
                intent["object_key"],
                intent["object_sha256"],
                intent["idempotency_key"],
                intent["created_at"],
                intent["retention_until"],
                self._lease_expires_at_from_payload(intent["payload_json"]),
                commit_seq,
                intent["payload_json"],
            ),
        )
        if spec.enforce_unique_closure and spec.original_pre_seq is not None:
            conn.execute(
                "INSERT INTO closures (original_pre_seq, effective_event_seq, terminal_status, "
                "closure_type, terminal_event_id, recovery_event_id, closure_actor, "
                "closure_source, reason, idempotency_key, content_hash, created_at, commit_seq) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    spec.original_pre_seq,
                    seq,
                    spec.terminal_status,
                    spec.closure_type,
                    intent["event_id"] if spec.event_type == "TERMINAL" else None,
                    spec.recovery_event_id,
                    spec.closure_actor,
                    spec.closure_source,
                    str(spec.content.get("reason", "")),
                    intent["idempotency_key"],
                    content_hash,
                    intent["created_at"],
                    commit_seq,
                ),
            )
        # Build and persist pending manifest in the same transaction.
        prev_hash = str(state["head_hash"])
        manifest = {
            "prev_commit_hash": prev_hash,
            "commit_seq": commit_seq,
            "high_water_mark": seq,
            "records": [
                {
                    "seq": seq,
                    "event_type": spec.event_type,
                    "event_id": intent["event_id"],
                    "status": event_status,
                    "object_key": intent["object_key"],
                    "object_sha256": intent["object_sha256"],
                }
            ],
            "created_at": now_iso,
        }
        manifest_body = canonical_json(manifest)
        manifest_sha256 = hashlib.sha256(manifest_body.encode("utf-8")).hexdigest()
        manifest_key = f"commits/{commit_seq:020d}.json"
        conn.execute(
            "UPDATE acc_state SET high_water_mark = ?, commit_seq = ?, "
            "open_intent_id = ? WHERE singleton = 1",
            (seq, commit_seq, intent["intent_id"]),
        )
        conn.execute(
            "UPDATE open_intent SET state = 'COMMITTED_MANIFEST_PENDING' "
            "WHERE slot = 1 AND intent_id = ?",
            (intent["intent_id"],),
        )
        conn.execute(
            "INSERT INTO pending_manifest (commit_seq, manifest_body, manifest_sha256, "
            "object_key, state, fencing_token, open_intent_id, created_at) "
            "VALUES (?, ?, ?, ?, 'PENDING', ?, ?, ?)",
            (
                commit_seq,
                manifest_body,
                manifest_sha256,
                manifest_key,
                token,
                intent["intent_id"],
                now_iso,
            ),
        )
        conn.execute(
            "INSERT INTO transaction_log (seq, commit_seq, record_type, status, detail, created_at) "
            "VALUES (?, ?, 'COMMIT', 'COMMITTED', ?, ?)",
            (seq, commit_seq, f"event_type={spec.event_type};event_id={intent['event_id']}", now_iso),
        )

    @staticmethod
    def _lease_expires_at_from_payload(payload_json: str) -> float | None:
        try:
            value = json.loads(payload_json).get("lease_expires_at")
        except (ValueError, AttributeError):
            return None
        if value is None:
            return None
        try:
            return float(value)
        except (TypeError, ValueError):
            return None

    def _abort_open_intent(
        self, *, intent_id: str, reason: str, now_ts: float
    ) -> AppendResult:
        """Close an OPEN intent by committing CONTROL_ABORT at its reserved seq."""

        with self._lock:
            with self._transaction(immediate=True) as conn:
                token = self._ensure_leader(conn, now_ts)
                intent = conn.execute(
                    "SELECT * FROM open_intent WHERE slot = 1 AND intent_id = ?",
                    (intent_id,),
                ).fetchone()
                if intent is None:
                    raise AuditIntegrityError("open intent to abort does not exist")
                if intent["state"] != "OPEN":
                    raise RecoveryRequiredError("open intent is not in OPEN state")
                seq = int(intent["seq"])
                event_id = str(uuid.uuid4())
                object_key = f"control/{seq:020d}-{event_id}.json"
                content = {
                    "event_type": "CONTROL_ABORT",
                    "original_intent_id": intent_id,
                    "original_event_id": intent["event_id"],
                    "original_event_type": intent["event_type"],
                    "original_object_key": intent["object_key"],
                    "reason": reason,
                }
                content_hash = _content_hash(content)
                created_at = iso_time(now_ts)
                retention_until = self.retention_policy.retention_until(
                    time_from_value(now_ts)
                )
                payload = dict(content)
                payload.update(
                    {
                        "seq": seq,
                        "event_id": event_id,
                        "object_key": object_key,
                        "created_at": created_at,
                        "timestamp": created_at,
                        "retention_days": self.retention_policy.retention_days,
                        "retention_until": retention_until,
                    }
                )
                payload_json = canonical_json(payload)
                object_sha256 = sha256_bytes(payload_json.encode("utf-8"))
            # write object outside transaction
            ref = self.object_store.put_if_absent(
                object_key, payload_json.encode("utf-8")
            )
            if ref.sha256 != object_sha256:
                raise AuditIntegrityError("control abort object hash mismatch")
            with self._transaction(immediate=True) as conn:
                token = self._ensure_leader(conn, now_ts)
                state = self._state(conn)
                intent = conn.execute(
                    "SELECT * FROM open_intent WHERE slot = 1 AND intent_id = ?",
                    (intent_id,),
                ).fetchone()
                if intent is None or intent["state"] != "OPEN":
                    raise AuditIntegrityError("open intent changed before abort commit")
                if int(intent["seq"]) != int(state["high_water_mark"]) + 1:
                    raise AuditIntegrityError("abort seq is not high_water_mark + 1")
                commit_seq = int(state["commit_seq"]) + 1
                conn.execute(
                    "INSERT INTO events (seq, event_id, event_type, status, original_pre_seq, "
                    "terminal_status, closure_type, closure_actor, closure_source, recovery_event_id, "
                    "payload_hash, object_key, object_sha256, idempotency_key, created_at, "
                    "retention_until, lease_expires_at, commit_seq, event_json) "
                    "VALUES (?, ?, 'CONTROL_ABORT', 'COMMITTED_ABORTED', NULL, NULL, NULL, "
                    "NULL, NULL, NULL, ?, ?, ?, ?, ?, ?, NULL, ?, ?)",
                    (
                        seq,
                        event_id,
                        content_hash,
                        object_key,
                        object_sha256,
                        f"control_abort:{intent_id}",
                        created_at,
                        retention_until,
                        commit_seq,
                        payload_json,
                    ),
                )
                manifest = {
                    "prev_commit_hash": state["head_hash"],
                    "commit_seq": commit_seq,
                    "high_water_mark": seq,
                    "records": [
                        {
                            "seq": seq,
                            "event_type": "CONTROL_ABORT",
                            "event_id": event_id,
                            "status": "COMMITTED_ABORTED",
                            "object_key": object_key,
                            "object_sha256": object_sha256,
                        }
                    ],
                    "created_at": created_at,
                }
                manifest_body = canonical_json(manifest)
                manifest_sha256 = hashlib.sha256(
                    manifest_body.encode("utf-8")
                ).hexdigest()
                manifest_key = f"commits/{commit_seq:020d}.json"
                conn.execute(
                    "UPDATE acc_state SET high_water_mark = ?, commit_seq = ?, "
                    "open_intent_id = ? WHERE singleton = 1",
                    (seq, commit_seq, intent_id),
                )
                conn.execute(
                    "UPDATE open_intent SET state = 'COMMITTED_MANIFEST_PENDING' "
                    "WHERE slot = 1"
                )
                conn.execute(
                    "INSERT INTO pending_manifest (commit_seq, manifest_body, manifest_sha256, "
                    "object_key, state, fencing_token, open_intent_id, created_at) "
                    "VALUES (?, ?, ?, ?, 'PENDING', ?, ?, ?)",
                    (
                        commit_seq,
                        manifest_body,
                        manifest_sha256,
                        manifest_key,
                        token,
                        intent_id,
                        created_at,
                    ),
                )
                conn.execute(
                    "INSERT INTO transaction_log (seq, commit_seq, record_type, status, detail, created_at) "
                    "VALUES (?, ?, 'COMMIT_ABORT', 'COMMITTED_ABORTED', ?, ?)",
                    (seq, commit_seq, f"reason={reason}", created_at),
                )
        self._materialize_and_confirm(commit_seq, now_ts)
        row = self._get_event_row(seq)
        if row is None:
            raise AuditIntegrityError("control abort event missing")
        return self._result_from_row(row)

    def _materialize_and_confirm(self, commit_seq: int, now_ts: float) -> None:
        with self._lock:
            with self._transaction(immediate=False) as conn:
                row = conn.execute(
                    "SELECT * FROM pending_manifest WHERE commit_seq = ?",
                    (commit_seq,),
                ).fetchone()
                if row is None:
                    raise AuditIntegrityError(f"pending manifest missing for {commit_seq}")
                if row["state"] == "VERIFIED":
                    return
                body = str(row["manifest_body"])
                expected_sha = str(row["manifest_sha256"])
                object_key = str(row["object_key"])
            expected_bytes = body.encode("utf-8")
            if self.object_store.exists(object_key):
                existing = self.object_store.get(object_key)
                if sha256_bytes(existing) != expected_sha:
                    raise AuditIntegrityError(
                        "existing manifest object has different SHA-256"
                    )
                ref_sha = expected_sha
            else:
                ref = self.object_store.put_if_absent(object_key, expected_bytes)
                ref_sha = ref.sha256
            if ref_sha != expected_sha:
                raise AuditIntegrityError("manifest object hash mismatch")
            with self._transaction(immediate=True) as conn:
                self._ensure_leader(conn, now_ts)
                row = conn.execute(
                    "SELECT * FROM pending_manifest WHERE commit_seq = ?",
                    (commit_seq,),
                ).fetchone()
                if row is None:
                    raise AuditIntegrityError("pending manifest missing during confirm")
                if row["state"] == "VERIFIED":
                    return
                state = self._state(conn)
                if (
                    state["leader_id"] != self.leader_id
                    or int(state["fencing_token"]) != int(row["fencing_token"])
                    or state["open_intent_id"] != row["open_intent_id"]
                ):
                    raise NotLeaderError(
                        "leader/fencing changed before manifest confirmation"
                    )
                conn.execute(
                    "UPDATE acc_state SET head_hash = ? WHERE singleton = 1",
                    (expected_sha,),
                )
                conn.execute(
                    "UPDATE pending_manifest SET state = 'VERIFIED', verified_at = ? "
                    "WHERE commit_seq = ?",
                    (iso_time(now_ts), commit_seq),
                )
                conn.execute(
                    "DELETE FROM open_intent WHERE slot = 1 AND intent_id = ?",
                    (row["open_intent_id"],),
                )
                conn.execute(
                    "UPDATE acc_state SET open_intent_id = NULL WHERE singleton = 1"
                )
                conn.execute(
                    "INSERT INTO transaction_log (seq, commit_seq, record_type, status, detail, created_at) "
                    "VALUES (NULL, ?, 'MANIFEST_VERIFIED', 'VERIFIED', ?, ?)",
                    (commit_seq, f"sha256={expected_sha}", iso_time(now_ts)),
                )

    # ------------------------------------------------------------------
    # recovery
    # ------------------------------------------------------------------
    def recover_pending(self, *, now: float | None = None) -> list[AppendResult]:
        """Recover an interrupted OPEN intent or PENDING manifest.

        Must be called by the current leader after acquiring leadership.
        OPEN intents are safely closed with CONTROL_ABORT; PENDING manifests
        are materialized and verified from the transaction-log body.
        """

        now_ts = self._now_ts(now)
        recovered: list[AppendResult] = []
        with self._lock:
            while True:
                with self._transaction(immediate=False) as conn:
                    intent = conn.execute(
                        "SELECT * FROM open_intent WHERE slot = 1"
                    ).fetchone()
                    pending = conn.execute(
                        "SELECT * FROM pending_manifest WHERE state = 'PENDING' "
                        "ORDER BY commit_seq LIMIT 1"
                    ).fetchone()
                if pending is not None:
                    self._materialize_and_confirm(int(pending["commit_seq"]), now_ts)
                    row = self._get_event_row(int(pending["high_water_mark"]) if "high_water_mark" in pending.keys() else self._latest_event_seq())
                    if row is not None:
                        recovered.append(self._result_from_row(row))
                    continue
                if intent is None:
                    break
                if intent["state"] == "OPEN":
                    recovered.append(
                        self._abort_open_intent(
                            intent_id=str(intent["intent_id"]),
                            reason="recovered_open_intent",
                            now_ts=now_ts,
                        )
                    )
                    continue
                if intent["state"] == "COMMITTED_MANIFEST_PENDING":
                    pending = self._pending_for_open_intent(str(intent["intent_id"]))
                    if pending is None:
                        raise AuditIntegrityError(
                            "open intent is waiting for a manifest that does not exist"
                        )
                    if pending["state"] == "VERIFIED":
                        raise AuditIntegrityError(
                            "open intent remains after its manifest was already verified"
                        )
                    self._materialize_and_confirm(int(pending["commit_seq"]), now_ts)
                    continue
                raise AuditIntegrityError("unknown open intent state")
        return recovered

    def _pending_for_open_intent(self, intent_id: str) -> sqlite3.Row | None:
        with self._transaction(immediate=False) as conn:
            return conn.execute(
                "SELECT * FROM pending_manifest WHERE open_intent_id = ? "
                "ORDER BY commit_seq DESC LIMIT 1",
                (intent_id,),
            ).fetchone()

    def _latest_event_seq(self) -> int:
        with self._transaction(immediate=False) as conn:
            row = conn.execute("SELECT MAX(seq) AS m FROM events").fetchone()
            return int(row["m"] or 0)

    def recover_stale_pres(
        self, *, now: float | None = None, limit: int = 100
    ) -> list[AppendResult]:
        """Close expired, still-open PRE events with RECOVERY_CLOSURE."""

        now_ts = self._now_ts(now)
        results: list[AppendResult] = []
        with self._lock:
            with self._transaction(immediate=False) as conn:
                rows = conn.execute(
                    "SELECT e.seq FROM events e LEFT JOIN closures c "
                    "ON c.original_pre_seq = e.seq "
                    "WHERE e.event_type = 'PRE' AND c.original_pre_seq IS NULL "
                    "AND e.lease_expires_at IS NOT NULL AND e.lease_expires_at <= ? "
                    "ORDER BY e.seq LIMIT ?",
                    (now_ts, limit),
                ).fetchall()
            for row in rows:
                pre_seq = int(row["seq"])
                try:
                    results.append(
                        self.create_recovery_closure(
                            original_pre_seq=pre_seq,
                            idempotency_key=f"recovery:{pre_seq}:lease_expired",
                            terminal_status="INTERRUPTED",
                            reason="pre_lease_expired",
                            closure_actor=self.leader_id,
                            closure_source="lease_expired",
                            now=now_ts,
                        )
                    )
                except ClosureConflictError:
                    continue
        return results

    # ------------------------------------------------------------------
    # read / verification
    # ------------------------------------------------------------------
    def _get_event_row(self, seq: int) -> sqlite3.Row | None:
        with self._transaction(immediate=False) as conn:
            return self._row_for_seq(conn, seq)

    def _state_from_db(self) -> sqlite3.Row:
        with self._transaction(immediate=False) as conn:
            return self._state(conn)

    def _event_integrity_errors(self, event: sqlite3.Row) -> list[str]:
        """Cross-check DB columns, ``event_json``, ``payload_hash`` and object bytes.

        Error strings contain only sequence numbers and fixed failure labels,
        never event payload values.
        """

        seq = int(event["seq"])
        errors: list[str] = []
        try:
            data = self.object_store.get(str(event["object_key"]))
        except FileNotFoundError:
            return [f"seq={seq}: object missing ({event['object_key']})"]
        except Exception as exc:
            return [f"seq={seq}: object read failed ({type(exc).__name__})"]

        if sha256_bytes(data) != str(event["object_sha256"]):
            errors.append(
                f"seq={seq}: object SHA-256 mismatch ({event['object_key']})"
            )

        raw_event_json = str(event["event_json"]).encode("utf-8")
        if raw_event_json != data:
            errors.append(f"seq={seq}: event_json differs from immutable object")

        try:
            parsed = json.loads(raw_event_json)
        except (ValueError, TypeError):
            errors.append(f"seq={seq}: event_json is not valid JSON")
            return errors

        if not isinstance(parsed, dict):
            errors.append(f"seq={seq}: event_json is not a JSON object")
            return errors

        content = {
            key: value
            for key, value in parsed.items()
            if key not in _WRAPPER_METADATA_FIELDS
        }
        expected_hashes = {_content_hash(content)}
        if parsed.get("event_type") == "RECOVERY_CLOSURE":
            # 5ab983d included the optional method arg event_id (default None)
            # in content before _build_payload overwrote payload["event_id"].
            expected_hashes.add(_content_hash({**content, "event_id": None}))
        if str(event["payload_hash"]) not in expected_hashes:
            errors.append(f"seq={seq}: payload_hash mismatch")

        if (
            parsed.get("seq") != seq
            or parsed.get("event_id") != event["event_id"]
            or parsed.get("event_type") != event["event_type"]
            or parsed.get("object_key") != event["object_key"]
        ):
            errors.append(f"seq={seq}: event metadata column mismatch")

        # Remaining event_json-backed metadata columns returned in _record.
        if parsed.get("created_at") != event["created_at"]:
            errors.append(f"seq={seq}: created_at differs from event payload")
        if parsed.get("retention_until") != event["retention_until"]:
            errors.append(f"seq={seq}: retention_until differs from event payload")
        if parsed.get("terminal_status") != event["terminal_status"]:
            errors.append(f"seq={seq}: terminal_status differs from event payload")
        if parsed.get("closure_type") != event["closure_type"]:
            errors.append(f"seq={seq}: closure_type differs from event payload")
        if event["event_type"] in ("TERMINAL", "RECOVERY_CLOSURE"):
            if parsed.get("original_pre_seq") != event["original_pre_seq"]:
                errors.append(
                    f"seq={seq}: original_pre_seq differs from event payload"
                )
        elif event["original_pre_seq"] is not None:
            errors.append(f"seq={seq}: unexpected original_pre_seq column value")
        return errors

    def _event_manifest_errors(self, event: sqlite3.Row) -> list[str]:
        """Bind ``status``/``commit_seq`` and object refs to the commit manifest."""

        seq = int(event["seq"])
        cs = int(event["commit_seq"])
        errors: list[str] = []
        with self._transaction(immediate=False) as conn:
            mrow = conn.execute(
                "SELECT * FROM pending_manifest WHERE commit_seq = ?", (cs,)
            ).fetchone()
        if mrow is None:
            return [f"seq={seq}: manifest row missing for commit_seq={cs}"]
        if mrow["state"] != "VERIFIED":
            errors.append(f"seq={seq}: manifest state is not VERIFIED")

        body = str(mrow["manifest_body"]).encode("utf-8")
        expected_sha = str(mrow["manifest_sha256"])
        if hashlib.sha256(body).hexdigest() != expected_sha:
            errors.append(f"seq={seq}: manifest transaction-log digest mismatch")
        try:
            obj_bytes = self.object_store.get(str(mrow["object_key"]))
        except Exception as exc:
            errors.append(
                f"seq={seq}: manifest object read failed ({type(exc).__name__})"
            )
            return errors
        if obj_bytes != body or sha256_bytes(obj_bytes) != expected_sha:
            errors.append(
                f"seq={seq}: manifest object differs from verified manifest"
            )

        try:
            manifest = json.loads(body)
        except (ValueError, TypeError):
            errors.append(f"seq={seq}: manifest body is not valid JSON")
            return errors
        if not isinstance(manifest, dict) or manifest.get("commit_seq") != cs:
            errors.append(f"seq={seq}: manifest body commit_seq mismatch")
            return errors
        if manifest.get("created_at") != event["created_at"]:
            errors.append(f"seq={seq}: created_at differs from manifest")

        records = manifest.get("records")
        if not isinstance(records, list):
            errors.append(f"seq={seq}: manifest records missing")
            return errors
        matching = [
            rec
            for rec in records
            if isinstance(rec, dict) and rec.get("seq") == seq
        ]
        if len(matching) != 1:
            errors.append(f"seq={seq}: manifest record not unique for seq")
            return errors
        rec = matching[0]
        for field in (
            "event_type",
            "event_id",
            "status",
            "object_key",
            "object_sha256",
        ):
            if rec.get(field) != event[field]:
                errors.append(f"seq={seq}: {field} differs from manifest")
        return errors

    def _event_closure_errors(self, event: sqlite3.Row) -> list[str]:
        """Cross-check closure-backed DB metadata against the closures table."""

        seq = int(event["seq"])
        errors: list[str] = []
        with self._transaction(immediate=False) as conn:
            by_eff = conn.execute(
                "SELECT * FROM closures WHERE effective_event_seq = ?", (seq,)
            ).fetchone()
        is_closure_event = event["event_type"] in ("TERMINAL", "RECOVERY_CLOSURE") and (
            event["original_pre_seq"] is not None
        )
        if not is_closure_event:
            if by_eff is not None:
                errors.append(f"seq={seq}: non-closure event referenced by closures")
            return errors
        if by_eff is None:
            return [f"seq={seq}: closure row missing for effective event"]
        if (
            int(by_eff["original_pre_seq"]) != int(event["original_pre_seq"])
            or by_eff["terminal_status"] != event["terminal_status"]
            or by_eff["closure_type"] != event["closure_type"]
            or str(by_eff["content_hash"]) != str(event["payload_hash"])
            or str(by_eff["idempotency_key"]) != str(event["idempotency_key"])
            or (
                event["event_type"] == "TERMINAL"
                and by_eff["terminal_event_id"] != event["event_id"]
            )
        ):
            errors.append(f"seq={seq}: closure metadata column mismatch")
        return errors

    def get_event(self, seq: int) -> dict[str, Any] | None:
        """Return a verified event, or raise ``AuditIntegrityError``.

        Every field returned (payload plus ``_record`` metadata) is cross-checked
        against the immutable object, the verified commit manifest, or the
        closures record before anything is returned. ``idempotency_key`` is a
        SQLite-only index column without immutable payload/manifest backing and
        is therefore not returned as verified ``_record`` metadata.
        """

        row = self._get_event_row(seq)
        if row is None:
            return None
        errors = (
            self._event_integrity_errors(row)
            + self._event_manifest_errors(row)
            + self._event_closure_errors(row)
        )
        if errors:
            raise AuditIntegrityError(
                "event integrity verification failed: " + "; ".join(errors)
            )
        data = json.loads(row["event_json"])
        data["_record"] = {
            "seq": int(row["seq"]),
            "event_id": row["event_id"],
            "event_type": row["event_type"],
            "status": row["status"],
            "original_pre_seq": row["original_pre_seq"],
            "terminal_status": row["terminal_status"],
            "closure_type": row["closure_type"],
            "payload_hash": row["payload_hash"],
            "object_key": row["object_key"],
            "object_sha256": row["object_sha256"],
            "created_at": row["created_at"],
            "retention_until": row["retention_until"],
            "commit_seq": int(row["commit_seq"]),
        }
        return data

    def list_events(self) -> list[dict[str, Any]]:
        with self._transaction(immediate=False) as conn:
            rows = conn.execute("SELECT seq FROM events ORDER BY seq").fetchall()
        return [event for row in rows if (event := self.get_event(int(row["seq"]))) is not None]

    def list_retention_due(self, *, now: float | None = None) -> list[dict[str, Any]]:
        """List records whose retention metadata has reached its end.

        This is read-only: automatic deletion/legal-hold disposition is not
        implemented while AP-04 remains OPEN. Operators may use this list to
        prepare a separately approved disposition decision.
        """

        now_ts = self._now_ts(now)
        with self._transaction(immediate=False) as conn:
            rows = conn.execute(
                "SELECT seq, event_type, retention_until FROM events ORDER BY seq"
            ).fetchall()
        return [
            {
                "seq": int(row["seq"]),
                "event_type": str(row["event_type"]),
                "retention_until": str(row["retention_until"]),
            }
            for row in rows
            if self.retention_policy.is_expired(str(row["retention_until"]), now_ts)
        ]

    def read_verify(self, *, now: float | None = None) -> VerifyReport:
        now_ts = self._now_ts(now)
        with self._lock:
            with self._transaction(immediate=False) as conn:
                state = self._state(conn)
                events = conn.execute("SELECT * FROM events ORDER BY seq").fetchall()
                closures = conn.execute(
                    "SELECT * FROM closures ORDER BY original_pre_seq"
                ).fetchall()
                manifests = conn.execute(
                    "SELECT * FROM pending_manifest ORDER BY commit_seq"
                ).fetchall()
            high_water_mark = int(state["high_water_mark"])
            commit_seq = int(state["commit_seq"])
            head_hash = str(state["head_hash"])
            event_count = len(events)
            pre_count = sum(1 for e in events if e["event_type"] == "PRE")
            terminal_count = sum(1 for e in events if e["event_type"] == "TERMINAL")
            recovery_closure_count = sum(
                1 for e in events if e["event_type"] == "RECOVERY_CLOSURE"
            )
            conflict_count = sum(1 for e in events if e["event_type"] == "CONFLICT")
            control_abort_count = sum(
                1 for e in events if e["event_type"] == "CONTROL_ABORT"
            )
            present = {int(e["seq"]) for e in events}
            sequence_gaps = tuple(
                seq for seq in range(1, high_water_mark + 1) if seq not in present
            )
            closure_by_pre = {int(c["original_pre_seq"]): c for c in closures}
            dangling_pre = tuple(
                sorted(
                    int(e["seq"])
                    for e in events
                    if e["event_type"] == "PRE"
                    and int(e["seq"]) not in closure_by_pre
                )
            )
            object_errors: list[str] = []
            manifest_errors: list[str] = []
            closure_errors: list[str] = []
            retention_records: list[tuple[int, str]] = []
            for event in events:
                seq = int(event["seq"])
                retention_records.append((seq, str(event["retention_until"])))
                object_errors.extend(self._event_integrity_errors(event))
                manifest_errors.extend(self._event_manifest_errors(event))
                closure_errors.extend(self._event_closure_errors(event))
            prior_hash = GENESIS_HASH
            manifest_record_seqs: dict[int, int] = {}
            for manifest in manifests:
                cs = int(manifest["commit_seq"])
                body = str(manifest["manifest_body"])
                expected_sha = str(manifest["manifest_sha256"])
                if str(manifest["state"]) != "VERIFIED":
                    manifest_errors.append(f"commit_seq={cs}: manifest is not VERIFIED")
                if str(manifest["object_key"]) != f"commits/{cs:020d}.json":
                    manifest_errors.append(f"commit_seq={cs}: manifest object_key mismatch")
                actual_sha = hashlib.sha256(body.encode("utf-8")).hexdigest()
                if actual_sha != expected_sha:
                    manifest_errors.append(
                        f"commit_seq={cs}: transaction-log manifest digest mismatch"
                    )
                try:
                    obj = self.object_store.get(str(manifest["object_key"]))
                    if sha256_bytes(obj) != expected_sha:
                        manifest_errors.append(
                            f"commit_seq={cs}: manifest object digest mismatch"
                        )
                    if obj != body.encode("utf-8"):
                        manifest_errors.append(
                            f"commit_seq={cs}: manifest object bytes differ from log"
                        )
                except FileNotFoundError:
                    manifest_errors.append(
                        f"commit_seq={cs}: manifest object missing"
                    )
                except Exception as exc:
                    manifest_errors.append(
                        f"commit_seq={cs}: manifest read failed ({type(exc).__name__})"
                    )
                try:
                    parsed = json.loads(body)
                    if not isinstance(parsed, dict) or parsed.get("commit_seq") != cs:
                        manifest_errors.append(
                            f"commit_seq={cs}: manifest body commit_seq mismatch"
                        )
                    if parsed.get("prev_commit_hash") != prior_hash:
                        manifest_errors.append(
                            f"commit_seq={cs}: prev_commit_hash mismatch"
                        )
                    records = parsed.get("records") if isinstance(parsed, dict) else None
                    if not isinstance(records, list) or not records:
                        manifest_errors.append(f"commit_seq={cs}: manifest records empty")
                    else:
                        rec_seqs = [
                            int(r["seq"])
                            for r in records
                            if isinstance(r, dict) and "seq" in r
                        ]
                        if len(rec_seqs) != len(records):
                            manifest_errors.append(
                                f"commit_seq={cs}: manifest record seq missing"
                            )
                        if parsed.get("high_water_mark") != max(rec_seqs, default=None):
                            manifest_errors.append(
                                f"commit_seq={cs}: manifest high_water_mark mismatch"
                            )
                        for rseq in rec_seqs:
                            if rseq in manifest_record_seqs:
                                manifest_errors.append(
                                    f"seq={rseq}: listed in multiple manifests"
                                )
                            manifest_record_seqs[rseq] = cs
                    prior_hash = expected_sha
                except (ValueError, TypeError, AttributeError):
                    manifest_errors.append(
                        f"commit_seq={cs}: manifest body is not valid JSON"
                    )
            present_set = {int(e["seq"]) for e in events}
            for rseq in sorted(manifest_record_seqs):
                if rseq not in present_set:
                    manifest_errors.append(
                        f"seq={rseq}: manifest record has no events row"
                    )
            if prior_hash != head_hash:
                manifest_errors.append(
                    f"head_hash mismatch: expected={head_hash}; chain={prior_hash}"
                )
            event_by_seq = {int(e["seq"]): e for e in events}
            for closure in closures:
                pre_seq = int(closure["original_pre_seq"])
                effective_seq = int(closure["effective_event_seq"])
                pre = event_by_seq.get(pre_seq)
                effective = event_by_seq.get(effective_seq)
                if pre is None or pre["event_type"] != "PRE":
                    closure_errors.append(
                        f"closure pre_seq={pre_seq}: PRE event missing"
                    )
                if effective is None or effective["event_type"] not in {
                    "TERMINAL",
                    "RECOVERY_CLOSURE",
                }:
                    closure_errors.append(
                        f"closure effective_seq={effective_seq}: terminal/recovery event missing"
                    )
                elif effective["original_pre_seq"] != pre_seq:
                    closure_errors.append(
                        f"closure effective_seq={effective_seq}: original_pre_seq mismatch"
                    )
            ok = (
                not sequence_gaps
                and not dangling_pre
                and not object_errors
                and not manifest_errors
                and not closure_errors
                and len(manifests) == commit_seq
            )
            return VerifyReport(
                high_water_mark=high_water_mark,
                commit_seq=commit_seq,
                head_hash=head_hash,
                event_count=event_count,
                pre_count=pre_count,
                terminal_count=terminal_count,
                recovery_closure_count=recovery_closure_count,
                conflict_count=conflict_count,
                control_abort_count=control_abort_count,
                closure_count=len(closures),
                dangling_pre=dangling_pre,
                sequence_gaps=sequence_gaps,
                object_integrity_errors=tuple(object_errors),
                manifest_integrity_errors=tuple(manifest_errors),
                closure_integrity_errors=tuple(closure_errors),
                retention_days=self.retention_policy.retention_days,
                retention_until_records=tuple(retention_records),
                ok=ok,
            )