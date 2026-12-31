"""Local production-pilot PostgreSQL boundary (WO-DSBIT-PRODUCTION-LOCAL-DEPLOYMENT-PILOT-01).

This module deliberately does NOT weaken the existing accepted
``validate_admin_database_url`` boundary for ``dsbit_admin_local``.  Instead it
adds a separate, explicit boundary for the isolated local pilot database
``dsbit_production_pilot_local``.  Only loopback hosts and that exact database
name are accepted; no cloud or production host can be reached through this
boundary.

The pilot database is a local validation target, not production.
"""

from __future__ import annotations

from contextlib import contextmanager
import os
import threading
from typing import Iterator

import psycopg
from psycopg.conninfo import conninfo_to_dict
from psycopg.rows import dict_row

from .db import PostgresDatabase, _all_loopback, _LOOPBACK_HOSTS, _LOOPBACK_HOSTADDRS

PILOT_DATABASE_NAME = "dsbit_production_pilot_local"
PILOT_DATABASE_ENV_VAR = "DS_PILOT_DATABASE_URL"
PILOT_ADMIN_ROLE = "dsbit_admin_app"
PILOT_PARSER_ROLE = "dsbit_parser_local"
PILOT_BUSINESS_READ_ROLE = "dsbit_business_read"
PILOT_MIGRATION_OWNER_ROLE = "dsbit_admin_owner"
PILOT_ALLOWED_ROLES = frozenset({
    PILOT_ADMIN_ROLE,
    PILOT_PARSER_ROLE,
    PILOT_MIGRATION_OWNER_ROLE,
    PILOT_BUSINESS_READ_ROLE,
})


def validate_pilot_database_url(
    database_url: str,
    *,
    expected_username: str | None = None,
) -> dict[str, str]:
    """Validate the fail-closed local pilot database URL.

    Error messages never echo the URL.  Only loopback hosts and the exact
    local pilot database name are accepted; an optional role check lets
    callers enforce the identity boundary (Admin/Parser/Reader).
    """

    if not isinstance(database_url, str) or not database_url.strip():
        raise ValueError("pilot database URL must be a non-empty string")
    if not (database_url.startswith("postgresql://") or database_url.startswith("postgres://")):
        raise ValueError("pilot database URL must use the postgresql:// scheme")
    try:
        params = conninfo_to_dict(database_url)
    except Exception:
        raise ValueError("pilot database URL is not a valid PostgreSQL connection URI") from None
    if "service" in params:
        raise ValueError("pilot database URL must not use the service parameter")
    host = params.get("host")
    hostaddr = params.get("hostaddr")
    if host is None and hostaddr is None:
        raise ValueError("pilot database URL must specify a loopback host")
    if host is not None and not _all_loopback(host, _LOOPBACK_HOSTS):
        raise ValueError("pilot database host must be a loopback address")
    if hostaddr is not None and not _all_loopback(hostaddr, _LOOPBACK_HOSTADDRS):
        raise ValueError("pilot database hostaddr must be a loopback address")
    if params.get("dbname") != PILOT_DATABASE_NAME:
        raise ValueError(f"database name must be the isolated local pilot database {PILOT_DATABASE_NAME}")
    username = params.get("user", "")
    if not username:
        raise ValueError("pilot database URL must include a database role")
    if username not in PILOT_ALLOWED_ROLES:
        raise ValueError("pilot database role is not an allowed local pilot identity")
    if expected_username is not None and username != expected_username:
        raise ValueError(f"pilot database role must be {expected_username}")
    return {
        "host": host or hostaddr or "",
        "database": PILOT_DATABASE_NAME,
        "username": username,
    }


def pilot_database_url_from_env(
    env_var: str = PILOT_DATABASE_ENV_VAR,
    *,
    expected_username: str | None = None,
) -> str:
    url = os.environ.get(env_var, "")
    if not url:
        raise ValueError(f"{env_var} is required for the local pilot database")
    validate_pilot_database_url(url, expected_username=expected_username)
    return url


class PilotPostgresDatabase(PostgresDatabase):
    """Short-lived connections to the isolated local pilot database.

    It is a ``PostgresDatabase`` subclass so accepted ``PostgresAdminStore``
    and ``PostgresAuditSink`` can reuse their tested repository code without
    changing the original ``dsbit_admin_local`` boundary.
    """

    def __init__(
        self,
        database_url: str | None = None,
        *,
        expected_username: str | None = None,
        connect_timeout: int = 5,
    ) -> None:
        if database_url is None:
            database_url = os.environ.get(PILOT_DATABASE_ENV_VAR, "")
        if not database_url:
            raise ValueError(f"{PILOT_DATABASE_ENV_VAR} is required for the local pilot database")
        validate_pilot_database_url(database_url, expected_username=expected_username)
        self._database_url = database_url
        self._connect_timeout = int(connect_timeout)
        self._local = threading.local()
        self._expected_username = expected_username

    @property
    def database_name(self) -> str:
        return PILOT_DATABASE_NAME

    @contextmanager
    def connection(self) -> Iterator[psycopg.Connection]:
        active = getattr(self._local, "conn", None)
        if active is not None and not active.closed:
            yield active
            return
        with psycopg.connect(
            self._database_url,
            connect_timeout=self._connect_timeout,
            row_factory=dict_row,
        ) as conn:
            yield conn

    @contextmanager
    def transaction(self) -> Iterator[psycopg.Connection]:
        active = getattr(self._local, "conn", None)
        if active is not None and not active.closed:
            with active.transaction():
                yield active
            return
        with psycopg.connect(
            self._database_url,
            connect_timeout=self._connect_timeout,
            row_factory=dict_row,
        ) as conn:
            self._local.conn = conn
            try:
                with conn.transaction():
                    yield conn
            finally:
                self._local.conn = None
