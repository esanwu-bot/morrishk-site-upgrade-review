"""Runtime wiring for the local Ds Bit production-pilot services.

All services built here are strictly local-pilot-only:
* loopback-only binds;
* database = ``dsbit_production_pilot_local`` only;
* Business API auth is explicitly marked ``LOCAL_SYNTHETIC_AUTH_ONLY`` and is
  never a claim that Keycloak/OAuth has been integrated;
* no in-memory data fallback is used for real pilot reads.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Callable, Mapping

from pydantic import SecretStr

from .app import create_admin_app
from .artifact_storage import APPROVED_ARTIFACT_STORAGE_ROOT
from .audit import PostgresAuditSink
from .business_api_v1_local_auth import LocalSyntheticTokenVerifier
from .business_api_v1_local_wo04 import create_wo04_local_app
from .business_read.config import BusinessReadSettings, load_settings_from_env
from .pilot_postgres import (
    DeterministicParserRunIdMapping,
    PilotReadOnlyConnectionProvider,
    PostgresWo04Reader,
)
from .business_read.wo04_service import ParserRunArtifactReadService
from .config import AdminSettings
from .pilot_db import (
    PILOT_ADMIN_ROLE,
    PILOT_BUSINESS_READ_ROLE,
    PILOT_DATABASE_NAME,
    PILOT_PARSER_ROLE,
    PilotPostgresDatabase,
    validate_pilot_database_url,
)
from .postgres_store import PostgresAdminStore

LOCAL_PILOT_SYNTHETIC_AUTH_ONLY = "LOCAL_SYNTHETIC_AUTH_ONLY"
PILOT_ENVIRONMENT_LABEL = "本地生产试点环境 · 本地合成测试数据（非生产）"
PILOT_STORAGE_SUBDIR = "wo_dsbit_local_pilot_20261231"
DEFAULT_PILOT_ADMIN_PORT = 8092
DEFAULT_PILOT_BUSINESS_API_PORT = 8091
DEFAULT_PILOT_PARSER_PORT = 8093
STAGE_B1_IMPLEMENTATION_COMMIT = "55852f126d50971c67c42f0c2613ae585217adfd"


def default_pilot_storage_root() -> Path:
    root = APPROVED_ARTIFACT_STORAGE_ROOT / PILOT_STORAGE_SUBDIR
    root.mkdir(parents=True, exist_ok=True)
    return root


def build_pilot_admin_settings(
    *,
    bind_port: int = DEFAULT_PILOT_ADMIN_PORT,
    storage_root: str | Path | None = None,
) -> AdminSettings:
    root = Path(storage_root) if storage_root is not None else default_pilot_storage_root()
    return AdminSettings(
        environment_label=PILOT_ENVIRONMENT_LABEL,
        bind_host="127.0.0.1",
        bind_port=int(bind_port),
        local_test_auth_enabled=True,
        artifact_storage_root=str(root),
        parser_project_root=r"E:\workspace\icpdf-extractor-stage-b1",
        parser_pythonpath=r"E:\workspace\icpdf-extractor-stage-b1\src",
        parser_interpreter=r"D:\Program Files (x86)\python\python.exe",
        parser_expected_commit=STAGE_B1_IMPLEMENTATION_COMMIT,
    )


def build_pilot_admin_app(
    database_url: str,
    *,
    expected_username: str = PILOT_ADMIN_ROLE,
    bind_port: int = DEFAULT_PILOT_ADMIN_PORT,
    storage_root: str | Path | None = None,
    parser_runner: Any | None = None,
):
    validate_pilot_database_url(database_url, expected_username=expected_username)
    settings = build_pilot_admin_settings(bind_port=bind_port, storage_root=storage_root)
    db = PilotPostgresDatabase(database_url, expected_username=expected_username)
    app = create_admin_app(
        settings,
        store=PostgresAdminStore(db),
        audit_sink=PostgresAuditSink(db),
        parser_runner=parser_runner,
    )
    app.state.pilot_database = db
    app.state.pilot_expected_username = expected_username
    app.state.pilot_auth_mode = "LOCAL_TEST_IDENTITY_SIMULATION_ONLY"
    app.state.pilot_database_name = PILOT_DATABASE_NAME
    return app


def build_pilot_business_settings(
    *,
    read_database_url: str | None = None,
    env: Mapping[str, str] | None = None,
) -> BusinessReadSettings:
    settings = load_settings_from_env(dict(env) if env is not None else None)
    if read_database_url is not None:
        settings = settings.model_copy(update={"read_database_url": SecretStr(read_database_url)})
    effective_url = (
        settings.read_database_url.get_secret_value()
        if settings.read_database_url is not None
        else os.environ.get("DSBIT_V1_READ_DATABASE_URL", "")
    )
    if not effective_url:
        raise ValueError("DSBIT_V1_READ_DATABASE_URL is required for real PostgreSQL pilot reads")
    validate_pilot_database_url(effective_url, expected_username=PILOT_BUSINESS_READ_ROLE)
    return settings


def build_pilot_business_api_app(
    *,
    read_database_url: str | None = None,
    settings: BusinessReadSettings | None = None,
    tokens: Mapping[str, Mapping[str, Any]] | None = None,
    now: Callable[[], float] | None = None,
):
    """Build API-01..06 + Parser Run History over real pilot PostgreSQL."""

    if settings is None:
        settings = build_pilot_business_settings(read_database_url=read_database_url)
    if settings.read_database_url is not None:
        effective_url = settings.read_database_url.get_secret_value()
    else:
        effective_url = read_database_url or os.environ.get("DSBIT_V1_READ_DATABASE_URL", "")
    validate_pilot_database_url(effective_url, expected_username=PILOT_BUSINESS_READ_ROLE)
    provider = PilotReadOnlyConnectionProvider(effective_url)
    reader = PostgresWo04Reader(provider)
    mapping = DeterministicParserRunIdMapping(reader.list_parser_runs)
    service = ParserRunArtifactReadService(
        reader,
        settings,
        parser_run_id_map=mapping,
    )
    verifier = LocalSyntheticTokenVerifier(tokens or {}, now=now)
    app = create_wo04_local_app(
        service=service,
        settings=settings,
        token_verifier=verifier,
    )
    app.state.pilot_auth_mode = LOCAL_PILOT_SYNTHETIC_AUTH_ONLY
    app.state.pilot_database_name = PILOT_DATABASE_NAME
    app.state.pilot_reader = reader
    app.state.pilot_parser_run_id_mapping = mapping
    return app


def load_pilot_tokens_from_env(env: Mapping[str, str] | None = None) -> dict[str, dict[str, Any]]:
    source = dict(os.environ if env is None else env)
    path = source.get("DS_PILOT_TOKENS_JSON", "").strip()
    raw = ""
    if path:
        raw = Path(path).read_text(encoding="utf-8")
    else:
        raw = source.get("DS_PILOT_TOKENS", "").strip()
    if not raw:
        raise ValueError("DS_PILOT_TOKENS_JSON path or DS_PILOT_TOKENS JSON is required")
    parsed = json.loads(raw)
    if not isinstance(parsed, dict) or not parsed:
        raise ValueError("pilot synthetic token map must be a non-empty JSON object")
    tokens: dict[str, dict[str, Any]] = {}
    for token, claims in parsed.items():
        if not isinstance(token, str) or not token or not isinstance(claims, dict):
            raise ValueError("pilot synthetic token map entries must be token -> claim object")
        tokens[token] = claims
    return tokens
