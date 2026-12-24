"""Fail-closed environment configuration for the local product.read server."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Mapping

from icpdf.api.jwt_verifier import derive_jwks_url
from icpdf.api.postgres_repository import validate_database_url

ENV_ISSUER = "ICPDF_PRODUCT_READ_ISSUER"
ENV_DATABASE_URL = "ICPDF_PRODUCT_READ_DATABASE_URL"
ENV_AUDIT_LOG = "ICPDF_PRODUCT_READ_AUDIT_LOG"
ENV_AUDIT_ACC_DB = "ICPDF_PRODUCT_READ_AUDIT_ACC_DB"
ENV_AUDIT_OBJECT_DIR = "ICPDF_PRODUCT_READ_AUDIT_OBJECT_DIR"
ENV_AUDIT_RETENTION_DAYS = "ICPDF_PRODUCT_READ_AUDIT_RETENTION_DAYS"
ENV_HOST = "ICPDF_PRODUCT_READ_HOST"
ENV_PORT = "ICPDF_PRODUCT_READ_PORT"

LOCAL_BIND_HOST = "127.0.0.1"


class ServerConfigError(ValueError):
    """Raised when server configuration is missing or unsafe."""


@dataclass(frozen=True)
class ProductReadServerConfig:
    issuer: str
    jwks_url: str
    database_url: str
    audit_log_path: str
    host: str = LOCAL_BIND_HOST
    port: int = 8000
    # WP-06-01 optional ACC-backed audit store configuration. When both paths
    # are set, the local entrypoint uses the pre/terminal store instead of the
    # legacy JSONL sink. Production deployment remains out of scope.
    audit_acc_db_path: str | None = None
    audit_object_dir: str | None = None
    audit_retention_days: int = 180


def load_config_from_env(
    environ: Mapping[str, str] | None = None,
) -> ProductReadServerConfig:
    env = os.environ if environ is None else environ

    issuer = (env.get(ENV_ISSUER) or "").strip()
    if not issuer:
        raise ServerConfigError(f"missing required environment variable {ENV_ISSUER}")
    try:
        jwks_url = derive_jwks_url(issuer)
    except ValueError as exc:
        raise ServerConfigError(f"invalid {ENV_ISSUER}: {exc}") from None

    database_url = (env.get(ENV_DATABASE_URL) or "").strip()
    if not database_url:
        raise ServerConfigError(
            f"missing required environment variable {ENV_DATABASE_URL}"
        )
    try:
        validate_database_url(database_url)
    except ValueError as exc:
        raise ServerConfigError(f"invalid {ENV_DATABASE_URL}: {exc}") from None

    audit_log_path = (env.get(ENV_AUDIT_LOG) or "").strip()
    audit_acc_db_path = (env.get(ENV_AUDIT_ACC_DB) or "").strip() or None
    audit_object_dir = (env.get(ENV_AUDIT_OBJECT_DIR) or "").strip() or None
    if bool(audit_acc_db_path) != bool(audit_object_dir):
        raise ServerConfigError(
            f"{ENV_AUDIT_ACC_DB} and {ENV_AUDIT_OBJECT_DIR} must be set together"
        )
    if not audit_log_path and not (audit_acc_db_path and audit_object_dir):
        raise ServerConfigError(
            f"missing required environment variable {ENV_AUDIT_LOG} "
            f"(or set both {ENV_AUDIT_ACC_DB} and {ENV_AUDIT_OBJECT_DIR})"
        )

    raw_retention_days = (env.get(ENV_AUDIT_RETENTION_DAYS) or "180").strip()
    try:
        audit_retention_days = int(raw_retention_days)
    except ValueError:
        raise ServerConfigError(
            f"{ENV_AUDIT_RETENTION_DAYS} must be an integer"
        ) from None
    if not 1 <= audit_retention_days <= 36500:
        raise ServerConfigError(
            f"{ENV_AUDIT_RETENTION_DAYS} must be between 1 and 36500"
        )

    host = (env.get(ENV_HOST) or LOCAL_BIND_HOST).strip()
    if host != LOCAL_BIND_HOST:
        raise ServerConfigError(
            f"{ENV_HOST} must be {LOCAL_BIND_HOST} for this local-only entrypoint"
        )

    raw_port = (env.get(ENV_PORT) or "8000").strip()
    try:
        port = int(raw_port)
    except ValueError:
        raise ServerConfigError(f"{ENV_PORT} must be an integer") from None
    if not 1 <= port <= 65535:
        raise ServerConfigError(f"{ENV_PORT} must be between 1 and 65535")

    return ProductReadServerConfig(
        issuer=issuer,
        jwks_url=jwks_url,
        database_url=database_url,
        audit_log_path=audit_log_path,
        host=host,
        port=port,
        audit_acc_db_path=audit_acc_db_path,
        audit_object_dir=audit_object_dir,
        audit_retention_days=audit_retention_days,
    )