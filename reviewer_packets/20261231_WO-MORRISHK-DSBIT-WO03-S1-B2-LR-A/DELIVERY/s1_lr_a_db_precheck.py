"""S1-LR-A read-only database precheck for WO-MORRISHK-DSBIT-WO03-S1-B2-LEDGER-REGISTRATION-01.

Refuses any database/user other than dsbit_wo03_s1b1_test / dsbit_wo03_s1b1_owner.
Performs only SELECT/catalog reads. Never writes.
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
TARGET_VERSIONS = (
    "0004A_s1_pbk_expand",
    "0005_s1_version_link_foundation",
    "0004B_s1_pbk_enforce",
)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default=os.environ.get("S1LR_ISOLATED_DATABASE_URL", DEFAULT_URL))
    ap.add_argument("--before-out", required=True)
    ap.add_argument("--schema-out", required=True)
    args = ap.parse_args()

    failed_migrations: list[dict[str, Any]] = []
    mig_checks: dict[str, Any] = {}
    failed_schema: list[dict[str, Any]] = []
    schema_checks: dict[str, Any] = {}

    def mig_check(name: str, cond: bool, detail: Any = None) -> None:
        mig_checks[name] = {"ok": bool(cond), "detail": detail}
        if not cond:
            failed_migrations.append({"name": name, "detail": detail})

    def schema_check(name: str, cond: bool, detail: Any = None) -> None:
        schema_checks[name] = {"ok": bool(cond), "detail": detail}
        if not cond:
            failed_schema.append({"name": name, "detail": detail})

    with psycopg.connect(args.url, row_factory=dict_row) as conn:
        ident = conn.execute(
            "SELECT current_database() AS db, current_user AS usr, "
            "coalesce(inet_server_addr()::text,'local') AS server_addr, "
            "inet_server_port() AS port, current_setting('server_version') AS server_version"
        ).fetchone()
        if ident["db"] != EXPECTED_DB or ident["usr"] != EXPECTED_USER:
            raise SystemExit(f"REFUSED target: {ident}")

        schema_exists = conn.execute(
            "SELECT count(*)::int AS n FROM information_schema.schemata WHERE schema_name='dsbit_admin'"
        ).fetchone()["n"]
        mig_check("schema dsbit_admin exists", schema_exists == 1, {"count": schema_exists})

        cols = [dict(r) for r in conn.execute(
            "SELECT column_name, data_type, is_nullable, column_default, ordinal_position "
            "FROM information_schema.columns WHERE table_schema='dsbit_admin' "
            "AND table_name='schema_migrations' ORDER BY ordinal_position"
        ).fetchall()]
        expected_cols = [
            {"column_name": "version", "data_type": "text", "is_nullable": "NO", "column_default": None},
            {"column_name": "description", "data_type": "text", "is_nullable": "NO", "column_default": None},
            {"column_name": "applied_at", "data_type": "timestamp with time zone", "is_nullable": "NO", "column_default": "now()"},
            {"column_name": "applied_by", "data_type": "text", "is_nullable": "NO", "column_default": "CURRENT_USER"},
        ]
        # Explicit field-by-field comparison.
        col_match = len(cols) == 4
        if col_match:
            for got, exp in zip(cols, expected_cols):
                if got["column_name"] != exp["column_name"]:
                    col_match = False
                if got["data_type"] != exp["data_type"]:
                    col_match = False
                if got["is_nullable"] != exp["is_nullable"]:
                    col_match = False
                # now()/CURRENT_USER defaults are normalized by PostgreSQL; compare case-insensitively.
                if exp["column_default"] is None:
                    if got["column_default"] is not None:
                        col_match = False
                elif exp["column_default"].lower() not in str(got["column_default"]).lower():
                    col_match = False
        mig_check("schema_migrations table structure matches expected four columns", col_match,
                  {"actual": cols, "expected": expected_cols})

        rows = [dict(r) for r in conn.execute(
            "SELECT version, description, applied_at, applied_by FROM dsbit_admin.schema_migrations ORDER BY version"
        ).fetchall()]
        rows_count = len(rows)
        mig_check("schema_migrations row count is 0 before registration", rows_count == 0,
                  {"row_count": rows_count, "rows": rows})
        present = {v: False for v in TARGET_VERSIONS}
        if rows_count:
            for r in rows:
                if r["version"] in present:
                    present[r["version"]] = True
        mig_check("none of the three target versions exists yet", all(not x for x in present.values()), present)
        mig_check("no duplicate versions exist", rows_count == len({r["version"] for r in rows}) if rows_count else True,
                  {"row_count": rows_count, "distinct_versions": len({r["version"] for r in rows})})

        # ---- Structure verification matching accepted 0004A/0005/0004B outcomes ----
        pcols = {r["column_name"]: dict(r) for r in conn.execute(
            "SELECT column_name, data_type, is_nullable, column_default FROM information_schema.columns "
            "WHERE table_schema='dsbit_admin' AND table_name='products'"
        ).fetchall()}
        pbk = pcols.get("product_business_key")
        schema_check("0004A/0004B products.product_business_key text NOT NULL",
                     pbk is not None and pbk["data_type"] == "text" and pbk["is_nullable"] == "NO", pbk)
        dv = pcols.get("data_version")
        schema_check("0004A products.data_version bigint NOT NULL default 1",
                     dv is not None and dv["data_type"] == "bigint" and dv["is_nullable"] == "NO"
                     and "1" in str(dv["column_default"]), dv)

        cons = {r["conname"]: dict(r) for r in conn.execute(
            "SELECT conname, contype, conrelid::regclass::text AS table_name, convalidated, "
            "pg_get_constraintdef(oid) AS def FROM pg_constraint "
            "WHERE connamespace='dsbit_admin'::regnamespace ORDER BY conname"
        ).fetchall()}
        c_fmt = cons.get("products_pbk_format_chk")
        schema_check("0004A products_pbk_format_chk validated",
                     c_fmt is not None and c_fmt["convalidated"] is True
                     and "prd_[0-7][0-9A-HJKMNP-TV-Z]{25}" in c_fmt["def"], c_fmt)
        c_dv = cons.get("products_data_version_positive_chk")
        schema_check("0004A products_data_version_positive_chk validated",
                     c_dv is not None and c_dv["convalidated"] is True and "data_version >= 1" in c_dv["def"], c_dv)
        c_cur = cons.get("documents_current_version_fk")
        schema_check("0005 documents_current_version_fk RESTRICT validated",
                     c_cur is not None and c_cur["convalidated"] is True and "ON DELETE RESTRICT" in c_cur["def"].upper(), c_cur)
        c_unlink = cons.get("product_documents_unlink_fields_chk")
        schema_check("0005 product_documents_unlink_fields_chk validated",
                     c_unlink is not None and c_unlink["convalidated"] is True
                     and "unlink_reason" in c_unlink["def"], c_unlink)

        dv_state_defs = [r for r in cons.values() if r["table_name"].endswith("document_versions")
                         and r["contype"] == "c" and "version_state" in r["def"]]
        schema_check("0005 document_versions single 5-value CHECK excludes ARCHIVED",
                     len(dv_state_defs) == 1 and "ARCHIVED" not in dv_state_defs[0]["def"]
                     and all(s in dv_state_defs[0]["def"] for s in ("REGISTERED", "VALID", "SUPERSEDED", "WITHDRAWN", "INVALIDATED")),
                     dv_state_defs)

        trgs = {r["tgname"]: dict(r) for r in conn.execute(
            "SELECT tgname, tgrelid::regclass::text AS table_name, tgenabled, pg_get_triggerdef(oid) AS def "
            "FROM pg_trigger WHERE NOT tgisinternal AND tgrelid::regclass::text LIKE 'dsbit_admin.%' ORDER BY tgname"
        ).fetchall()}
        for t in ("products_pbk_immutable_trg", "products_pbk_required_on_insert_trg",
                  "product_documents_unlink_immutable_trg"):
            schema_check(f"trigger {t} exists and enabled",
                         t in trgs and trgs[t]["tgenabled"] == "O", trgs.get(t))

        idx = {r["indexname"]: dict(r) for r in conn.execute(
            "SELECT indexname, tablename, indexdef FROM pg_indexes WHERE schemaname='dsbit_admin' ORDER BY indexname"
        ).fetchall()}
        bi = idx.get("products_product_business_key_uq")
        schema_check("0004A PBK partial unique index exists",
                     bi is not None and "UNIQUE" in bi["indexdef"]
                     and "product_business_key IS NOT NULL" in bi["indexdef"], bi)
        for iname in ("product_documents_active_triple_uq", "product_documents_active_primary_uq",
                      "product_documents_active_order_idx"):
            ii = idx.get(iname)
            schema_check(f"0005 active partial index {iname} exists",
                         ii is not None and "unlinked_at IS NULL" in ii["indexdef"], ii)

        dv_col = conn.execute(
            "SELECT data_type, is_nullable, column_default FROM information_schema.columns "
            "WHERE table_schema='dsbit_admin' AND table_name='document_versions' AND column_name='is_archived'"
        ).fetchone()
        schema_check("0005 document_versions.is_archived boolean NOT NULL default false",
                     dv_col is not None and dv_col["data_type"] == "boolean" and dv_col["is_nullable"] == "NO"
                     and "false" in str(dv_col["column_default"]).lower(), dict(dv_col) if dv_col else None)

        unlink_cols = [dict(r) for r in conn.execute(
            "SELECT column_name, is_nullable FROM information_schema.columns "
            "WHERE table_schema='dsbit_admin' AND table_name='product_documents' "
            "AND column_name IN ('unlinked_at','unlinked_by','unlink_reason') ORDER BY column_name"
        ).fetchall()]
        schema_check("0005 soft-unlink columns exist nullable",
                     len(unlink_cols) == 3 and all(r["is_nullable"] == "YES" for r in unlink_cols), unlink_cols)

        old_pd_uq = [r for r in cons.values() if r["contype"] == "u"
                     and r["table_name"].endswith("product_documents")
                     and all(c in r["def"] for c in ("product_id", "document_id", "relation_role"))]
        schema_check("0005 old product_documents full unique constraint removed", len(old_pd_uq) == 0, old_pd_uq)

        pd_fks = [dict(r) for r in conn.execute(
            "SELECT c.conname, parent.relname AS parent, c.confdeltype "
            "FROM pg_constraint c JOIN pg_class child ON child.oid=c.conrelid "
            "JOIN pg_class parent ON parent.oid=c.confrelid "
            "WHERE c.contype='f' AND child.relnamespace='dsbit_admin'::regnamespace "
            "AND child.relname='product_documents' ORDER BY c.conname"
        ).fetchall()]
        schema_check("0005 product_documents FKs remain RESTRICT",
                     len(pd_fks) == 2 and all(r["confdeltype"] == "r" for r in pd_fks), pd_fks)

        # Data invariants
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
        schema_check("PBK data: 0 NULL / 0 duplicate / 0 invalid", stats["pbk_null"] == 0
                     and stats["pbk_duplicate_groups"] == 0 and stats["pbk_invalid"] == 0, stats)
        arch_rows = conn.execute(
            "SELECT count(*)::int AS n FROM dsbit_admin.document_versions WHERE version_state='ARCHIVED'"
        ).fetchone()["n"]
        schema_check("no ARCHIVED version_state rows remain", arch_rows == 0, {"count": arch_rows})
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
        schema_check("fixture row counts match accepted post-S1-B2 state",
                     counts == {"products": 3, "product_identities": 2, "documents": 5,
                                "document_versions": 7, "product_documents": 3,
                                "audit_events": 8, "schema_migrations": 0}, counts)
        roles = [r["rolname"] for r in conn.execute(
            "SELECT rolname FROM pg_roles WHERE rolname IN ('dsbit_wo03_s1b1_owner','dsbit_business_read') ORDER BY rolname"
        ).fetchall()]
        schema_check("dsbit_business_read not created", roles == ["dsbit_wo03_s1b1_owner"], roles)

        recorded_at = datetime.now(timezone.utc).isoformat()
        before_report = {
            "phase": "S1-LR-A",
            "recorded_at": recorded_at,
            "target_database": ident["db"],
            "current_user": ident["usr"],
            "server_addr": ident["server_addr"],
            "server_port": ident["port"],
            "server_version": ident["server_version"],
            "ok": len(failed_migrations) == 0,
            "checks": mig_checks,
            "failed_checks": failed_migrations,
            "schema_migrations": {
                "columns": cols,
                "row_count": rows_count,
                "rows": rows,
                "target_versions_present": present,
            },
        }
        schema_report = {
            "phase": "S1-LR-A",
            "recorded_at": recorded_at,
            "target_database": ident["db"],
            "current_user": ident["usr"],
            "ok": len(failed_schema) == 0,
            "checks": schema_checks,
            "failed_checks": failed_schema,
            "stats": stats,
            "counts": counts,
            "triggers": {k: trgs[k] for k in ("products_pbk_immutable_trg",
                                              "products_pbk_required_on_insert_trg",
                                              "product_documents_unlink_immutable_trg") if k in trgs},
            "indexes": {k: idx[k] for k in ("products_product_business_key_uq",
                                            "product_documents_active_triple_uq",
                                            "product_documents_active_primary_uq",
                                            "product_documents_active_order_idx") if k in idx},
            "product_documents_fks": pd_fks,
            "roles_checked": roles,
        }

    with open(args.before_out, "w", encoding="utf-8") as fh:
        json.dump(before_report, fh, ensure_ascii=False, indent=2, sort_keys=True, default=str)
    with open(args.schema_out, "w", encoding="utf-8") as fh:
        json.dump(schema_report, fh, ensure_ascii=False, indent=2, sort_keys=True, default=str)
    print(json.dumps({
        "migrations_ok": before_report["ok"],
        "migrations_failed": len(failed_migrations),
        "schema_ok": schema_report["ok"],
        "schema_failed": len(failed_schema),
        "target_database": ident["db"],
        "current_user": ident["usr"],
        "schema_migrations_row_count": rows_count,
        "stats": stats,
        "counts": counts,
    }, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if before_report["ok"] and schema_report["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
