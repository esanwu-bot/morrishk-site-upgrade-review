"""S1-B2 read-only preflight on isolated test DB dsbit_wo03_s1b1_test.

Refuses any other database/user. Performs read-only catalog/data checks only.
"""
from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timezone
from typing import Any

import psycopg
from psycopg.rows import dict_row

EXPECTED_DB = "dsbit_wo03_s1b1_test"
EXPECTED_USER = "dsbit_wo03_s1b1_owner"
DEFAULT_URL = "postgresql://dsbit_wo03_s1b1_owner@127.0.0.1:5432/dsbit_wo03_s1b1_test"
PBK_RE = r"^prd_[0-7][0-9A-HJKMNP-TV-Z]{25}$"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default=os.environ.get("S1B2_ISOLATED_DATABASE_URL", DEFAULT_URL))
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    failed: list[dict[str, Any]] = []
    checks: dict[str, Any] = {}

    def check(name: str, cond: bool, detail: Any = None) -> None:
        checks[name] = {"ok": bool(cond), "detail": detail}
        if not cond:
            failed.append({"name": name, "detail": detail})

    with psycopg.connect(args.url, row_factory=dict_row) as conn:
        ident = conn.execute(
            "SELECT current_database() AS db, current_user AS usr, "
            "coalesce(inet_server_addr()::text,'local') AS server_addr, inet_server_port() AS port, "
            "current_setting('server_version') AS server_version"
        ).fetchone()
        if ident["db"] != EXPECTED_DB or ident["usr"] != EXPECTED_USER:
            raise SystemExit(f"REFUSED target: {ident}")

        col = conn.execute(
            "SELECT column_name, data_type, is_nullable, column_default, "
            "col_description('dsbit_admin.products'::regclass, ordinal_position) AS comment "
            "FROM information_schema.columns "
            "WHERE table_schema='dsbit_admin' AND table_name='products' AND column_name='product_business_key'"
        ).fetchone()
        check("product_business_key exists and is text nullable before 0004B",
              col is not None and col["data_type"] == "text" and col["is_nullable"] == "YES",
              dict(col) if col else None)

        stats = conn.execute(
            f"""
            SELECT count(*)::int AS products,
                   count(*) FILTER (WHERE product_business_key IS NULL)::int AS pbk_null,
                   count(*) FILTER (WHERE product_business_key IS NOT NULL
                                    AND product_business_key !~ '{PBK_RE}')::int AS pbk_invalid,
                   (SELECT count(*)::int FROM (
                       SELECT product_business_key FROM dsbit_admin.products
                       WHERE product_business_key IS NOT NULL
                       GROUP BY product_business_key HAVING count(*) > 1
                   ) d)::int AS pbk_duplicate_groups
            FROM dsbit_admin.products
            """
        ).fetchone()
        check("PBK null count == 0", stats["pbk_null"] == 0, stats)
        check("PBK duplicate groups == 0", stats["pbk_duplicate_groups"] == 0, stats)
        check("PBK invalid format count == 0", stats["pbk_invalid"] == 0, stats)

        pbk_rows = [dict(r) for r in conn.execute(
            "SELECT product_id, product_business_key FROM dsbit_admin.products ORDER BY product_id"
        ).fetchall()]
        legacy_rows = [dict(r) for r in conn.execute(
            "SELECT identity_id, product_id, product_business_key FROM dsbit_admin.product_identities ORDER BY identity_id"
        ).fetchall()]

        trgs = {r["tgname"]: dict(r) for r in conn.execute(
            "SELECT tgname, tgrelid::regclass::text AS table_name, tgenabled, pg_get_triggerdef(oid) AS def "
            "FROM pg_trigger WHERE NOT tgisinternal AND tgrelid::regclass::text LIKE 'dsbit_admin.%' ORDER BY tgname"
        ).fetchall()}
        for tname in ("products_pbk_immutable_trg", "products_pbk_required_on_insert_trg"):
            t = trgs.get(tname)
            check(f"trigger {tname} exists and enabled", t is not None and t["tgenabled"] == "O", t)

        cons = {r["conname"]: dict(r) for r in conn.execute(
            "SELECT conname, contype, conrelid::regclass::text AS table_name, convalidated, "
            "pg_get_constraintdef(oid) AS def FROM pg_constraint "
            "WHERE connamespace='dsbit_admin'::regnamespace ORDER BY conname"
        ).fetchall()}
        for cname, needle in (
            ("products_pbk_format_chk", "product_business_key"),
            ("products_data_version_positive_chk", "data_version >= 1"),
            ("documents_current_version_fk", "ON DELETE RESTRICT"),
        ):
            c = cons.get(cname)
            check(f"constraint {cname} exists and validated",
                  c is not None and c["convalidated"] is True and needle.lower() in c["def"].lower(), c)

        idx = {r["indexname"]: dict(r) for r in conn.execute(
            "SELECT indexname, tablename, indexdef FROM pg_indexes WHERE schemaname='dsbit_admin' ORDER BY indexname"
        ).fetchall()}
        bi = idx.get("products_product_business_key_uq")
        check("PBK partial unique index exists",
              bi is not None and "UNIQUE" in bi["indexdef"] and "product_business_key IS NOT NULL" in bi["indexdef"], bi)

        dv_col = conn.execute(
            "SELECT data_type, is_nullable, column_default FROM information_schema.columns "
            "WHERE table_schema='dsbit_admin' AND table_name='products' AND column_name='data_version'"
        ).fetchone()
        check("products.data_version bigint NOT NULL default 1",
              dv_col is not None and dv_col["data_type"] == "bigint"
              and dv_col["is_nullable"] == "NO" and "1" in str(dv_col["column_default"]), dict(dv_col) if dv_col else None)

        arch_col = conn.execute(
            "SELECT data_type, is_nullable, column_default FROM information_schema.columns "
            "WHERE table_schema='dsbit_admin' AND table_name='document_versions' AND column_name='is_archived'"
        ).fetchone()
        check("document_versions.is_archived boolean NOT NULL default false",
              arch_col is not None and arch_col["data_type"] == "boolean" and arch_col["is_nullable"] == "NO"
              and "false" in str(arch_col["column_default"]).lower(), dict(arch_col) if arch_col else None)

        unlink_cols = [dict(r) for r in conn.execute(
            "SELECT column_name, is_nullable FROM information_schema.columns "
            "WHERE table_schema='dsbit_admin' AND table_name='product_documents' "
            "AND column_name IN ('unlinked_at','unlinked_by','unlink_reason') ORDER BY column_name"
        ).fetchall()]
        check("soft-unlink columns exist nullable",
              len(unlink_cols) == 3 and all(r["is_nullable"] == "YES" for r in unlink_cols), unlink_cols)

        data_checks = conn.execute(
            """
            SELECT (SELECT count(*)::int FROM dsbit_admin.document_versions WHERE version_state='ARCHIVED') AS archived_rows,
                   (SELECT count(*)::int FROM (
                       SELECT product_id FROM dsbit_admin.product_documents
                       WHERE relation_role='PRIMARY' AND unlinked_at IS NULL
                       GROUP BY product_id HAVING count(*) > 1
                   ) x) AS multiple_active_primary,
                   (SELECT count(*)::int FROM (
                       SELECT product_id, document_id, relation_role FROM dsbit_admin.product_documents
                       WHERE unlinked_at IS NULL
                       GROUP BY product_id, document_id, relation_role HAVING count(*) > 1
                   ) y) AS duplicate_active_links
            """
        ).fetchone()
        check("no ARCHIVED version_state rows remain", data_checks["archived_rows"] == 0, data_checks)
        check("no multiple active PRIMARY links", data_checks["multiple_active_primary"] == 0, data_checks)
        check("no duplicate active links", data_checks["duplicate_active_links"] == 0, data_checks)

        cur_fk = cons.get("documents_current_version_fk")
        check("documents_current_version_fk RESTRICT exists", cur_fk is not None and "RESTRICT" in cur_fk["def"].upper(), cur_fk)

        ptr_conflicts = conn.execute(
            """
            SELECT count(*)::int AS n FROM dsbit_admin.documents d
            LEFT JOIN dsbit_admin.document_versions v
              ON v.document_id=d.document_id AND v.version_id=d.current_version_id
            WHERE d.current_version_id IS NOT NULL
              AND (v.version_id IS NULL OR v.version_state <> 'VALID' OR v.is_archived = true)
            """
        ).fetchone()["n"]
        check("current_version_id pointer conflicts == 0", ptr_conflicts == 0, {"count": ptr_conflicts})

        ledger_count = conn.execute("SELECT count(*)::int AS n FROM dsbit_admin.schema_migrations").fetchone()["n"]
        check("schema_migrations remains 0 rows and untouched before 0004B", ledger_count == 0, {"count": ledger_count})

        roles = [r["rolname"] for r in conn.execute(
            "SELECT rolname FROM pg_roles WHERE rolname IN ('dsbit_wo03_s1b1_owner','dsbit_business_read') ORDER BY rolname"
        ).fetchall()]
        check("dsbit_business_read not created", roles == ["dsbit_wo03_s1b1_owner"], roles)

        fixture_counts = conn.execute(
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

        report = {
            "phase": "s1b2_preflight_before_0004B",
            "recorded_at": datetime.now(timezone.utc).isoformat(),
            "target_database": ident["db"],
            "current_user": ident["usr"],
            "server_addr": ident["server_addr"],
            "server_port": ident["port"],
            "server_version": ident["server_version"],
            "ok": len(failed) == 0,
            "checks": checks,
            "failed_checks": failed,
            "stats": stats,
            "fixture_counts": fixture_counts,
            "pbk_before": pbk_rows,
            "legacy_identity_pbk_before": legacy_rows,
        }
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2, sort_keys=True, default=str)
    print(json.dumps({k: report[k] for k in ("target_database", "current_user", "ok", "stats", "fixture_counts", "failed_checks")}, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if report["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
