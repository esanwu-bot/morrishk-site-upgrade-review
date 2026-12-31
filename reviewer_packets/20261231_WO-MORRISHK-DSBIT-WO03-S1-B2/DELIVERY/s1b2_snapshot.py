"""S1-B1 external read-only snapshot collector for the isolated test database.

This script is execution evidence, not application source. It never modifies
the database. It connects directly to the explicitly named isolated test DB.
"""
from __future__ import annotations

import argparse
import json
import os
from typing import Any

import psycopg
from psycopg.rows import dict_row

DEFAULT_URL = "postgresql://dsbit_wo03_s1b1_owner@127.0.0.1:5432/dsbit_wo03_s1b1_test"

FK_ACTION = {"r": "RESTRICT", "a": "NO ACTION", "c": "CASCADE", "n": "SET NULL", "d": "SET DEFAULT"}


def column_exists(conn, table: str, column: str) -> bool:
    row = conn.execute(
        """
        SELECT 1 FROM information_schema.columns
        WHERE table_schema='dsbit_admin' AND table_name=%s AND column_name=%s
        """,
        (table, column),
    ).fetchone()
    return row is not None


def collect_snapshot(conn) -> dict[str, Any]:
    has_pbk = column_exists(conn, "products", "product_business_key")
    has_is_archived = column_exists(conn, "document_versions", "is_archived")
    has_unlinked = column_exists(conn, "product_documents", "unlinked_at")

    pbk_expr = "product_business_key" if has_pbk else "NULL::text"
    products = [dict(r) for r in conn.execute(
        f"SELECT product_id, {pbk_expr} AS product_business_key FROM dsbit_admin.products ORDER BY product_id"
    ).fetchall()]
    identities = [dict(r) for r in conn.execute(
        "SELECT identity_id, product_id, product_business_key FROM dsbit_admin.product_identities ORDER BY identity_id"
    ).fetchall()]
    documents = [dict(r) for r in conn.execute(
        "SELECT document_id, current_version_id FROM dsbit_admin.documents ORDER BY document_id"
    ).fetchall()]
    arch_expr = "is_archived" if has_is_archived else "false"
    versions = [dict(r) for r in conn.execute(
        f"SELECT document_id, version_id, document_version, version_state, {arch_expr} AS is_archived "
        "FROM dsbit_admin.document_versions ORDER BY document_id, version_id"
    ).fetchall()]
    if has_unlinked:
        link_sql = (
            "SELECT link_id, product_id, document_id, relation_role, "
            "unlinked_at::text AS unlinked_at, unlinked_by, unlink_reason "
            "FROM dsbit_admin.product_documents ORDER BY link_id"
        )
    else:
        link_sql = (
            "SELECT link_id, product_id, document_id, relation_role, "
            "NULL::text AS unlinked_at, NULL::text AS unlinked_by, NULL::text AS unlink_reason "
            "FROM dsbit_admin.product_documents ORDER BY link_id"
        )
    links = [dict(r) for r in conn.execute(link_sql).fetchall()]
    fk_rows = conn.execute(
        """
        SELECT c.conname AS constraint_name, child.relname AS child_table,
               parent.relname AS parent_table, c.confdeltype
        FROM pg_constraint c
        JOIN pg_class child ON child.oid = c.conrelid
        JOIN pg_class parent ON parent.oid = c.confrelid
        JOIN pg_namespace nsp ON nsp.oid = c.connamespace
        WHERE c.contype = 'f' AND nsp.nspname = 'dsbit_admin'
          AND child.relname = 'product_documents'
        ORDER BY c.conname
        """
    ).fetchall()
    fk_rules = [
        {
            "constraint_name": r["constraint_name"],
            "child_table": r["child_table"],
            "parent_table": r["parent_table"],
            "delete_action": FK_ACTION.get(r["confdeltype"], r["confdeltype"]),
        }
        for r in fk_rows
    ]
    return {
        "products": products,
        "identities": identities,
        "documents": documents,
        "versions": versions,
        "links": links,
        "fk_rules": fk_rules,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default=os.environ.get("S1B1_ISOLATED_DATABASE_URL", DEFAULT_URL))
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    with psycopg.connect(args.url, row_factory=dict_row) as conn:
        db = conn.execute("SELECT current_database() AS db, current_user AS usr").fetchone()
        if db["db"] != "dsbit_wo03_s1b1_test" or db["usr"] != "dsbit_wo03_s1b1_owner":
            raise SystemExit(f"REFUSED target: {db}")
        snapshot = collect_snapshot(conn)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(snapshot, fh, ensure_ascii=False, indent=2, sort_keys=True, default=str)
    print(json.dumps({"out": args.out, **{k: len(v) for k, v in snapshot.items()}}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
