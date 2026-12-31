"""S1-LR-B restricted ledger registration transaction.

Inserts exactly three pre-authorized rows into dsbit_admin.schema_migrations in
one PostgreSQL transaction. On any assertion or write failure the transaction
is rolled back and the process exits non-zero. Never retries.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from typing import Any
from zoneinfo import ZoneInfo

import psycopg
from psycopg.rows import dict_row

TARGET_DB = "dsbit_wo03_s1b1_test"
TARGET_USER = "dsbit_wo03_s1b1_owner"
DEFAULT_URL = "postgresql://dsbit_wo03_s1b1_owner@127.0.0.1:5432/dsbit_wo03_s1b1_test"
EXPECTED_ROWS = [
    ("0004A_s1_pbk_expand", "S1 PBK expand migration"),
    ("0005_s1_version_link_foundation", "S1 version and link foundation migration"),
    ("0004B_s1_pbk_enforce", "S1 PBK NOT NULL enforcement migration"),
]
EXPECTED_DESCRIPTIONS = dict(EXPECTED_ROWS)
EXPECTED_VERSIONS = [v for v, _ in EXPECTED_ROWS]
EXPECTED_COLUMNS = [
    ("version", "text", "NO", None),
    ("description", "text", "NO", None),
    ("applied_at", "timestamp with time zone", "NO", "now()"),
    ("applied_by", "text", "NO", "CURRENT_USER"),
]


def ts() -> str:
    local = datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="milliseconds")
    utc = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
    return f"{local} / UTC {utc}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default=os.environ.get("S1LR_LEDGER_DATABASE_URL", DEFAULT_URL))
    ap.add_argument("--log", required=True)
    ap.add_argument("--result-json", required=True)
    args = ap.parse_args()

    log_lines: list[str] = []

    def log(message: str) -> None:
        log_lines.append(f"[{ts()}] {message}")

    def flush_log() -> None:
        with open(args.log, "w", encoding="utf-8") as fh:
            fh.write("\n".join(log_lines) + "\n")

    def require(condition: bool, message: str) -> None:
        if not condition:
            raise RuntimeError(f"ASSERTION_FAILED: {message}")
        log(f"ASSERT_OK: {message}")

    conn = None
    tx_active = False
    result: dict[str, Any] = {
        "phase": "S1-LR-B",
        "ok": False,
        "status": "NOT_STARTED",
        "target_database": TARGET_DB,
        "expected_user": TARGET_USER,
    }
    inserted_rows: list[dict[str, Any]] = []
    precommit_rows: list[dict[str, Any]] = []

    try:
        conn = psycopg.connect(args.url, autocommit=True, row_factory=dict_row)
        ident = conn.execute(
            "SELECT current_database() AS db, current_user AS usr, "
            "coalesce(inet_server_addr()::text,'local') AS server_addr, "
            "inet_server_port() AS port, current_setting('server_version') AS server_version"
        ).fetchone()
        log(
            "CONNECT "
            f"database={ident['db']} user={ident['usr']} server={ident['server_addr']}:{ident['port']} "
            f"server_version={ident['server_version']}"
        )
        require(ident["db"] == TARGET_DB, f"current_database() == {TARGET_DB}")
        require(ident["usr"] == TARGET_USER, f"current_user == {TARGET_USER}")

        log("SQL: BEGIN")
        conn.execute("BEGIN")
        tx_active = True
        conn.execute("SET LOCAL lock_timeout = '5s'")
        conn.execute("SET LOCAL statement_timeout = '15s'")
        conn.execute("SET LOCAL idle_in_transaction_session_timeout = '30s'")
        log("SQL: SET LOCAL lock_timeout='5s'; SET LOCAL statement_timeout='15s'; SET LOCAL idle_in_transaction_session_timeout='30s'")

        log("SQL: LOCK TABLE dsbit_admin.schema_migrations IN ACCESS EXCLUSIVE MODE")
        conn.execute("LOCK TABLE dsbit_admin.schema_migrations IN ACCESS EXCLUSIVE MODE")

        tx_ident = conn.execute(
            "SELECT current_database() AS db, current_user AS usr FROM (SELECT 1) s"
        ).fetchone()
        log(f"IN_TX_IDENTITY database={tx_ident['db']} user={tx_ident['usr']}")
        require(tx_ident["db"] == TARGET_DB, "in-transaction current_database() == target")
        require(tx_ident["usr"] == TARGET_USER, "in-transaction current_user == target")

        cols = [dict(r) for r in conn.execute(
            "SELECT column_name, data_type, is_nullable, column_default, ordinal_position "
            "FROM information_schema.columns WHERE table_schema='dsbit_admin' "
            "AND table_name='schema_migrations' ORDER BY ordinal_position"
        ).fetchall()]
        col_ok = len(cols) == len(EXPECTED_COLUMNS)
        if col_ok:
            for got, exp in zip(cols, EXPECTED_COLUMNS):
                gname, gtype, gnull, gdefault = got["column_name"], got["data_type"], got["is_nullable"], got["column_default"]
                ename, etype, enull, edefault = exp
                if gname != ename or gtype != etype or gnull != enull:
                    col_ok = False
                if edefault is None:
                    if gdefault is not None:
                        col_ok = False
                elif edefault.lower() not in str(gdefault).lower():
                    col_ok = False
        log(f"IN_TX_SCHEMA_MIGRATIONS_COLUMNS={json.dumps(cols, ensure_ascii=False, default=str)}")
        require(col_ok, "schema_migrations table structure matches expected four columns")

        count_before = conn.execute(
            "SELECT count(*)::int AS n FROM dsbit_admin.schema_migrations"
        ).fetchone()["n"]
        log(f"IN_TX_ROW_COUNT_BEFORE={count_before}")
        require(count_before == 0, "schema_migrations row count is 0 before insert")

        existing = [r["version"] for r in conn.execute(
            "SELECT version FROM dsbit_admin.schema_migrations WHERE version = ANY(%s) ORDER BY version",
            (EXPECTED_VERSIONS,),
        ).fetchall()]
        log(f"IN_TX_TARGET_VERSIONS_EXISTING={json.dumps(existing, ensure_ascii=False)}")
        require(len(existing) == 0, "none of the three target versions exists before insert")

        tx_times = conn.execute(
            "SELECT now()::text AS tx_now, clock_timestamp()::text AS clock_now, current_user AS usr"
        ).fetchone()
        log(f"IN_TX_TIMESTAMPS tx_now={tx_times['tx_now']} clock_now={tx_times['clock_now']} user={tx_times['usr']}")

        placeholders = ", ".join(["(%s, %s, now(), CURRENT_USER)"] * len(EXPECTED_ROWS))
        params: list[str] = []
        for version, description in EXPECTED_ROWS:
            params.extend([version, description])
        insert_sql = (
            "INSERT INTO dsbit_admin.schema_migrations (version, description, applied_at, applied_by) "
            f"VALUES {placeholders} "
            "RETURNING version, description, applied_at::text AS applied_at, applied_by"
        )
        log(
            "SQL: INSERT INTO dsbit_admin.schema_migrations (version, description, applied_at, applied_by) "
            f"VALUES {placeholders} RETURNING version, description, applied_at, applied_by"
        )
        log(f"PARAMS={json.dumps(EXPECTED_ROWS, ensure_ascii=False)}")
        inserted_rows = [dict(r) for r in conn.execute(insert_sql, params).fetchall()]
        log(f"INSERT_RETURNING={json.dumps(inserted_rows, ensure_ascii=False, default=str)}")
        require(len(inserted_rows) == 3, "INSERT affected/returned exactly three rows")

        precommit_rows = [dict(r) for r in conn.execute(
            "SELECT version, description, applied_at::text AS applied_at, applied_by "
            "FROM dsbit_admin.schema_migrations ORDER BY version"
        ).fetchall()]
        log(f"PRECOMMIT_ROWS={json.dumps(precommit_rows, ensure_ascii=False, default=str)}")
        version_list = [r["version"] for r in precommit_rows]
        require(len(precommit_rows) == 3, "pre-commit total row count is 3")
        require(len(set(version_list)) == 3, "pre-commit no duplicate version")
        require(set(version_list) == set(EXPECTED_VERSIONS), "pre-commit version set equals authorized three versions")
        require(
            all(EXPECTED_DESCRIPTIONS.get(r["version"]) == r["description"] for r in precommit_rows),
            "pre-commit descriptions match authorized values",
        )
        require(
            all(r["applied_by"] == TARGET_USER for r in precommit_rows),
            "pre-commit applied_by equals dsbit_wo03_s1b1_owner",
        )
        tstats = conn.execute(
            "SELECT count(DISTINCT applied_at)::int AS distinct_at, "
            "bool_and(applied_at >= %s::timestamptz AND applied_at <= clock_timestamp()) AS within_tx "
            "FROM dsbit_admin.schema_migrations",
            (tx_times["tx_now"],),
        ).fetchone()
        log(f"PRECOMMIT_TIMESTAMP_CHECK={json.dumps(tstats, ensure_ascii=False, default=str)}")
        require(tstats["distinct_at"] == 1, "pre-commit applied_at is single actual transaction registration timestamp")
        require(bool(tstats["within_tx"]), "pre-commit applied_at within transaction window (not backdated)")

        extra = conn.execute(
            "SELECT count(*)::int AS n FROM dsbit_admin.schema_migrations WHERE version <> ALL(%s)",
            (EXPECTED_VERSIONS,),
        ).fetchone()["n"]
        log(f"PRECOMMIT_EXTRA_NON_TARGET_ROWS={extra}")
        require(extra == 0, "pre-commit no non-target rows inserted")

        log("SQL: COMMIT")
        conn.execute("COMMIT")
        tx_active = False
        log("COMMIT_OK")

        post_count = conn.execute(
            "SELECT count(*)::int AS n FROM dsbit_admin.schema_migrations"
        ).fetchone()["n"]
        log(f"POST_COMMIT_ROW_COUNT={post_count}")
        require(post_count == 3, "post-commit row count is 3")

        result.update({
            "ok": True,
            "status": "COMMITTED",
            "committed_at": ts(),
            "tx_now": tx_times["tx_now"],
            "rows_inserted": inserted_rows,
            "rows_precommit": precommit_rows,
            "post_commit_row_count": post_count,
        })
        log("RESULT: COMMITTED; exactly three ledger rows inserted in one transaction")
    except Exception as exc:  # noqa: BLE001
        log(f"ERROR: {type(exc).__name__}: {exc}")
        if tx_active and conn is not None:
            try:
                conn.execute("ROLLBACK")
                tx_active = False
                log("SQL: ROLLBACK")
                log("ROLLBACK_OK")
            except Exception as rb_exc:  # noqa: BLE001
                log(f"ROLLBACK_ERROR: {type(rb_exc).__name__}: {rb_exc}")
        result.update({
            "ok": False,
            "status": "FAILED_ROLLED_BACK" if not tx_active else "FAILED_ROLLBACK_UNCERTAIN",
            "error": f"{type(exc).__name__}: {exc}",
        })
        log("RESULT: FAILED_STOPPED; transaction rolled back if active; no retry attempted")
        flush_log()
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass
        with open(args.result_json, "w", encoding="utf-8") as fh:
            json.dump(result, fh, ensure_ascii=False, indent=2, sort_keys=True, default=str)
        return 2
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass

    flush_log()
    with open(args.result_json, "w", encoding="utf-8") as fh:
        json.dump(result, fh, ensure_ascii=False, indent=2, sort_keys=True, default=str)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
