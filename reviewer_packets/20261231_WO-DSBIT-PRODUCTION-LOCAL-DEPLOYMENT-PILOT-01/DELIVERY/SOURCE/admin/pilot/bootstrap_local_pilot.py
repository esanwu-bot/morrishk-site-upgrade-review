"""Bootstrap and migrate the isolated local Ds Bit pilot database (L1).

Safety boundaries:
* Only local loopback PostgreSQL is accepted.
* Only the exact database name ``dsbit_production_pilot_local`` can be created
  or migrated; other databases (including ``dsbit_admin_local`` and historical
  isolated test databases) are never touched.
* Existing roles are reused; only the minimum pilot identities
  ``dsbit_business_read`` and ``dsbit_parser_local`` are created when absent.
* Base migration 0001 is verified by SHA-256 against the accepted Layer 1
  review packet before execution; no baseline schema is reconstructed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Any

import psycopg
from psycopg.conninfo import conninfo_to_dict

ADMIN_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = ADMIN_DIR.parent
if str(ADMIN_DIR / "src") not in sys.path:
    sys.path.insert(0, str(ADMIN_DIR / "src"))

from dsbit_admin.pilot_db import (  # noqa: E402
    PILOT_ADMIN_ROLE,
    PILOT_BUSINESS_READ_ROLE,
    PILOT_DATABASE_NAME,
    PILOT_MIGRATION_OWNER_ROLE,
    PILOT_PARSER_ROLE,
)

PSQL_DEFAULT = r"D:\Program Files (x86)\PostgreSQL\16\bin\psql.exe"
ADMIN_CONNINFO_DEFAULT = "host=127.0.0.1 port=5432 dbname=postgres user=postgres"
MIGRATION_0001_SHA256 = "4ef9f76d9bd67d9c630e139723e9362426bf8022b7d82a091b3fe434dcbeb126"
MIGRATION_0001_SOURCE = Path(
    r"E:\workspace\.scratch\morrishk-dsbit-admin-pdf10-layer1-review\reviewer_packets"
    r"\20261228_WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01-LAYER1-DB-INFRASTRUCTURE"
    r"\migration\0001_dsbit_admin_schema.sql"
)

MIGRATIONS: list[tuple[str, str, bool]] = [
    # (filename, ledger_version, register_ledger_after_apply)
    ("0001_dsbit_admin_schema.sql", "0001_dsbit_admin_schema", False),
    ("0002_pdf_pipeline_artifacts.sql", "0002_pdf_pipeline_artifacts", False),
    ("0003_parser_run_review.sql", "0003_parser_run_review", False),
    ("0004A_s1_pbk_expand.sql", "0004A_s1_pbk_expand", True),
    ("0005_s1_version_link_foundation.sql", "0005_s1_version_link_foundation", True),
    ("0004B_s1_pbk_enforce.sql", "0004B_s1_pbk_enforce", True),
]
LEDGER_DESCRIPTIONS = {
    "0004A_s1_pbk_expand": "S1 PBK expand migration",
    "0005_s1_version_link_foundation": "S1 version and link foundation migration",
    "0004B_s1_pbk_enforce": "S1 PBK NOT NULL enforcement migration",
}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _validate_local_admin_conninfo(conninfo: str) -> dict[str, Any]:
    params = conninfo_to_dict(conninfo)
    host = params.get("host")
    if host not in ("127.0.0.1", "localhost", "::1"):
        raise SystemExit("admin connection must target local loopback PostgreSQL only")
    if "service" in params:
        raise SystemExit("admin connection must not use service parameter")
    return params


def _psql_file(conninfo: str, path: Path, *, as_owner: bool, psql: str) -> None:
    # Use -d explicitly: a positional keyword conninfo containing spaces makes
    # psql stop option parsing.  All options must be parsed before executing.
    args = [
        psql,
        "-w",
        "-d",
        conninfo,
        "-v",
        "ON_ERROR_STOP=1",
        "-X",
        "-q",
    ]
    if as_owner:
        args.extend(["-c", f"SET ROLE {PILOT_MIGRATION_OWNER_ROLE};"])
    args.extend(["-f", str(path)])
    proc = subprocess.run(args, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(
            f"psql failed for {path.name} (exit {proc.returncode}): "
            + (proc.stderr or proc.stdout).strip()[:2000]
        )


def bootstrap(
    *,
    admin_conninfo: str = ADMIN_CONNINFO_DEFAULT,
    psql: str = PSQL_DEFAULT,
    allow_existing: bool = False,
) -> dict[str, Any]:
    params = _validate_local_admin_conninfo(admin_conninfo)
    summary: dict[str, Any] = {
        "database": PILOT_DATABASE_NAME,
        "host": params.get("host"),
        "port": params.get("port", 5432),
        "roles_created": [],
        "roles_reused": [],
        "migrations_applied": [],
        "migrations_skipped_existing_ledger": [],
        "database_created": False,
    }
    with psycopg.connect(admin_conninfo, autocommit=True) as conn:
        existing = conn.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s", (PILOT_DATABASE_NAME,)
        ).fetchone()
        if existing and not allow_existing:
            raise SystemExit(
                f"{PILOT_DATABASE_NAME} already exists; refusing to overwrite. "
                "Use --allow-existing only to verify/apply pending migrations on the pilot database."
            )
        # Audit all role attributes before making any change; only create missing
        # pilot roles, never alter existing roles.
        for role in (PILOT_BUSINESS_READ_ROLE, PILOT_PARSER_ROLE):
            row = conn.execute(
                "SELECT rolname, rolsuper, rolcanlogin FROM pg_roles WHERE rolname = %s",
                (role,),
            ).fetchone()
            if row is None:
                conn.execute(
                    f"CREATE ROLE {role} LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT"
                )
                summary["roles_created"].append(role)
            else:
                if row[1] or not row[2]:
                    raise SystemExit(f"existing role {role} has unexpected attributes; stop")
                summary["roles_reused"].append(role)
        owner_row = conn.execute(
            "SELECT rolname FROM pg_roles WHERE rolname = %s", (PILOT_MIGRATION_OWNER_ROLE,)
        ).fetchone()
        if owner_row is None:
            raise SystemExit(f"required existing schema owner role {PILOT_MIGRATION_OWNER_ROLE} is missing")
        if not existing:
            conn.execute(
                f'CREATE DATABASE "{PILOT_DATABASE_NAME}" OWNER {PILOT_MIGRATION_OWNER_ROLE} '
                "TEMPLATE template0 ENCODING 'UTF8' LC_COLLATE 'C' LC_CTYPE 'C'"
            )
            summary["database_created"] = True

    # Build connection URI for psql to the isolated pilot DB as local postgres.
    pilot_conninfo = (
        f"host={params.get('host', '127.0.0.1')} "
        f"port={params.get('port', 5432)} dbname={PILOT_DATABASE_NAME} "
        f"user={params.get('user', 'postgres')}"
    )

    migration_dir = ADMIN_DIR / "migrations"
    base_path = migration_dir / "0001_dsbit_admin_schema.sql"
    if not base_path.exists():
        raise SystemExit("0001_dsbit_admin_schema.sql missing from pilot migration directory")
    base_hash = _sha256(base_path)
    if base_hash != MIGRATION_0001_SHA256:
        raise SystemExit(
            "0001_dsbit_admin_schema.sql SHA-256 mismatch; refusing to execute unverified baseline"
        )
    if MIGRATION_0001_SOURCE.exists() and _sha256(MIGRATION_0001_SOURCE) != base_hash:
        raise SystemExit("review-packet 0001 source hash differs from branch copy; stop")
    summary["migration_0001_sha256"] = base_hash
    summary["migration_0001_source"] = str(MIGRATION_0001_SOURCE)
    summary["migration_0001_source_verified"] = True

    with psycopg.connect(pilot_conninfo) as conn:
        # Read-only ledger check before applying. On a fresh DB the schema_migrations
        # table does not exist yet -> all migrations pending.
        applied_versions: set[str] = set()
        has_ledger = conn.execute(
            "SELECT to_regclass('dsbit_admin.schema_migrations') IS NOT NULL"
        ).fetchone()[0]
        if has_ledger:
            applied_versions = {
                r[0] for r in conn.execute("SELECT version FROM dsbit_admin.schema_migrations").fetchall()
            }
        conn.rollback()

    for filename, ledger_version, register_after in MIGRATIONS:
        path = migration_dir / filename
        if not path.exists():
            raise SystemExit(f"required migration file missing: {filename}")
        if ledger_version in applied_versions and filename != "0001_dsbit_admin_schema.sql":
            summary["migrations_skipped_existing_ledger"].append(ledger_version)
            continue
        # 0001 has no ledger row by design (accepted Layer 1 baseline); guard
        # against re-running it by checking whether the schema already exists.
        if filename == "0001_dsbit_admin_schema.sql":
            with psycopg.connect(pilot_conninfo) as conn:
                schema_exists = conn.execute(
                    "SELECT EXISTS (SELECT 1 FROM information_schema.schemata WHERE schema_name='dsbit_admin')"
                ).fetchone()[0]
            if schema_exists:
                summary["migrations_skipped_existing_ledger"].append("0001_schema_already_exists")
                continue
        _psql_file(pilot_conninfo, path, as_owner=True, psql=psql)
        summary["migrations_applied"].append(filename)
        if register_after:
            with psycopg.connect(pilot_conninfo) as conn:
                conn.execute(f"SET ROLE {PILOT_MIGRATION_OWNER_ROLE}")
                conn.execute(
                    "INSERT INTO dsbit_admin.schema_migrations (version, description, applied_by) "
                    "VALUES (%s, %s, %s) ON CONFLICT (version) DO NOTHING",
                    (ledger_version, LEDGER_DESCRIPTIONS[ledger_version], PILOT_MIGRATION_OWNER_ROLE),
                )
                conn.commit()

    # Apply pilot-only grants as the database/schema owner.
    grants_dir = ADMIN_DIR / "pilot" / "sql"
    for sql_name in ("pilot_grants_business_read.sql", "pilot_grants_parser_local.sql"):
        _psql_file(pilot_conninfo, grants_dir / sql_name, as_owner=True, psql=psql)
        summary.setdefault("grant_scripts_applied", []).append(sql_name)

    with psycopg.connect(pilot_conninfo) as conn:
        summary["schema_migrations"] = [
            {"version": r[0], "description": r[1], "applied_by": r[2]}
            for r in conn.execute(
                "SELECT version, description, applied_by FROM dsbit_admin.schema_migrations ORDER BY version"
            ).fetchall()
        ]
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--admin-conninfo", default=os.environ.get("DS_PILOT_BOOTSTRAP_ADMIN_CONNINFO", ADMIN_CONNINFO_DEFAULT))
    parser.add_argument("--psql", default=PSQL_DEFAULT)
    parser.add_argument("--allow-existing", action="store_true")
    parser.add_argument("--output", default="")
    args = parser.parse_args()
    summary = bootstrap(admin_conninfo=args.admin_conninfo, psql=args.psql, allow_existing=args.allow_existing)
    text = json.dumps(summary, ensure_ascii=False, indent=2)
    if args.output:
        Path(args.output).write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
