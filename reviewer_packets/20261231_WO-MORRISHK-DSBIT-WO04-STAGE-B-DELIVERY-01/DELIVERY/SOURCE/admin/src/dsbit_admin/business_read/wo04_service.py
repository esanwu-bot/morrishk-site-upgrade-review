"""WO-04 local read-only domain service for API-05, API-06 and history list.

This module reuses the accepted S2 read service utilities (scope, visibility,
audit, cursor codec, fail-closed version pointer checks) and adds only the
frozen WO-04 projections.  It performs no writes and opens no database
connection.  External ParserRun IDs are resolved through an injected local
synthetic mapping; internal IDs are never returned or placed in cursors.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone
from functools import cmp_to_key
from typing import Any

from ..models import DocumentArtifact, DocumentRecord, DocumentVersion, ParserRunRecord
from .audit import ReadAuditSink
from .config import BusinessReadSettings
from .errors import BusinessReadError, NotVisibleError
from .models import (
    CallerContext,
    list_envelope,
    to_rfc3339_z,
)
from .service import DOCUMENT_ID_RE, SCOPE_DOCUMENT_READ, ProductCatalogReadService
from .wo04_models import (
    ARTIFACT_STATUSES,
    ARTIFACT_TYPES,
    QC_STATUSES,
    RUN_STATUSES,
    ArtifactMetadataDTO,
    ParserRunListItemDTO,
    ParserRunSummaryDTO,
    QcSummaryDTO,
)
from .wo04_reader import (
    EXTERNAL_PARSER_RUN_ID_RE,
    ParserRunIdMapping,
    StoreWo04Reader,
)

SCOPE_ARTIFACT_READ = "product.artifact.read"
ARTIFACT_CURSOR_KIND = "wo04_artifacts"
ARTIFACT_SORT = "wo04_artifact_created_at_asc_artifact_type_asc_artifact_id_asc"
HISTORY_CURSOR_KIND = "wo04_parser_runs"
HISTORY_SORT = "wo04_parser_run_started_at_desc_null_last_parser_run_id_desc"
RUN_STATUS_SET = set(RUN_STATUSES)
QC_STATUS_SET = set(QC_STATUSES)
ARTIFACT_TYPE_SET = set(ARTIFACT_TYPES)
ARTIFACT_STATUS_SET = set(ARTIFACT_STATUSES)
_SHA256_RE = re.compile(r"^[0-9a-fA-F]{64}$")


def _raw_enum(value: Any) -> Any:
    return getattr(value, "value", value)


def _sort_timestamp(value: datetime) -> str:
    """Normalize a timestamp to a fixed-width UTC string for ordering."""
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).isoformat(timespec="microseconds")


def _history_sort_cmp(a: tuple[str | None, str], b: tuple[str | None, str]) -> int:
    """started_at DESC NULLS LAST, parser_run_id DESC."""
    a_none = a[0] is None
    b_none = b[0] is None
    if a_none != b_none:
        return 1 if a_none else -1
    if not a_none and a[0] != b[0]:
        return -1 if a[0] > b[0] else 1
    if a[1] != b[1]:
        return -1 if a[1] > b[1] else 1
    return 0


def _is_valid_version_id(value: Any) -> bool:
    return isinstance(value, str) and bool(DOCUMENT_ID_RE.match(value))


class ParserRunArtifactReadService(ProductCatalogReadService):
    """Local synthetic-data service for WO-04 API-05/06 and history list."""

    def __init__(
        self,
        store_or_reader: Any,
        settings: BusinessReadSettings,
        parser_run_id_map: ParserRunIdMapping | dict[str, str] | None = None,
        audit_sink: ReadAuditSink | None = None,
        *,
        clock: Any | None = None,
    ) -> None:
        reader = store_or_reader if isinstance(store_or_reader, StoreWo04Reader) else StoreWo04Reader(store_or_reader)
        super().__init__(reader, settings, audit_sink, clock=clock)
        if isinstance(parser_run_id_map, ParserRunIdMapping):
            self.parser_run_ids = parser_run_id_map
        else:
            self.parser_run_ids = ParserRunIdMapping(parser_run_id_map)

    # ------------------------------------------------------------- validation
    def _deny_not_visible_wo04(
        self,
        caller: CallerContext,
        operation: str,
        resource_kind: str,
        *,
        target_external_id: str | None = None,
        reason: str = "not_visible_or_missing",
    ) -> None:
        fields: dict[str, Any] = {
            "operation": operation,
            "reason": reason,
            "resource_kind": resource_kind,
        }
        if target_external_id is not None:
            fields["target_external_id"] = target_external_id
        self._audit(caller, "read_denied", **fields)
        raise NotVisibleError(detail=reason)

    def _validate_external_parser_run_id(self, caller: CallerContext, operation: str, value: Any) -> str:
        if not isinstance(value, str) or not EXTERNAL_PARSER_RUN_ID_RE.fullmatch(value):
            self._deny_invalid(caller, operation, "MALFORMED_PARSER_RUN_ID")
        assert isinstance(value, str)
        return value

    def _validate_version_id(self, caller: CallerContext, operation: str, value: Any) -> str:
        if not _is_valid_version_id(value):
            self._deny_invalid(caller, operation, "MALFORMED_VERSION_ID")
        assert isinstance(value, str)
        return value

    def _validate_run_status(self, caller: CallerContext, operation: str, value: Any) -> str | None:
        if value is None:
            return None
        if not isinstance(value, str) or value not in RUN_STATUS_SET:
            self._deny_invalid(caller, operation, "INVALID_RUN_STATUS")
        return value

    def _validate_artifact_type(self, caller: CallerContext, operation: str, value: Any) -> str | None:
        if value is None:
            return None
        if not isinstance(value, str) or value not in ARTIFACT_TYPE_SET:
            self._deny_invalid(caller, operation, "INVALID_ARTIFACT_TYPE")
        return value

    # ------------------------------------------------------------ visibility
    def _is_document_visible(self, caller: CallerContext, operation: str, doc: DocumentRecord) -> bool:
        products_by_id = {p.product_id: p for p in self.reader.list_products()}
        for link in self._list_links(document_id=doc.document_id):
            if link.unlinked_at is not None:
                continue
            product = products_by_id.get(link.product_id)
            if product is None:
                self._dependency_failure(caller, operation, "ACTIVE_LINK_PRODUCT_MISSING")
            assert product is not None
            if self._visible_product_and_identity(product) is not None:
                return True
        return False

    def _require_visible_document(
        self,
        caller: CallerContext,
        operation: str,
        doc: DocumentRecord,
        *,
        resource_kind: str,
        target_external_id: str | None = None,
    ) -> None:
        if not self._is_document_visible(caller, operation, doc):
            self._deny_not_visible_wo04(
                caller,
                operation,
                resource_kind,
                target_external_id=target_external_id,
            )

    def _is_current_valid_version(self, doc: DocumentRecord, version_id: str) -> bool:
        current = self._resolve_current_version(doc)
        if current is None:
            return False
        return current.version_id == version_id

    def _run_version_matches(self, version_id: str) -> list[tuple[DocumentRecord, DocumentVersion]]:
        matches: list[tuple[DocumentRecord, DocumentVersion]] = []
        for doc in self.reader.list_documents():
            versions = [v for v in doc.versions if v.version_id == version_id]
            if not versions:
                continue
            if len(versions) != 1:
                raise _DuplicateVersionRelation()
            matches.append((doc, versions[0]))
        return matches

    def _resolve_run_document(
        self, caller: CallerContext, operation: str, run: ParserRunRecord
    ) -> tuple[DocumentRecord, DocumentVersion]:
        try:
            matches = self._run_version_matches(run.version_id)
        except _DuplicateVersionRelation:
            self._dependency_failure(caller, operation, "DUPLICATE_VERSION_ID")
            raise AssertionError("unreachable")
        if not matches:
            self._dependency_failure(caller, operation, "PARSER_RUN_VERSION_MISSING")
            raise AssertionError("unreachable")
        if len(matches) > 1:
            self._dependency_failure(caller, operation, "AMBIGUOUS_PARSER_RUN_DOCUMENT_RELATION")
            raise AssertionError("unreachable")
        return matches[0]

    def _resolve_visible_run(
        self,
        caller: CallerContext,
        operation: str,
        external_parser_run_id: str,
    ) -> tuple[ParserRunRecord, DocumentRecord, str]:
        internal_id = self.parser_run_ids.to_internal(external_parser_run_id)
        if internal_id is None:
            self._deny_not_visible_wo04(
                caller,
                operation,
                "parser_run",
                target_external_id=external_parser_run_id,
            )
            raise AssertionError("unreachable")
        run = self.reader.get_parser_run(internal_id)
        if run is None:
            self._deny_not_visible_wo04(
                caller,
                operation,
                "parser_run",
                target_external_id=external_parser_run_id,
            )
            raise AssertionError("unreachable")
        doc, _version = self._resolve_run_document(caller, operation, run)
        self._require_visible_document(
            caller,
            operation,
            doc,
            resource_kind="parser_run",
            target_external_id=external_parser_run_id,
        )
        if self._is_admin_bff(caller):
            # Admin history reads still require a structurally valid current
            # version pointer (C-04 fail-closed) even though historical and
            # archived runs remain readable.
            self._resolve_current_version(doc)
        elif not self._is_current_valid_version(doc, run.version_id):
            # Normal BFF: only current valid version Run is readable; historical
            # / archived Run is indistinguishable from a missing resource.
            self._deny_not_visible_wo04(
                caller,
                operation,
                "parser_run",
                target_external_id=external_parser_run_id,
                reason="not_visible_or_missing",
            )
        return run, doc, internal_id

    # ------------------------------------------------------------- projection
    def _validate_stored_run_fields(self, caller: CallerContext, operation: str, run: ParserRunRecord) -> tuple[str, str | None]:
        run_status = _raw_enum(run.run_status)
        if run_status not in RUN_STATUS_SET:
            self._dependency_failure(caller, operation, "INVALID_STORED_RUN_STATUS")
        qc_status = _raw_enum(run.qc_status) if run.qc_status is not None else None
        if qc_status is not None and qc_status not in QC_STATUS_SET:
            self._dependency_failure(caller, operation, "INVALID_STORED_QC_STATUS")
        return run_status, qc_status

    @staticmethod
    def _trusted_warning_count(run: ParserRunRecord) -> int | None:
        """Return warning_count only when the stored warnings list is trusted complete.

        The accepted S2 model has no dedicated completeness flag.  A manifest
        digest (set only after the manifest warnings list was validated) plus a
        terminal COMPLETED status and an explicit QC status is the narrowest
        available trusted-source criterion.  Otherwise fail closed to null.
        Never turn an unknown/default empty list into a fabricated 0.
        """
        if _raw_enum(run.run_status) != "COMPLETED":
            return None
        if run.qc_status is None:
            return None
        manifest_sha = getattr(run, "run_manifest_sha256", None)
        if not isinstance(manifest_sha, str) or not _SHA256_RE.fullmatch(manifest_sha):
            return None
        warnings = run.warnings
        if not isinstance(warnings, list):
            return None
        qc_status = _raw_enum(run.qc_status)
        if qc_status == "PASS_WITH_WARNINGS" and len(warnings) == 0:
            # PASS_WITH_WARNINGS with an empty list is internally inconsistent;
            # do not claim a complete zero-warning summary.
            return None
        if qc_status == "PASS" and len(warnings) > 0:
            # PASS with a non-empty warning list is internally inconsistent;
            # refuse to publish a warning count from untrusted state.
            return None
        return len(warnings)

    def _build_qc_summary(
        self, caller: CallerContext, operation: str, run: ParserRunRecord, qc_status: str | None
    ) -> QcSummaryDTO | None:
        if qc_status is None:
            return None
        return QcSummaryDTO(
            status=qc_status,
            warning_count=self._trusted_warning_count(run),
            warnings=[],
        )

    def _build_run_summary(
        self,
        caller: CallerContext,
        operation: str,
        run: ParserRunRecord,
        document_id: str,
        external_parser_run_id: str,
    ) -> ParserRunSummaryDTO:
        run_status, qc_status = self._validate_stored_run_fields(caller, operation, run)
        qc_summary = self._build_qc_summary(caller, operation, run, qc_status)
        started_at = to_rfc3339_z(run.started_at) if run.started_at is not None else None
        finished_at = to_rfc3339_z(run.finished_at) if run.finished_at is not None else None
        return ParserRunSummaryDTO(
            parser_run_id=external_parser_run_id,
            document_id=document_id,
            version_id=run.version_id,
            run_status=run_status,
            parser_version=run.parser_version,
            started_at=started_at,
            finished_at=finished_at,
            qc_summary=qc_summary,
        )

    def _build_run_list_item(
        self,
        caller: CallerContext,
        operation: str,
        run: ParserRunRecord,
        external_parser_run_id: str,
    ) -> tuple[tuple[str | None, str], ParserRunListItemDTO]:
        run_status, qc_status = self._validate_stored_run_fields(caller, operation, run)
        qc_summary = self._build_qc_summary(caller, operation, run, qc_status)
        started_key = _sort_timestamp(run.started_at) if run.started_at is not None else None
        started_at = to_rfc3339_z(run.started_at) if run.started_at is not None else None
        finished_at = to_rfc3339_z(run.finished_at) if run.finished_at is not None else None
        dto = ParserRunListItemDTO(
            parser_run_id=external_parser_run_id,
            version_id=run.version_id,
            run_status=run_status,
            parser_version=run.parser_version,
            started_at=started_at,
            finished_at=finished_at,
            qc_summary=qc_summary,
        )
        return (started_key, external_parser_run_id), dto

    def _build_artifact_dto(
        self,
        caller: CallerContext,
        operation: str,
        artifact: DocumentArtifact,
        *,
        document_id: str,
        version_id: str,
        external_parser_run_id: str,
    ) -> ArtifactMetadataDTO:
        artifact_type = _raw_enum(artifact.artifact_type)
        if artifact_type not in ARTIFACT_TYPE_SET:
            self._dependency_failure(caller, operation, "INVALID_STORED_ARTIFACT_TYPE")
        artifact_status = _raw_enum(artifact.artifact_status)
        if artifact_status not in ARTIFACT_STATUS_SET:
            self._dependency_failure(caller, operation, "INVALID_STORED_ARTIFACT_STATUS")
        return ArtifactMetadataDTO(
            artifact_id=artifact.artifact_id,
            artifact_type=artifact_type,
            artifact_status=artifact_status,
            document_id=document_id,
            version_id=version_id,
            parser_run_id=external_parser_run_id,
            file_size_bytes=artifact.file_size_bytes,
            media_type=artifact.media_type,
            schema_version=artifact.schema_version,
            record_count=artifact.record_count,
            created_at=to_rfc3339_z(artifact.created_at),
        )

    # ------------------------------------------------------------------ APIs
    def get_parser_run(
        self,
        caller: CallerContext,
        parser_run_id: str,
        ctx: Any = None,
    ) -> dict[str, Any]:
        operation = "get_parser_run"
        caller = self._apply_ctx(caller, ctx)
        try:
            self._require_scope(caller, operation, SCOPE_DOCUMENT_READ)
            external_id = self._validate_external_parser_run_id(caller, operation, parser_run_id)
            run, doc, _internal_id = self._resolve_visible_run(caller, operation, external_id)
            dto = self._build_run_summary(caller, operation, run, doc.document_id, external_id)
            self._audit(
                caller,
                "read_parser_run",
                api="API-05",
                operation=operation,
                target_parser_run_id=external_id,
                result_count=1,
            )
            return dto.model_dump(mode="json")
        except BusinessReadError:
            raise
        except Exception:  # noqa: BLE001
            self._dependency_failure(caller, operation, "READ_DEPENDENCY_ERROR", audit=False)
            raise AssertionError("unreachable")

    def list_parser_run_artifacts(
        self,
        caller: CallerContext,
        parser_run_id: str,
        artifact_type: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        ctx: Any = None,
    ) -> dict[str, Any]:
        operation = "list_parser_run_artifacts"
        caller = self._apply_ctx(caller, ctx)
        try:
            self._require_scope(caller, operation, SCOPE_ARTIFACT_READ)
            external_id = self._validate_external_parser_run_id(caller, operation, parser_run_id)
            validated_type = self._validate_artifact_type(caller, operation, artifact_type)
            effective_limit = self._validate_limit(caller, operation, limit)
            filter_fp = self._fingerprint({"parser_run_id": external_id, "artifact_type": validated_type})

            run, doc, internal_id = self._resolve_visible_run(caller, operation, external_id)
            artifacts = list(self.reader.list_artifacts(parser_run_id=internal_id))
            rows: list[tuple[tuple[str, str, str], ArtifactMetadataDTO]] = []
            for artifact in artifacts:
                # Owner-granted API-06 constraint: every returned Artifact must
                # carry a non-null parser_run_id equal to the requested Run.
                # Version-level (null) and other-Run artifacts are excluded.
                if artifact.parser_run_id is None or artifact.parser_run_id != internal_id:
                    continue
                if artifact.document_id != doc.document_id or artifact.version_id != run.version_id:
                    self._dependency_failure(caller, operation, "ARTIFACT_RUN_ASSOCIATION_INCONSISTENT")
                if artifact.artifact_type not in ARTIFACT_TYPE_SET:
                    self._dependency_failure(caller, operation, "INVALID_STORED_ARTIFACT_TYPE")
                if artifact.artifact_status not in ARTIFACT_STATUS_SET:
                    self._dependency_failure(caller, operation, "INVALID_STORED_ARTIFACT_STATUS")
                if validated_type is not None and artifact.artifact_type != validated_type:
                    continue
                created_key = _sort_timestamp(artifact.created_at)
                dto = self._build_artifact_dto(
                    caller,
                    operation,
                    artifact,
                    document_id=doc.document_id,
                    version_id=run.version_id,
                    external_parser_run_id=external_id,
                )
                rows.append(((created_key, artifact.artifact_type, artifact.artifact_id), dto))

            rows.sort(key=lambda item: item[0])

            if cursor is not None:
                payload = self._decode_cursor(
                    caller,
                    operation,
                    cursor,
                    kind=ARTIFACT_CURSOR_KIND,
                    filter_fp=filter_fp,
                    sort=ARTIFACT_SORT,
                )
                last = payload.get("last")
                if (
                    not isinstance(last, list)
                    or len(last) != 3
                    or not all(isinstance(part, str) and part for part in last)
                ):
                    self._deny_invalid(caller, operation, "INVALID_CURSOR_LAST")
                last_key = (last[0], last[1], last[2])
                rows = [row for row in rows if row[0] > last_key]

            has_more = len(rows) > effective_limit
            selected = rows[:effective_limit]
            next_cursor = None
            if has_more and selected:
                last_key = selected[-1][0]
                next_cursor = self.cursor_codec.encode(
                    {
                        "k": ARTIFACT_CURSOR_KIND,
                        "f": filter_fp,
                        "s": ARTIFACT_SORT,
                        "last": [last_key[0], last_key[1], last_key[2]],
                    }
                )
            envelope = list_envelope(
                [dto for _, dto in selected],
                limit=effective_limit,
                has_more=has_more,
                next_cursor=next_cursor,
            )
            self._audit(
                caller,
                "read_parser_run_artifacts",
                api="API-06",
                operation=operation,
                target_parser_run_id=external_id,
                artifact_type=validated_type,
                result_count=len(selected),
                has_more=has_more,
                limit=effective_limit,
            )
            return envelope
        except BusinessReadError:
            raise
        except Exception:  # noqa: BLE001
            self._dependency_failure(caller, operation, "READ_DEPENDENCY_ERROR", audit=False)
            raise AssertionError("unreachable")

    def list_parser_runs_for_version(
        self,
        caller: CallerContext,
        version_id: str,
        run_status: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        ctx: Any = None,
    ) -> dict[str, Any]:
        operation = "list_parser_runs_for_version"
        caller = self._apply_ctx(caller, ctx)
        try:
            self._require_scope(caller, operation, SCOPE_DOCUMENT_READ)
            validated_version_id = self._validate_version_id(caller, operation, version_id)
            validated_status = self._validate_run_status(caller, operation, run_status)
            effective_limit = self._validate_limit(caller, operation, limit)
            if not self._is_admin_bff(caller):
                # History list is Admin BFF only; ordinary BFF gets 403(b)
                # without a scope challenge and without resource probing.
                self._deny_not_visible_wo04(
                    caller,
                    operation,
                    "parser_run_history",
                    target_external_id=validated_version_id,
                    reason="admin_bff_history_not_allowed",
                )
            filter_fp = self._fingerprint(
                {"version_id": validated_version_id, "run_status": validated_status}
            )
            try:
                matches = self._run_version_matches(validated_version_id)
            except _DuplicateVersionRelation:
                self._dependency_failure(caller, operation, "DUPLICATE_VERSION_ID")
                raise AssertionError("unreachable")
            if not matches:
                self._deny_not_visible_wo04(
                    caller,
                    operation,
                    "parser_run_history",
                    target_external_id=validated_version_id,
                )
                raise AssertionError("unreachable")
            if len(matches) > 1:
                self._dependency_failure(caller, operation, "AMBIGUOUS_DOCUMENT_VERSION_RELATION")
                raise AssertionError("unreachable")
            doc, _version = matches[0]
            self._require_visible_document(
                caller,
                operation,
                doc,
                resource_kind="parser_run_history",
                target_external_id=validated_version_id,
            )
            # Admin history reads fail closed if the document's current
            # version pointer is structurally broken (C-04).
            self._resolve_current_version(doc)

            runs = list(self.reader.list_parser_runs(version_id=validated_version_id))
            rows: list[tuple[tuple[str | None, str], ParserRunListItemDTO]] = []
            for run in runs:
                if run.version_id != validated_version_id:
                    continue
                if validated_status is not None and _raw_enum(run.run_status) != validated_status:
                    continue
                external_id = self.parser_run_ids.to_external(run.parser_run_id)
                if external_id is None:
                    # An unmapped internal Run cannot be exposed safely and
                    # cannot be silently dropped from a visible history page.
                    self._dependency_failure(caller, operation, "PARSER_RUN_EXTERNAL_ID_MAPPING_MISSING")
                    raise AssertionError("unreachable")
                key, dto = self._build_run_list_item(caller, operation, run, external_id)
                rows.append((key, dto))

            rows.sort(key=cmp_to_key(lambda left, right: _history_sort_cmp(left[0], right[0])))

            if cursor is not None:
                payload = self._decode_cursor(
                    caller,
                    operation,
                    cursor,
                    kind=HISTORY_CURSOR_KIND,
                    filter_fp=filter_fp,
                    sort=HISTORY_SORT,
                )
                last = payload.get("last")
                if (
                    not isinstance(last, list)
                    or len(last) != 2
                    or (last[0] is not None and not isinstance(last[0], str))
                    or not isinstance(last[1], str)
                    or not EXTERNAL_PARSER_RUN_ID_RE.fullmatch(last[1])
                ):
                    self._deny_invalid(caller, operation, "INVALID_CURSOR_LAST")
                last_key = (last[0], last[1])
                rows = [row for row in rows if _history_sort_cmp(row[0], last_key) > 0]

            has_more = len(rows) > effective_limit
            selected = rows[:effective_limit]
            next_cursor = None
            if has_more and selected:
                last_key = selected[-1][0]
                next_cursor = self.cursor_codec.encode(
                    {
                        "k": HISTORY_CURSOR_KIND,
                        "f": filter_fp,
                        "s": HISTORY_SORT,
                        "last": [last_key[0], last_key[1]],
                    }
                )
            envelope = list_envelope(
                [dto for _, dto in selected],
                limit=effective_limit,
                has_more=has_more,
                next_cursor=next_cursor,
            )
            self._audit(
                caller,
                "read_parser_runs",
                api="WO04_HISTORY",
                operation=operation,
                target_version_id=validated_version_id,
                run_status=validated_status,
                result_count=len(selected),
                has_more=has_more,
                limit=effective_limit,
            )
            return envelope
        except BusinessReadError:
            raise
        except Exception:  # noqa: BLE001
            self._dependency_failure(caller, operation, "READ_DEPENDENCY_ERROR", audit=False)
            raise AssertionError("unreachable")


class _DuplicateVersionRelation(Exception):
    pass
