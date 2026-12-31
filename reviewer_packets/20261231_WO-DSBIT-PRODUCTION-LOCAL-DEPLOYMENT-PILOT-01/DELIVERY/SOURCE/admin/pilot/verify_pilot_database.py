"""Read-only verification of the local pilot database schema and boundaries (L1)."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
from typing import Any

import psycopg
from psycopg.rows import dict_row

ADMIN_DIR = Path(__file__).resolve().parents[1]
if str(ADMIN_DIR / "src") not in sys.path:
    sys.path.insert(0, str(ADMIN_DIR / "src"))

from dsbit_admin.pilot_db import (  # noqa: E402
    PILOT_ADMIN_ROLE,
    PILOT_BUSINESS_READ_ROLE,
    PILOT_DATABASE_NAME,
    PILOT_PARSER_ROLE,
)

DEFAULT_PILOT_CONNINFO = (
    "host=127.0.0.1 port=5432 dbname=dsbit_production_pilot_local user=postgres"
)
DEFAULT_BASELINE_CONNINFO = (
    "host=127.0.0.1 port=5432 dbname=dsbit_wo03_s1b1_test user=postgres"
)
PBK_REGEX = r"^prd_[0-9A-HJKMNP-TV-Z]{26}$"


def _rows(conn: psycopg.Connection, sql: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    cur = conn.execute(sql, params)
    return [dict(r) for r in cur.fetchall()]


def _schema_snapshot(conn: psycopg.Connection) -> dict[str, Any]:
    return {
        "columns": _rows(
            conn,
            """
            SELECT table_schema, table_name, column_name, data_type, is_nullable,
                   coalesce(column_default, '') AS column_default
            FROM information_schema.columns
            WHERE table_schema = 'dsbit_admin'
            ORDER BY table_name, ordinal_position
            """,
        ),
        "constraints": _rows(
            conn,
            """
            SELECT t.relname AS table_name, c.conname, c.contype,
                   pg_get_constraintdef(c.oid) AS definition
            FROM pg_constraint c
            JOIN pg_class t ON t.oid = c.conrelid
            JOIN pg_namespace n ON n.oid = t.relnamespace
            WHERE n.nspname = 'dsbit_admin'
            ORDER BY t.relname, c.conname
            """,
        ),
        "indexes": _rows(
            conn,
            """
            SELECT tablename, indexname, indexdef
            FROM pg_indexes WHERE schemaname = 'dsbit_admin'
            ORDER BY tablename, indexname
            """,
        ),
        "triggers": _rows(
            conn,
            """
            SELECT c.relname AS table_name, t.tgname,
                   pg_get_triggerdef(t.oid) AS definition
            FROM pg_trigger t
            JOIN pg_class c ON c.oid = t.tgrelid
            JOIN pg_namespace n ON n.oid = c.relnamespace
            WHERE n.nspname = 'dsbit_admin' AND NOT t.tgisinternal
            ORDER BY c.relname, t.tgname
            """,
        ),
        "views": _rows(
            conn,
            """
            SELECT table_name,
                   (SELECT pg_get_viewdef(('dsbit_admin.' || table_name)::regclass, true)) AS definition
            FROM information_schema.views
            WHERE table_schema = 'dsbit_admin'
            ORDER BY table_name
            """,
        ),
    }


def verify(
    *,
    pilot_conninfo: str = DEFAULT_PILOT_CONNINFO,
    baseline_conninfo: str = DEFAULT_BASELINE_CONNINFO,
) -> dict[str, Any]:
    result: dict[str, Any] = {"database": PILOT_DATABASE_NAME, "checks": {}, "failures": []}
    with psycopg.connect(pilot_conninfo, row_factory=dict_row) as conn:
        conn.execute("SET TRANSACTION READ ONLY")
        meta = _rows(
            conn,
            """
            SELECT current_database() AS database, current_setting('server_version') AS server_version,
                   pg_encoding_to_char(encoding) AS encoding, datcollate AS collate, datctype AS ctype,
                   pg_get_userbyid(datdba) AS owner, pg_database_size(datname) AS size_bytes
            FROM pg_database WHERE datname = current_database()
            """,
        )[0]
        result["database_metadata"] = meta
        result["schema_migrations"] = _rows(
            conn,
            "SELECT version, description, applied_by, applied_at FROM dsbit_admin.schema_migrations ORDER BY version",
        )
        tables_views = _rows(
            conn,
            """
            SELECT table_name, table_type
            FROM information_schema.tables
            WHERE table_schema = 'dsbit_admin'
            ORDER BY table_type, table_name
            """,
        )
        result["tables_views"] = tables_views
        result["table_count"] = sum(1 for t in tables_views if t["table_type"] == "BASE TABLE")
        result["view_count"] = sum(1 for t in tables_views if t["table_type"] == "VIEW")

        schema_checks = {
            "products_has_pbk_and_data_version": (
                "SELECT count(*) FROM information_schema.columns "
                "WHERE table_schema='dsbit_admin' AND table_name='products' "
                "AND column_name IN ('product_business_key','data_version')"
            ),
            "pbk_not_null": (
                "SELECT count(*) FROM information_schema.columns "
                "WHERE table_schema='dsbit_admin' AND table_name='products' "
                "AND column_name='product_business_key' AND is_nullable='NO'"
            ),
            "pbk_invalid_rows": (
                f"SELECT count(*) FROM dsbit_admin.products "
                f"WHERE product_business_key IS NULL OR product_business_key !~ '{PBK_REGEX}'"
            ),
            "pbk_duplicate_groups": (
                "SELECT count(*) FROM (SELECT product_business_key FROM dsbit_admin.products "
                "WHERE product_business_key IS NOT NULL GROUP BY product_business_key HAVING count(*) > 1) s"
            ),
            "data_version_invalid_rows": (
                "SELECT count(*) FROM dsbit_admin.products WHERE data_version IS NULL OR data_version < 1"
            ),
            "artifact_columns_present": (
                "SELECT count(*) FROM information_schema.columns "
                "WHERE table_schema='dsbit_admin' AND table_name='document_artifacts' "
                "AND column_name IN ('artifact_id','artifact_type','artifact_status','document_id',"
                "'version_id','parser_run_id','file_size_bytes','media_type','schema_version',"
                "'record_count','created_by','created_at','storage_relpath','file_sha256')"
            ),
            "parser_run_columns_present": (
                "SELECT count(*) FROM information_schema.columns "
                "WHERE table_schema='dsbit_admin' AND table_name='parser_runs' "
                "AND column_name IN ('parser_run_id','version_id','input_source_sha256','run_status',"
                "'qc_status','parser_version','run_dir','started_at','finished_at','created_at')"
            ),
            "version_has_is_archived_and_current_parser": (
                "SELECT count(*) FROM information_schema.columns "
                "WHERE table_schema='dsbit_admin' AND table_name='document_versions' "
                "AND column_name IN ('is_archived','current_parser_run_id')"
            ),
        }
        result["checks"]["schema_counts"] = {
            name: _rows(conn, sql)[0]["count"] for name, sql in schema_checks.items()
        }

        defs = _rows(
            conn,
            """
            SELECT t.relname AS table_name, c.conname, c.contype, pg_get_constraintdef(c.oid) AS definition
            FROM pg_constraint c
            JOIN pg_class t ON t.oid = c.conrelid
            JOIN pg_namespace n ON n.oid = t.relnamespace
            WHERE n.nspname = 'dsbit_admin'
              AND t.relname IN ('products','document_artifacts','parser_runs','document_versions','product_documents')
            ORDER BY t.relname, c.conname
            """,
        )
        result["constraints"] = defs
        joined = "\n".join(d["definition"] for d in defs)
        result["checks"]["artifact_six_type_check"] = all(
            t in joined
            for t in ("SOURCE_PDF", "DERIVED_PDF", "PARSE_JSON", "PARSE_PARQUET", "QC_REPORT", "RUN_MANIFEST")
        )
        result["checks"]["pbk_format_constraint_or_trigger"] = (
            bool([d for d in defs if d["table_name"] == "products" and "product_business_key" in d["definition"]])
            and bool(
                _rows(
                    conn,
                    "SELECT 1 FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid "
                    "JOIN pg_namespace n ON n.oid=c.relnamespace "
                    "WHERE n.nspname='dsbit_admin' AND c.relname='products' AND NOT t.tgisinternal",
                )
            )
        )
        triggers = _rows(
            conn,
            """
            SELECT c.relname AS table_name, t.tgname, pg_get_triggerdef(t.oid) AS definition
            FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid
            JOIN pg_namespace n ON n.oid=c.relnamespace
            WHERE n.nspname='dsbit_admin' AND NOT t.tgisinternal
            ORDER BY c.relname, t.tgname
            """,
        )
        result["triggers"] = triggers
        result["checks"]["products_pbk_triggers_present"] = any(
            t["table_name"] == "products" and "product_business_key" in t["definition"] for t in triggers
        )
        result["checks"]["products_data_version_check"] = any(
            d["table_name"] == "products" and "data_version" in d["definition"] and ">= 1" in d["definition"]
            for d in defs
        )

        # Role boundary (cluster-wide role attributes, read-only catalog).
        roles = _rows(
            conn,
            """
            SELECT rolname, rolsuper, rolcanlogin, rolcreatedb, rolcreaterole, rolinherit
            FROM pg_roles WHERE rolname = ANY(%s) ORDER BY rolname
            """,
            ([PILOT_ADMIN_ROLE, PILOT_PARSER_ROLE, PILOT_BUSINESS_READ_ROLE],),
        )
        result["roles"] = roles
        result["checks"]["pilot_roles_no_superuser_or_createdb"] = all(
            (not r["rolsuper"]) and (not r["rolcreatedb"]) and (not r["rolcreaterole"]) for r in roles
        )
        result["checks"]["business_read_role_can_login"] = any(
            r["rolname"] == PILOT_BUSINESS_READ_ROLE and r["rolcanlogin"] for r in roles
        )
        result["role_grants"] = _rows(
            conn,
            """
            SELECT grantee, table_name, privilege_type
            FROM information_schema.role_table_grants
            WHERE table_schema='dsbit_admin' AND grantee = ANY(%s)
            ORDER BY grantee, table_name, privilege_type
            """,
            ([PILOT_ADMIN_ROLE, PILOT_PARSER_ROLE, PILOT_BUSINESS_READ_ROLE],),
        )
        result["role_column_grants"] = _rows(
            conn,
            """
            SELECT grantee, table_name, column_name, privilege_type
            FROM information_schema.role_column_grants
            WHERE table_schema='dsbit_admin' AND grantee = ANY(%s)
            ORDER BY grantee, table_name, privilege_type, column_name
            """,
            ([PILOT_ADMIN_ROLE, PILOT_PARSER_ROLE, PILOT_BUSINESS_READ_ROLE],),
        )
        # Verify business read has no table-level SELECT that would widen past
        # its explicit column grants.
        result["checks"]["business_read_has_no_table_level_grants"] = not any(
            g["grantee"] == PILOT_BUSINESS_READ_ROLE for g in result["role_grants"]
        )

        # Compare structural snapshot with accepted S1-B1 baseline database.
        pilot_snapshot = _schema_snapshot(conn)
    baseline_available = False
    try:
        with psycopg.connect(baseline_conninfo, row_factory=dict_row) as bconn:
            bconn.execute("SET TRANSACTION READ ONLY")
            baseline_snapshot = _schema_snapshot(bconn)
            baseline_available = True
    except Exception as exc:  # pragma: no cover - environment check
        result["baseline_compare_error"] = type(exc).__name__
    result["baseline_schema_compare"] = {"available": baseline_available}
    if baseline_available:
        diffs: dict[str, dict[str, int]] = {}
        for key in ("columns", "constraints", "indexes", "triggers", "views"):
            a = [json.dumps(x, ensure_ascii=False, sort_keys=True) for x in pilot_snapshot[key]]
            b = [json.dumps(x, ensure_ascii=False, sort_keys=True) for x in baseline_snapshot[key]]
            if a != b:
                diffs[key] = {
                    "pilot_only": len(set(a) - set(b)),
                    "baseline_only": len(set(b) - set(a)),
                }
        result["baseline_schema_compare"].update(
            {
                "baseline_database": "dsbit_wo03_s1b1_test",
                "equal": not diffs,
                "diffs": diffs,
                "pilot_counts": {k: len(v) for k, v in pilot_snapshot.items()},
                "baseline_counts": {k: len(v) for k, v in baseline_snapshot.items()},
            }
        )

    failures: list[str] = result["failures"]
    c = result["checks"]["schema_counts"]
    if c["products_has_pbk_and_data_version"] != 2:
        failures.append("products missing pbk or data_version column")
    if c["pbk_not_null"] != 1:
        failures.append("products.product_business_key is not NOT NULL")
    if c["pbk_invalid_rows"] != 0:
        failures.append("invalid product_business_key rows present")
    if c["pbk_duplicate_groups"] != 0:
        failures.append("duplicate product_business_key groups present")
    if c["data_version_invalid_rows"] != 0:
        failures.append("invalid products.data_version rows present")
    if c["artifact_columns_present"] != 14:
        failures.append("document_artifacts columns incomplete")
    if c["parser_run_columns_present"] != 10:
        failures.append("parser_runs columns incomplete")
    if c["version_has_is_archived_and_current_parser"] != 2:
        failures.append("document_versions is_archived/current_parser_run_id missing")
    if not result["checks"]["artifact_six_type_check"]:
        failures.append("six artifact types not all present in CHECK constraints")
    if not result["checks"]["products_data_version_check"]:
        failures.append("products data_version CHECK (>= 1) missing")
    if not result["checks"]["pilot_roles_no_superuser_or_createdb"]:
        failures.append("one or more pilot roles have superuser/createdb/createrole")
    if not result["checks"]["business_read_has_no_table_level_grants"]:
        failures.append("business_read has table-level grants beyond column whitelist")
    if baseline_available and not result["baseline_schema_compare"]["equal"]:
        failures.append("pilot schema differs from accepted S1-B1 baseline database")
    result["passed"] = not failures
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot-conninfo", default=os.environ.get("DS_PILOT_VERIFY_CONNINFO", DEFAULT_PILOT_CONNINFO))
    parser.add_argument("--baseline-conninfo", default=DEFAULT_BASELINE_CONNINFO)
    parser.add_argument("--output", default="")
    args = parser.parse_args()
    result = verify(pilot_conninfo=args.pilot_conninfo, baseline_conninfo=args.baseline_conninfo)
    text = json.dumps(result, ensure_ascii=False, indent=2, default=str)
    if args.output:
        Path(args.output).write_text(text + "\n", encoding="utf-8")
    print(text)
    if not result["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
