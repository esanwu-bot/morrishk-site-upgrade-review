"""S1-LR-C read-only post-registration verification of schema_migrations."""
from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timezone
from typing import Any

import psycopg
from psycopg.rows import dict_row

TARGET_DB = "dsbit_wo03_s1b1_test"
TARGET_USER = "dsbit_wo03_s1b1_owner"
DEFAULT_URL = "postgresql://dsbit_wo03_s1b1_owner@127.0.0.1:5432/dsbit_wo03_s1b1_test"
EXPECTED = [
    ("0004A_s1_pbk_expand", "S1 PBK expand migration"),
    ("0005_s1_version_link_foundation", "S1 version and link foundation migration"),
    ("0004B_s1_pbk_enforce", "S1 PBK NOT NULL enforcement migration"),
]
EXPECTED_DESC = dict(EXPECTED)
EXPECTED_VERSIONS = [v for v, _ in EXPECTED]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default=os.environ.get("S1LR_LEDGER_DATABASE_URL", DEFAULT_URL))
    ap.add_argument("--tx-result", required=True)
    ap.add_argument("--before-json", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    with open(args.tx_result, encoding="utf-8") as fh:
        tx = json.load(fh)
    with open(args.before_json, encoding="utf-8") as fh:
        before = json.load(fh)

    checks: list[dict[str, Any]] = []
    failed: list[dict[str, Any]] = []

    def check(name: str, cond: bool, detail: Any = None) -> None:
        item = {"name": name, "ok": bool(cond), "detail": detail}
        checks.append(item)
        if not cond:
            failed.append(item)

    with psycopg.connect(args.url, autocommit=True, row_factory=dict_row) as conn:
        ident = conn.execute(
            "SELECT current_database() AS db, current_user AS usr, current_setting('server_version') AS server_version"
        ).fetchone()
        check("target database is dsbit_wo03_s1b1_test", ident["db"] == TARGET_DB, ident["db"])
        check("execution role is dsbit_wo03_s1b1_owner", ident["usr"] == TARGET_USER, ident["usr"])
        check("transaction result JSON reports COMMITTED", tx.get("status") == "COMMITTED" and tx.get("ok") is True,
              {"status": tx.get("status"), "ok": tx.get("ok")})
        check("pre-registration schema_migrations count was 0",
              before.get("schema_migrations", {}).get("row_count") == 0)
        if before.get("schema_migrations", {}).get("row_count") != 0:
            failed[-1]["detail"] = before.get("schema_migrations", {}).get("row_count")

        cols = [dict(r) for r in conn.execute(
            "SELECT column_name, data_type, is_nullable, column_default, ordinal_position "
            "FROM information_schema.columns WHERE table_schema='dsbit_admin' "
            "AND table_name='schema_migrations' ORDER BY ordinal_position"
        ).fetchall()]
        check("schema_migrations table still has the expected four columns",
              [c["column_name"] for c in cols] == ["version", "description", "applied_at", "applied_by"],
              cols)

        rows = [dict(r) for r in conn.execute(
            "SELECT version, description, applied_at::text AS applied_at, applied_by "
            "FROM dsbit_admin.schema_migrations ORDER BY version"
        ).fetchall()]
        versions = [r["version"] for r in rows]
        check("schema_migrations total row count is 3", len(rows) == 3, len(rows))
        check("exactly the three authorized versions exist", set(versions) == set(EXPECTED_VERSIONS), versions)
        check("no duplicate versions", len(versions) == len(set(versions)), versions)
        check("descriptions match expected values",
              all(EXPECTED_DESC.get(r["version"]) == r["description"] for r in rows),
              {r["version"]: r["description"] for r in rows})
        check("applied_by is dsbit_wo03_s1b1_owner for all rows",
              all(r["applied_by"] == TARGET_USER for r in rows),
              {r["version"]: r["applied_by"] for r in rows})
        check("no non-target version rows exist",
              all(r["version"] in EXPECTED_VERSIONS for r in rows), versions)
        check("all rows share one actual registration timestamp",
              len({r["applied_at"] for r in rows}) == 1,
              {r["version"]: r["applied_at"] for r in rows})
        tx_now = tx.get("tx_now")
        check("applied_at equals transaction now() timestamp from COMMIT log",
              all(r["applied_at"] == tx_now for r in rows),
              {"tx_now": tx_now, "applied_at": {r["version"]: r["applied_at"] for r in rows}})

        pbks = [dict(r) for r in conn.execute(
            "SELECT product_id, product_business_key FROM dsbit_admin.products ORDER BY product_id"
        ).fetchall()]
        counts = conn.execute(
            """
            SELECT (SELECT count(*)::int FROM dsbit_admin.products) AS products,
                   (SELECT count(*)::int FROM dsbit_admin.product_identities) AS product_identities,
                   (SELECT count(*)::int FROM dsbit_admin.documents) AS documents,
                   (SELECT count(*)::int FROM dsbit_admin.document_versions) AS document_versions,
                   (SELECT count(*)::int FROM dsbit_admin.product_documents) AS product_documents,
                   (SELECT count(*)::int FROM dsbit_admin.audit_events) AS audit_events,
                   (SELECT count(*)::int FROM dsbit_admin.schema_migrations) AS schema_migrations
            """
        ).fetchone()
        check("business table row counts unchanged from accepted state",
              counts == {"products": 3, "product_identities": 2, "documents": 5,
                         "document_versions": 7, "product_documents": 3,
                         "audit_events": 8, "schema_migrations": 3}, counts)
        roles = [r["rolname"] for r in conn.execute(
            "SELECT rolname FROM pg_roles WHERE rolname IN ('dsbit_wo03_s1b1_owner','dsbit_business_read') ORDER BY rolname"
        ).fetchall()]
        check("dsbit_business_read role still absent", roles == ["dsbit_wo03_s1b1_owner"], roles)

    report = {
        "phase": "S1-LR-C",
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "target_database": TARGET_DB,
        "current_user": TARGET_USER,
        "ok": len(failed) == 0,
        "checks": checks,
        "failed_checks": failed,
        "schema_migrations": {
            "columns": cols,
            "row_count": len(rows),
            "rows": rows,
            "delta_from_before": len(rows) - before.get("schema_migrations", {}).get("row_count", -1),
            "tx_now": tx_now,
        },
        "database_state_after": {
            "counts": counts,
            "product_pbks": pbks,
            "roles_checked": roles,
        },
    }
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2, sort_keys=True, default=str)
    print(json.dumps({
        "ok": report["ok"],
        "checks": len(checks),
        "failed": len(failed),
        "rows": rows,
        "counts": counts,
    }, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if report["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
