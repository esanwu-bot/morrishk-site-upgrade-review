"""Explicit read-projection DTOs for WO-04 API-05, API-06 and history list.

Only frozen contract fields are declared.  Internal ParserRun identifiers,
artifact storage metadata, raw warnings and ORM/database keys are never part
of these response models.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import Field, field_validator

from .models import StrictDTO

ARTIFACT_TYPES = (
    "SOURCE_PDF",
    "DERIVED_PDF",
    "PARSE_JSON",
    "PARSE_PARQUET",
    "QC_REPORT",
    "RUN_MANIFEST",
)
ARTIFACT_STATUSES = (
    "REGISTERED",
    "NOT_PRODUCED_BY_STAGE_B1",
    "NOT_PRODUCED",
)
RUN_STATUSES = ("QUEUED", "RUNNING", "COMPLETED", "FAILED")
QC_STATUSES = ("PASS", "PASS_WITH_WARNINGS", "FAIL")


class QcSummaryDTO(StrictDTO):
    """Frozen §5.3 QC summary; warnings are fixed to an empty list."""

    status: Literal["PASS", "PASS_WITH_WARNINGS", "FAIL"] | None = None
    warning_count: int | None = Field(default=None, ge=0)
    warnings: list[Any] = Field(default_factory=list)

    @field_validator("warnings")
    @classmethod
    def _warnings_must_be_empty(cls, value: list[Any]) -> list[Any]:
        if value:
            raise ValueError("warnings must be an empty list under fail-closed policy")
        return []


class ParserRunSummaryDTO(StrictDTO):
    parser_run_id: str = Field(min_length=1)
    document_id: str = Field(min_length=1)
    version_id: str = Field(min_length=1)
    run_status: Literal["QUEUED", "RUNNING", "COMPLETED", "FAILED"]
    parser_version: str | None = None
    started_at: str | None = None
    finished_at: str | None = None
    qc_summary: QcSummaryDTO | None = None


class ParserRunListItemDTO(StrictDTO):
    parser_run_id: str = Field(min_length=1)
    version_id: str = Field(min_length=1)
    run_status: Literal["QUEUED", "RUNNING", "COMPLETED", "FAILED"]
    parser_version: str | None = None
    started_at: str | None = None
    finished_at: str | None = None
    qc_summary: QcSummaryDTO | None = None


class ArtifactMetadataDTO(StrictDTO):
    artifact_id: str = Field(min_length=1)
    artifact_type: Literal[
        "SOURCE_PDF",
        "DERIVED_PDF",
        "PARSE_JSON",
        "PARSE_PARQUET",
        "QC_REPORT",
        "RUN_MANIFEST",
    ]
    artifact_status: Literal[
        "REGISTERED",
        "NOT_PRODUCED_BY_STAGE_B1",
        "NOT_PRODUCED",
    ]
    document_id: str = Field(min_length=1)
    version_id: str = Field(min_length=1)
    parser_run_id: str = Field(min_length=1)
    file_size_bytes: int | None = None
    media_type: str | None = None
    schema_version: str | None = None
    record_count: int | None = None
    created_at: str
