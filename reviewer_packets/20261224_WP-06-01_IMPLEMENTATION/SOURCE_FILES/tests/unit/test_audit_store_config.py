"""Unit tests for WP-06-01 audit store configuration."""

from __future__ import annotations

import pytest

from icpdf.api.config import (
    ENV_AUDIT_ACC_DB,
    ENV_AUDIT_LOG,
    ENV_AUDIT_OBJECT_DIR,
    ENV_AUDIT_RETENTION_DAYS,
    ENV_DATABASE_URL,
    ENV_ISSUER,
    ServerConfigError,
    load_config_from_env,
)


def _base_env() -> dict[str, str]:
    return {
        ENV_ISSUER: "http://localhost:8080/realms/dsbit-business-api",
        ENV_DATABASE_URL: "postgresql://icpdf_wp02_test_role@127.0.0.1:5432/icpdf_wp02_test",
    }


def test_store_paths_can_replace_legacy_jsonl_path() -> None:
    env = _base_env()
    env[ENV_AUDIT_ACC_DB] = "synthetic-acc.sqlite3"
    env[ENV_AUDIT_OBJECT_DIR] = "synthetic-audit-objects"
    cfg = load_config_from_env(env)
    assert cfg.audit_log_path == ""
    assert cfg.audit_acc_db_path == "synthetic-acc.sqlite3"
    assert cfg.audit_object_dir == "synthetic-audit-objects"
    assert cfg.audit_retention_days == 180
    assert cfg.host == "127.0.0.1"


def test_store_paths_with_custom_retention() -> None:
    env = _base_env()
    env[ENV_AUDIT_ACC_DB] = "synthetic-acc.sqlite3"
    env[ENV_AUDIT_OBJECT_DIR] = "synthetic-audit-objects"
    env[ENV_AUDIT_RETENTION_DAYS] = "45"
    cfg = load_config_from_env(env)
    assert cfg.audit_retention_days == 45


def test_legacy_jsonl_config_without_store_remains_supported() -> None:
    env = _base_env()
    env[ENV_AUDIT_LOG] = "synthetic-audit.jsonl"
    cfg = load_config_from_env(env)
    assert cfg.audit_log_path == "synthetic-audit.jsonl"
    assert cfg.audit_acc_db_path is None
    assert cfg.audit_object_dir is None
    assert cfg.audit_retention_days == 180


@pytest.mark.parametrize(
    "only_key",
    [ENV_AUDIT_ACC_DB, ENV_AUDIT_OBJECT_DIR],
)
def test_store_paths_must_be_set_together(only_key: str) -> None:
    env = _base_env()
    env[only_key] = "synthetic-path"
    with pytest.raises(ServerConfigError):
        load_config_from_env(env)


@pytest.mark.parametrize("value", ["0", "36501", "-1", "abc", "180.5"])
def test_invalid_retention_days_rejected(value: str) -> None:
    env = _base_env()
    env[ENV_AUDIT_ACC_DB] = "synthetic-acc.sqlite3"
    env[ENV_AUDIT_OBJECT_DIR] = "synthetic-audit-objects"
    env[ENV_AUDIT_RETENTION_DAYS] = value
    with pytest.raises(ServerConfigError):
        load_config_from_env(env)


def test_missing_all_audit_destinations_fails_closed() -> None:
    env = _base_env()
    with pytest.raises(ServerConfigError):
        load_config_from_env(env)


def test_server_build_wires_audit_store_when_store_env_is_configured(
    tmp_path,
) -> None:
    from icpdf.api.server import build_app_from_config

    env = _base_env()
    env[ENV_AUDIT_ACC_DB] = str(tmp_path / "acc.sqlite3")
    env[ENV_AUDIT_OBJECT_DIR] = str(tmp_path / "objects")
    env[ENV_AUDIT_RETENTION_DAYS] = "60"
    cfg = load_config_from_env(env)
    app = build_app_from_config(cfg)
    store = app.state.product_read_audit_store
    assert store is not None
    assert app.state.product_read_audit_sink is None
    assert store.retention_policy.retention_days == 60
    assert (tmp_path / "acc.sqlite3").exists()


def test_server_build_keeps_legacy_jsonl_sink_when_store_not_configured(
    tmp_path,
) -> None:
    from icpdf.api.server import build_app_from_config

    env = _base_env()
    env[ENV_AUDIT_LOG] = str(tmp_path / "audit.jsonl")
    cfg = load_config_from_env(env)
    app = build_app_from_config(cfg)
    assert app.state.product_read_audit_store is None
    assert app.state.product_read_audit_sink is not None