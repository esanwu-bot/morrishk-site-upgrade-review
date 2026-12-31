"""S1-B2 post-0004B read-only verification for artifacts 04 and 05."""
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
    ap.add_argument("--preflight", required=True)
    ap.add_argument("--pbk-out", required=True)
    ap.add_argument("--objects-out", required=True)
    args = ap.parse_args()

    pre = json.loads(open(args.preflight, encoding="utf-8").read())
    with psycopg.connect(args.url, row_factory=dict_row) as conn:
        ident = conn.execute("SELECT current_database() AS db, current_user AS usr").fetchone()
        if ident["db"] != EXPECTED_DB or ident["usr"] != EXPECTED_USER:
            raise SystemExit(f"REFUSED target: {ident}")

        col = conn.execute(
            "SELECT column_name, data_type, is_nullable, column_default, "
            "col_description('dsbit_admin.products'::regclass, ordinal_position) AS comment "
            "FROM information_schema.columns "
            "WHERE table_schema='dsbit_admin' AND table_name='products' AND column_name='product_business_key'"
        ).fetchone()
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
        pbk_rows = [dict(r) for r in conn.execute(
            "SELECT product_id, product_business_key FROM dsbit_admin.products ORDER BY product_id"
        ).fetchall()]
        legacy_rows = [dict(r) for r in conn.execute(
            "SELECT identity_id, product_id, product_business_key FROM dsbit_admin.product_identities ORDER BY identity_id"
        ).fetchall()]

        pre_map = {r["product_id"]: r["product_business_key"] for r in pre["pbk_before"]}
        post_map = {r["product_id"]: r["product_business_key"] for r in pbk_rows}
        legacy_before = pre["legacy_identity_pbk_before"]

        pbk_checks: dict[str, Any] = {}
        failed_pbk: list[dict[str, Any]] = []

        def pbk_check(name: str, cond: bool, detail: Any = None) -> None:
            pbk_checks[name] = {"ok": bool(cond), "detail": detail}
            if not cond:
                failed_pbk.append({"name": name, "detail": detail})

        pbk_check("product_business_key is text", col is not None and col["data_type"] == "text", dict(col) if col else None)
        pbk_check("products.product_business_key is NOT NULL", col is not None and col["is_nullable"] == "NO", dict(col) if col else None)
        pbk_check("column comment reflects 0004-B irreversible boundary",
                  col is not None and "NOT NULL after 0004-B" in (col["comment"] or "")
                  and "never reverted to nullable" in (col["comment"] or ""), dict(col) if col else None)
        pbk_check("PBK NULL count == 0", stats["pbk_null"] == 0, stats)
        pbk_check("PBK duplicate groups == 0", stats["pbk_duplicate_groups"] == 0, stats)
        pbk_check("PBK invalid format count == 0", stats["pbk_invalid"] == 0, stats)
        pbk_check("all existing PBKs unchanged from preflight", pre_map == post_map,
                  {"before": pre_map, "after": post_map})
        pbk_check("existing product count unchanged (3 synthetic products)", stats["products"] == 3, stats)
        pbk_check("legacy identity PBK values unchanged and not copied", legacy_rows == legacy_before,
                  {"before": legacy_before, "after": legacy_rows})
        pbk_report = {
            "phase": "s1b2_post_0004B",
            "recorded_at": datetime.now(timezone.utc).isoformat(),
            "target_database": ident["db"],
            "current_user": ident["usr"],
            "ok": len(failed_pbk) == 0,
            "checks": pbk_checks,
            "failed_checks": failed_pbk,
            "stats": stats,
            "column": dict(col) if col else None,
            "products": pbk_rows,
            "legacy_identities": legacy_rows,
        }

        trgs = {r["tgname"]: dict(r) for r in conn.execute(
            "SELECT tgname, tgrelid::regclass::text AS table_name, tgenabled, pg_get_triggerdef(oid) AS def "
            "FROM pg_trigger WHERE NOT tgisinternal AND tgrelid::regclass::text LIKE 'dsbit_admin.%' ORDER BY tgname"
        ).fetchall()}
        cons = {r["conname"]: dict(r) for r in conn.execute(
            "SELECT conname, contype, conrelid::regclass::text AS table_name, convalidated, "
            "pg_get_constraintdef(oid) AS def FROM pg_constraint "
            "WHERE connamespace='dsbit_admin'::regnamespace ORDER BY conname"
        ).fetchall()}
        idx = {r["indexname"]: dict(r) for r in conn.execute(
            "SELECT indexname, tablename, indexdef FROM pg_indexes WHERE schemaname='dsbit_admin' ORDER BY indexname"
        ).fetchall()}
        triggers_checks: dict[str, Any] = {}
        failed_objects: list[dict[str, Any]] = []

        def obj_check(name: str, cond: bool, detail: Any = None) -> None:
            triggers_checks[name] = {"ok": bool(cond), "detail": detail}
            if not cond:
                failed_objects.append({"name": name, "detail": detail})

        for tname in ("products_pbk_immutable_trg", "products_pbk_required_on_insert_trg",
                      "product_documents_unlink_immutable_trg"):
            t = trgs.get(tname)
            obj_check(f"trigger {tname} exists and enabled", t is not None and t["tgenabled"] == "O", t)

        for cname, needle in (
            ("products_pbk_format_chk", "product_business_key"),
            ("products_data_version_positive_chk", "data_version >= 1"),
            ("product_documents_unlink_fields_chk", "unlink_reason"),
            ("documents_current_version_fk", "ON DELETE RESTRICT"),
        ):
            c = cons.get(cname)
            obj_check(f"constraint {cname} exists and validated",
                      c is not None and c["convalidated"] is True and needle.lower() in c["def"].lower(), c)

        dv_state_defs = [r for r in cons.values() if r["table_name"].endswith("document_versions")
                         and r["contype"] == "c" and "version_state" in r["def"]]
        obj_check("document_versions single 5-value CHECK excludes ARCHIVED",
                  len(dv_state_defs) == 1 and "ARCHIVED" not in dv_state_defs[0]["def"]
                  and all(s in dv_state_defs[0]["def"] for s in ("REGISTERED", "VALID", "SUPERSEDED", "WITHDRAWN", "INVALIDATED")),
                  dv_state_defs)

        bi = idx.get("products_product_business_key_uq")
        obj_check("PBK partial unique index exists",
                  bi is not None and "UNIQUE" in bi["indexdef"]
                  and "product_business_key IS NOT NULL" in bi["indexdef"], bi)
        for iname in ("product_documents_active_triple_uq", "product_documents_active_primary_uq",
                      "product_documents_active_order_idx"):
            ii = idx.get(iname)
            obj_check(f"active partial index {iname} exists with unlinked_at IS NULL predicate",
                      ii is not None and "unlinked_at IS NULL" in ii["indexdef"], ii)

        old_pd_uq = [r for r in cons.values() if r["contype"] == "u"
                     and r["table_name"].endswith("product_documents")
                     and all(c in r["def"] for c in ("product_id", "document_id", "relation_role"))]
        obj_check("old product_documents full unique constraint remains removed", len(old_pd_uq) == 0, old_pd_uq)

        pd_fks = [dict(r) for r in conn.execute(
            "SELECT c.conname, parent.relname AS parent, c.confdeltype "
            "FROM pg_constraint c JOIN pg_class child ON child.oid=c.conrelid "
            "JOIN pg_class parent ON parent.oid=c.confrelid "
            "WHERE c.contype='f' AND child.relnamespace='dsbit_admin'::regnamespace "
            "AND child.relname='product_documents' ORDER BY c.conname"
        ).fetchall()]
        obj_check("product_documents FKs remain RESTRICT", len(pd_fks) == 2 and all(r["confdeltype"] == "r" for r in pd_fks), pd_fks)

        dv_col = conn.execute(
            "SELECT data_type, is_nullable, column_default FROM information_schema.columns "
            "WHERE table_schema='dsbit_admin' AND table_name='products' AND column_name='data_version'"
        ).fetchone()
        obj_check("products.data_version bigint NOT NULL default 1",
                  dv_col is not None and dv_col["data_type"] == "bigint" and dv_col["is_nullable"] == "NO"
                  and "1" in str(dv_col["column_default"]), dict(dv_col) if dv_col else None)

        arch_col = conn.execute(
            "SELECT data_type, is_nullable, column_default FROM information_schema.columns "
            "WHERE table_schema='dsbit_admin' AND table_name='document_versions' AND column_name='is_archived'"
        ).fetchone()
        obj_check("document_versions.is_archived boolean NOT NULL default false",
                  arch_col is not None and arch_col["data_type"] == "boolean" and arch_col["is_nullable"] == "NO"
                  and "false" in str(arch_col["column_default"]).lower(), dict(arch_col) if arch_col else None)

        unlink_cols = [dict(r) for r in conn.execute(
            "SELECT column_name, is_nullable FROM information_schema.columns "
            "WHERE table_schema='dsbit_admin' AND table_name='product_documents' "
            "AND column_name IN ('unlinked_at','unlinked_by','unlink_reason') ORDER BY column_name"
        ).fetchall()]
        obj_check("soft-unlink columns preserved and nullable",
                  len(unlink_cols) == 3 and all(r["is_nullable"] == "YES" for r in unlink_cols), unlink_cols)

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
        obj_check("schema_migrations untouched at 0 rows", counts["schema_migrations"] == 0, counts)
        roles = [r["rolname"] for r in conn.execute(
            "SELECT rolname FROM pg_roles WHERE rolname IN ('dsbit_wo03_s1b1_owner','dsbit_business_read') ORDER BY rolname"
        ).fetchall()]
        obj_check("dsbit_business_read not created", roles == ["dsbit_wo03_s1b1_owner"], roles)
        objects_report = {
            "phase": "s1b2_post_0004B_objects",
            "recorded_at": datetime.now(timezone.utc).isoformat(),
            "target_database": ident["db"],
            "current_user": ident["usr"],
            "ok": len(failed_objects) == 0,
            "checks": triggers_checks,
            "failed_checks": failed_objects,
            "triggers": trgs,
            "constraints_of_interest": {k: cons[k] for k in cons if k in (
                "products_pbk_format_chk", "products_data_version_positive_chk",
                "document_versions_version_state_check", "product_documents_unlink_fields_chk",
                "documents_current_version_fk")},
            "indexes_of_interest": {k: idx[k] for k in idx if k in (
                "products_product_business_key_uq", "product_documents_active_triple_uq",
                "product_documents_active_primary_uq", "product_documents_active_order_idx")},
            "product_documents_fks": pd_fks,
            "final_counts": counts,
            "roles_checked": roles,
        }

    with open(args.pbk_out, "w", encoding="utf-8") as fh:
        json.dump(pbk_report, fh, ensure_ascii=False, indent=2, sort_keys=True, default=str)
    with open(args.objects_out, "w", encoding="utf-8") as fh:
        json.dump(objects_report, fh, ensure_ascii=False, indent=2, sort_keys=True, default=str)
    print(json.dumps({
        "pbk_ok": pbk_report["ok"], "pbk_failed": len(failed_pbk),
        "objects_ok": objects_report["ok"], "objects_failed": len(failed_objects),
        "stats": stats, "final_counts": counts,
    }, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if pbk_report["ok"] and objects_report["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
