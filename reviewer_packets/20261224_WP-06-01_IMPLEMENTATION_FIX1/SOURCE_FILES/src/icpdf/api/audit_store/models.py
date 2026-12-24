"""Data structures and configuration for the WP-06-01 local audit store.

This is the first-version reference implementation for non-production
integration verification. It models the v1.3 ACC/closure protocol locally:
SQLite is the persistent transaction log / closure index and a local
write-once object directory is the immutable archive analogue. It does not
claim cloud WORM/ComplianceMode equivalence.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Mapping

ALLOWED_REQUEST_PARAMETER_NAMES = frozenset({"document_id"})
DEFAULT_RETENTION_DAYS = 180
GENESIS_HASH = "0" * 64

TERMINAL_STATUSES = frozenset(
    {"SUCCESS", "REJECTED", "FAILED", "INTERRUPTED", "OUTCOME_UNKNOWN"}
)
CLOSURE_TYPES = frozenset({"NORMAL_TERMINAL", "RECOVERY_CLOSURE"})
EVENT_TYPES = frozenset(
    {
        "PRE",
        "TERMINAL",
        "RECOVERY_CLOSURE",
        "RECOVERY_EVIDENCE",
        "CONFLICT",
        "CONTROL_ABORT",
    }
)


class AuditStoreError(RuntimeError):
    """Base class for fail-closed audit store errors."""


class AuditUnavailableError(AuditStoreError):
    """Raised when the ACC or its persistent state cannot be used safely."""


class NotLeaderError(AuditStoreError):
    """Raised when the caller does not hold a valid ACC leader lease."""


class OpenIntentError(AuditStoreError):
    """Raised when the single-flight open intent slot is occupied."""


class RecoveryRequiredError(AuditStoreError):
    """Raised when a pending manifest/intent blocks new commits."""


class IdempotencyConflictError(AuditStoreError):
    """Raised when the same idempotency key is reused with different content."""


class ClosureConflictError(AuditStoreError):
    """Raised when a terminal proposal loses closure arbitration."""

    def __init__(self, message: str, *, conflict_seq: int | None = None) -> None:
        super().__init__(message)
        self.conflict_seq = conflict_seq


class AuditIntegrityError(AuditStoreError):
    """Raised when persisted objects/logs fail integrity checks."""


class ObjectConflictError(AuditIntegrityError):
    """Raised when an immutable object key already holds different bytes."""


@dataclass(frozen=True)
class RetentionPolicy:
    """Minimum retention policy metadata.

    180 days is the Owner-directed default for this first implementation and
    is configurable. It is not represented as a confirmed legal retention
    requirement. Automatic deletion is intentionally not performed by this
    reference implementation; every committed record carries
    ``retention_until`` and remains readable for audit.
    """

    retention_days: int = DEFAULT_RETENTION_DAYS

    def __post_init__(self) -> None:
        if isinstance(self.retention_days, bool) or not isinstance(
            self.retention_days, int
        ):
            raise ValueError("retention_days must be an integer")
        if not 1 <= self.retention_days <= 36500:
            raise ValueError("retention_days must be between 1 and 36500")

    def retention_until(self, created_at: datetime) -> str:
        if created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=timezone.utc)
        return (
            (created_at.astimezone(timezone.utc) + timedelta(days=self.retention_days))
            .isoformat()
            .replace("+00:00", "Z")
        )

    def is_expired(
        self, retention_until: str, now: float | datetime | None = None
    ) -> bool:
        """Return whether a record's retention metadata has reached its end.

        The caller decides the disposition. This reference implementation does
        not delete records automatically because AP-04 disposition/legal-hold
        policy is still OPEN.
        """

        return parse_iso_time(retention_until) <= time_from_value(now)


@dataclass(frozen=True)
class ObjectRef:
    key: str
    sha256: str
    size: int


@dataclass(frozen=True)
class AppendResult:
    seq: int
    commit_seq: int
    event_id: str
    event_type: str
    idempotency_key: str
    payload_hash: str
    object_key: str
    object_sha256: str
    retention_until: str
    created_at: str
    reused: bool = False


@dataclass(frozen=True)
class VerifyReport:
    high_water_mark: int
    commit_seq: int
    head_hash: str
    event_count: int
    pre_count: int
    terminal_count: int
    recovery_closure_count: int
    conflict_count: int
    control_abort_count: int
    closure_count: int
    dangling_pre: tuple[int, ...]
    sequence_gaps: tuple[int, ...]
    object_integrity_errors: tuple[str, ...]
    manifest_integrity_errors: tuple[str, ...]
    closure_integrity_errors: tuple[str, ...]
    retention_days: int
    retention_until_records: tuple[tuple[int, str], ...]
    ok: bool

    def as_dict(self) -> dict[str, Any]:
        data = self.__dict__.copy()
        for key in (
            "dangling_pre",
            "sequence_gaps",
            "object_integrity_errors",
            "manifest_integrity_errors",
            "closure_integrity_errors",
            "retention_until_records",
        ):
            data[key] = list(data[key])
        return data


def normalize_request_parameter_names(names: tuple[str, ...] | list[str]) -> tuple[str, ...]:
    """Validate the D-15 parameter-name allow-list (names only, never values)."""

    if isinstance(names, str):
        raise ValueError("request_parameter_names must be a sequence of names")
    normalized = tuple(sorted(set(names)))
    if not set(normalized) <= ALLOWED_REQUEST_PARAMETER_NAMES:
        raise ValueError("unsupported audit request parameter metadata name")
    return normalized


def validate_event_metadata(event_type: str, terminal_status: str | None) -> None:
    if event_type not in EVENT_TYPES:
        raise ValueError(f"unsupported event_type: {event_type}")
    if terminal_status is not None and terminal_status not in TERMINAL_STATUSES:
        raise ValueError(f"unsupported terminal_status: {terminal_status}")


def time_from_value(value: float | datetime | None = None) -> datetime:
    if value is None:
        return datetime.now(timezone.utc)
    if isinstance(value, datetime):
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)
    return datetime.fromtimestamp(value, tz=timezone.utc)


def iso_time(value: float | datetime | None = None) -> str:
    return time_from_value(value).isoformat().replace("+00:00", "Z")


def parse_iso_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def normalize_mapping(value: Mapping[str, Any] | None) -> dict[str, Any]:
    return dict(value) if value is not None else {}