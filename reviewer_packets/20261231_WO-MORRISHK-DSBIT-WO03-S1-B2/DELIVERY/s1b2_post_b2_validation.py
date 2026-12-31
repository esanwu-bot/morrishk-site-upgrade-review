"""S1-B2 post-migration real PostgreSQL validation adapted from accepted S1-B1 harness.

All SQL/DDL is already committed by psql; this harness performs catalog checks,
rollback-only constraint/trigger tests, real PostgreSQL savepoint/data_version
tests, and concurrency checks. It refuses any other database/user.
"""
from __future__ import annotations

import argparse
import json
import os
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from typing import Any

import psycopg
from psycopg.rows import dict_row

from dsbit_admin.db import PostgresDatabase
from dsbit_admin.enums import IdentityState
from dsbit_admin.models import Product, ProductIdentity
from dsbit_admin.postgres_store import PostgresAdminStore
from dsbit_admin.product_key import generate_product_business_key
from s1b2_harness import IsolatedTestDatabase, DEFAULT_URL

EXPECTED_DB = "dsbit_wo03_s1b1_test"
EXPECTED_USER = "dsbit_wo03_s1b1_owner"


def assert_target(conn) -> None:
    row = conn.execute("SELECT current_database() AS db, current_user AS usr").fetchone()
    if row["db"] != EXPECTED_DB or row["usr"] != EXPECTED_USER:
        raise RuntimeError(f"REFUSED target: {row}")


class Checks:
    def __init__(self) -> None:
        self.items: list[dict[str, Any]] = []

    def ok(self, name: str, detail: Any = None) -> None:
        self.items.append({"name": name, "ok": True, "detail": detail})

    def fail(self, name: str, detail: Any) -> None:
        self.items.append({"name": name, "ok": False, "detail": detail})

    def check(self, name: str, cond: bool, detail: Any = None) -> None:
        (self.ok if cond else self.fail)(name, detail)


def expect_sql_error(conn, checks: Checks, name: str, sql: str, params: tuple, sqlstate: str, needle: str) -> None:
    try:
        with conn.transaction():
            conn.execute(sql, params)
            raise AssertionError(f"{name}: statement unexpectedly succeeded")
    except psycopg.Error as exc:
        msg = str(exc)
        ok = exc.sqlstate == sqlstate and needle.lower() in msg.lower()
        checks.check(name, ok, {"sqlstate": exc.sqlstate, "message": msg})
    except AssertionError as exc:
        checks.fail(name, str(exc))


def catalog_checks(conn, checks: Checks) -> dict[str, Any]:
    tables = {}
    for tbl in ("products", "document_versions", "product_documents"):
        rows = [dict(r) for r in conn.execute(
            "SELECT column_name, data_type, is_nullable, column_default FROM information_schema.columns "
            "WHERE table_schema='dsbit_admin' AND table_name=%s ORDER BY ordinal_position", (tbl,)
        ).fetchall()]
        tables[tbl] = rows

    pcols = {r["column_name"]: r for r in tables["products"]}
    checks.check("0004B products.product_business_key exists and is NOT NULL",
                 "product_business_key" in pcols and pcols["product_business_key"]["is_nullable"] == "NO",
                 pcols.get("product_business_key"))
    checks.check("0004A products.data_version bigint NOT NULL default 1",
                 pcols.get("data_version", {}).get("data_type") == "bigint"
                 and pcols["data_version"]["is_nullable"] == "NO"
                 and "1" in str(pcols["data_version"]["column_default"]),
                 pcols.get("data_version"))

    dv_cols = {r["column_name"]: r for r in tables["document_versions"]}
    checks.check("0005 document_versions.is_archived boolean NOT NULL default false",
                 dv_cols.get("is_archived", {}).get("data_type") == "boolean"
                 and dv_cols["is_archived"]["is_nullable"] == "NO"
                 and "false" in str(dv_cols["is_archived"]["column_default"]).lower(),
                 dv_cols.get("is_archived"))
    pd_cols = {r["column_name"]: r for r in tables["product_documents"]}
    checks.check("0005 product_documents soft-unlink columns exist nullable",
                 all(c in pd_cols and pd_cols[c]["is_nullable"] == "YES"
                     for c in ("unlinked_at", "unlinked_by", "unlink_reason")),
                 {c: pd_cols.get(c) for c in ("unlinked_at", "unlinked_by", "unlink_reason")})

    constraints = [dict(r) for r in conn.execute(
        """
        SELECT conname, contype, conrelid::regclass::text AS table_name, pg_get_constraintdef(oid) AS def
        FROM pg_constraint WHERE connamespace='dsbit_admin'::regnamespace ORDER BY conname
        """
    ).fetchall()]
    by_name = {r["conname"]: r for r in constraints}
    for name, needle in (
        ("products_pbk_format_chk", "product_business_key"),
        ("products_data_version_positive_chk", "data_version >= 1"),
        ("document_versions_version_state_check", "REGISTERED"),
        ("product_documents_unlink_fields_chk", "unlink_reason"),
        ("documents_current_version_fk", "ON DELETE RESTRICT"),
    ):
        checks.check(f"constraint {name} present with expected definition",
                     name in by_name and needle.lower() in by_name[name]["def"].lower(),
                     by_name.get(name))
    dv_state_defs = [r for r in constraints if r["table_name"].endswith("document_versions")
                     and r["contype"] == "c" and "version_state" in r["def"]]
    checks.check("document_versions has single 5-value version_state CHECK excluding ARCHIVED",
                 len(dv_state_defs) == 1
                 and "ARCHIVED" not in dv_state_defs[0]["def"]
                 and all(s in dv_state_defs[0]["def"] for s in ("REGISTERED", "VALID", "SUPERSEDED", "WITHDRAWN", "INVALIDATED")),
                 dv_state_defs)
    checks.check("old product_documents full unique constraint removed",
                 all(not (r["contype"] == "u" and r["table_name"].endswith("product_documents")
                          and all(c in r["def"] for c in ("product_id", "document_id", "relation_role")))
                     for r in constraints),
                 [r for r in constraints if r["table_name"].endswith("product_documents") and r["contype"] == "u"])

    triggers = [dict(r) for r in conn.execute(
        """
        SELECT tgname, tgrelid::regclass::text AS table_name, tgenabled, pg_get_triggerdef(oid) AS def
        FROM pg_trigger WHERE NOT tgisinternal AND tgrelid::regclass::text LIKE 'dsbit_admin.%'
        ORDER BY tgname
        """
    ).fetchall()]
    by_trg = {r["tgname"]: r for r in triggers}
    for t in ("products_pbk_immutable_trg", "products_pbk_required_on_insert_trg",
              "product_documents_unlink_immutable_trg"):
        checks.check(f"trigger {t} enabled", t in by_trg and by_trg[t]["tgenabled"] == "O", by_trg.get(t))

    indexes = [dict(r) for r in conn.execute(
        "SELECT indexname, tablename, indexdef FROM pg_indexes WHERE schemaname='dsbit_admin' "
        "AND indexname IN ('products_product_business_key_uq','product_documents_active_triple_uq',"
        "'product_documents_active_primary_uq','product_documents_active_order_idx') ORDER BY indexname"
    ).fetchall()]
    by_idx = {r["indexname"]: r for r in indexes}
    checks.check("PBK partial unique index exists",
                 "products_product_business_key_uq" in by_idx
                 and "UNIQUE" in by_idx["products_product_business_key_uq"]["indexdef"]
                 and "product_business_key IS NOT NULL" in by_idx["products_product_business_key_uq"]["indexdef"],
                 by_idx.get("products_product_business_key_uq"))
    for idx in ("product_documents_active_triple_uq", "product_documents_active_primary_uq",
                "product_documents_active_order_idx"):
        checks.check(f"active partial index {idx} exists with unlinked_at IS NULL predicate",
                     idx in by_idx and "unlinked_at IS NULL" in by_idx[idx]["indexdef"],
                     by_idx.get(idx))

    fks = [dict(r) for r in conn.execute(
        """
        SELECT c.conname, parent.relname AS parent, c.confdeltype
        FROM pg_constraint c
        JOIN pg_class child ON child.oid=c.conrelid
        JOIN pg_class parent ON parent.oid=c.confrelid
        WHERE c.contype='f' AND child.relnamespace='dsbit_admin'::regnamespace
          AND child.relname='product_documents'
        ORDER BY c.conname
        """
    ).fetchall()]
    checks.check("product_documents FKs remain RESTRICT", len(fks) == 2 and all(r["confdeltype"] == "r" for r in fks), fks)
    cur_fk = conn.execute(
        """
        SELECT confdeltype FROM pg_constraint WHERE conname='documents_current_version_fk'
        AND conrelid='dsbit_admin.documents'::regclass
        """
    ).fetchone()
    checks.check("documents_current_version_fk ON DELETE RESTRICT exists", cur_fk is not None and cur_fk["confdeltype"] == "r", cur_fk)

    # 0005 ARCHIVED restore evidence
    arch_rows = [dict(r) for r in conn.execute(
        "SELECT document_id, version_id, version_state, is_archived FROM dsbit_admin.document_versions "
        "WHERE document_id LIKE 'DOC-S1B1-SYN-ARCH%' ORDER BY document_id"
    ).fetchall()]
    checks.check("0005 restored both ARCHIVED fixtures with independent is_archived=true",
                 len(arch_rows) == 2
                 and all(r["is_archived"] is True and r["version_state"] != "ARCHIVED" for r in arch_rows)
                 and arch_rows[0]["version_state"] == "WITHDRAWN"
                 and arch_rows[1]["version_state"] == "INVALIDATED",
                 arch_rows)
    arch_count = conn.execute("SELECT count(*) AS n FROM dsbit_admin.document_versions WHERE version_state='ARCHIVED'").fetchone()["n"]
    checks.check("no version_state=ARCHIVED rows remain after 0005", arch_count == 0, {"count": arch_count})
    restore_audits = [dict(r) for r in conn.execute(
        "SELECT object_id, after_values FROM dsbit_admin.audit_events WHERE event_code='AUD-ADM-004' "
        "AND reason='S1_ARCHIVED_RESTORE' ORDER BY object_id"
    ).fetchall()]
    checks.check("0005 wrote deterministic restore audit rows for both fixtures",
                 len(restore_audits) == 2 and {r["object_id"] for r in restore_audits} == {"DOC-S1B1-SYN-ARCH-ID", "DOC-S1B1-SYN-ARCH-LEGACY"},
                 restore_audits)

    archived_placeholder_count = conn.execute(
        "SELECT count(*) AS n FROM dsbit_admin.products WHERE product_business_key IS NULL"
    ).fetchone()["n"]
    checks.check("no NULL PBK remains on synthetic fixture products", archived_placeholder_count == 0, {"null_count": archived_placeholder_count})

    # Role boundary check
    roles = [r["rolname"] for r in conn.execute(
        "SELECT rolname FROM pg_roles WHERE rolname IN ('dsbit_wo03_s1b1_owner','dsbit_business_read')"
    ).fetchall()]
    checks.check("isolated role exists; dsbit_business_read not created", roles == ["dsbit_wo03_s1b1_owner"], roles)
    return {"tables": tables, "triggers": triggers, "indexes": indexes, "fks": fks, "arch_rows": arch_rows}


def rollback_only_functional_checks(conn, checks: Checks) -> None:
    valid_pbk = generate_product_business_key()
    existing_pbk = conn.execute(
        "SELECT product_business_key FROM dsbit_admin.products WHERE product_id='PRD-S1B1-SYN-001'"
    ).fetchone()["product_business_key"]
    base_prod_sql = (
        "INSERT INTO dsbit_admin.products "
        "(product_id, lifecycle_stage, product_label, created_by, product_business_key) "
        "VALUES (%s, 'L1', 'S1-B1 rollback-only test', 'S1-B1-SYNTHETIC-TEST', %s)"
    )
    conn.execute("BEGIN")
    try:
        expect_sql_error(conn, checks, "0004A BEFORE INSERT rejects NULL PBK",
                         "INSERT INTO dsbit_admin.products (product_id, product_label, created_by) VALUES (%s,%s,%s)",
                         ("T-PBK-NULL", "bad", "T"), "23502", "PRODUCT_BUSINESS_KEY_REQUIRED_ON_INSERT")
        expect_sql_error(conn, checks, "0004A format CHECK rejects invalid PBK",
                         base_prod_sql, ("T-PBK-BAD", "pbk_bad"), "23514", "products_pbk_format_chk")
        expect_sql_error(conn, checks, "0004A unique index rejects duplicate PBK",
                         base_prod_sql, ("T-PBK-DUP", existing_pbk), "23505", "products_product_business_key_uq")
        expect_sql_error(conn, checks, "0004A CHECK rejects data_version=0 on insert",
                         "INSERT INTO dsbit_admin.products (product_id, lifecycle_stage, product_label, created_by, product_business_key, data_version) "
                         "VALUES (%s, 'L1', 'S1-B1 rollback-only test', 'S1-B1-SYNTHETIC-TEST', %s, 0)",
                         ("T-DV-BAD", valid_pbk), "23514", "data_version")
        # Insert valid product and test immutability in savepoints.
        with conn.transaction():
            conn.execute(base_prod_sql, ("T-PROD-OK", valid_pbk))
            row = conn.execute("SELECT data_version FROM dsbit_admin.products WHERE product_id='T-PROD-OK'").fetchone()
            checks.check("0004A valid insert succeeds with data_version default 1", row["data_version"] == 1, dict(row))
            conn.execute("UPDATE dsbit_admin.products SET product_label='updated label' WHERE product_id='T-PROD-OK'")
            conn.execute("UPDATE dsbit_admin.products SET product_business_key=product_business_key WHERE product_id='T-PROD-OK'")
        expect_sql_error(conn, checks, "0004A immutable trigger rejects PBK change",
                         "UPDATE dsbit_admin.products SET product_business_key=%s WHERE product_id='T-PROD-OK'",
                         (generate_product_business_key(),), "23514", "PRODUCT_BUSINESS_KEY_IMMUTABLE")
        expect_sql_error(conn, checks, "0004A immutable trigger rejects PBK clearing",
                         "UPDATE dsbit_admin.products SET product_business_key=NULL WHERE product_id='T-PROD-OK'",
                         (), "23514", "PRODUCT_BUSINESS_KEY_IMMUTABLE")
        expect_sql_error(conn, checks, "0004A data_version CHECK rejects update to 0",
                         "UPDATE dsbit_admin.products SET data_version=0 WHERE product_id='T-PROD-OK'",
                         (), "23514", "products_data_version_positive_chk")

        # Documents, versions, links for 0005 tests
        with conn.transaction():
            conn.execute("INSERT INTO dsbit_admin.documents (document_id,title,created_by) VALUES ('T-DOC-A','rollback doc A','T')")
            conn.execute("INSERT INTO dsbit_admin.documents (document_id,title,created_by) VALUES ('T-DOC-B','rollback doc B','T')")
            conn.execute("INSERT INTO dsbit_admin.documents (document_id,title,created_by) VALUES ('T-DOC-C','rollback doc C empty','T')")
            conn.execute("INSERT INTO dsbit_admin.document_versions (version_id,document_id,document_version,file_sha256,version_state) VALUES ('T-VER-A','T-DOC-A','v1',repeat('8',64),'VALID')")
            conn.execute("INSERT INTO dsbit_admin.document_versions (version_id,document_id,document_version,file_sha256,version_state) VALUES ('T-VER-B','T-DOC-B','v1',repeat('9',64),'VALID')")
            conn.execute("UPDATE dsbit_admin.documents SET current_version_id='T-VER-A' WHERE document_id='T-DOC-A'")
            conn.execute("UPDATE dsbit_admin.documents SET current_version_id='T-VER-B' WHERE document_id='T-DOC-B'")
        expect_sql_error(conn, checks, "0005 five-state CHECK rejects ARCHIVED insert",
                         "INSERT INTO dsbit_admin.document_versions (version_id,document_id,document_version,file_sha256,version_state) VALUES ('T-VER-ARCH','T-DOC-A','vX',repeat('0',64),'ARCHIVED')",
                         (), "23514", "document_versions_version_state_check")
        # documents_current_version_fk is DEFERRABLE INITIALLY DEFERRED; force
        # immediate checking inside the rollback-only transaction.
        try:
            with conn.transaction():
                conn.execute("SET CONSTRAINTS ALL IMMEDIATE")
                conn.execute("UPDATE dsbit_admin.documents SET current_version_id='T-VER-B' WHERE document_id='T-DOC-A'")
                raise AssertionError("cross-document pointer unexpectedly succeeded")
        except psycopg.Error as exc:
            checks.check("0005 composite current pointer FK rejects cross-document pointer",
                         exc.sqlstate == "23503" and "documents_current_version_fk" in str(exc),
                         {"sqlstate": exc.sqlstate, "message": str(exc)})
        except AssertionError as exc:
            checks.fail("0005 composite current pointer FK rejects cross-document pointer", str(exc))
        try:
            with conn.transaction():
                conn.execute("SET CONSTRAINTS ALL IMMEDIATE")
                conn.execute("DELETE FROM dsbit_admin.document_versions WHERE version_id='T-VER-A'")
                raise AssertionError("deleting referenced current version unexpectedly succeeded")
        except psycopg.Error as exc:
            checks.check("0005 composite FK rejects deleting current version referenced by document",
                         exc.sqlstate == "23503" and "documents_current_version_fk" in str(exc),
                         {"sqlstate": exc.sqlstate, "message": str(exc)})
        except AssertionError as exc:
            checks.fail("0005 composite FK rejects deleting current version referenced by document", str(exc))
        # Insert product_documents link then verify delete restrict and soft-unlink behavior
        with conn.transaction():
            conn.execute("INSERT INTO dsbit_admin.product_documents (link_id,product_id,document_id,relation_role,linked_by,reason) VALUES ('T-LNK-1','T-PROD-OK','T-DOC-A','PRIMARY','T','rollback primary')")
            conn.execute("INSERT INTO dsbit_admin.product_documents (link_id,product_id,document_id,relation_role,linked_by) VALUES ('T-LNK-2','T-PROD-OK','T-DOC-B','SUPPORTING','T')")
            conn.execute("INSERT INTO dsbit_admin.product_documents (link_id,product_id,document_id,relation_role,linked_by) VALUES ('T-LNK-C','T-PROD-OK','T-DOC-C','SUPPORTING','T')")
        expect_sql_error(conn, checks, "0005 product_documents FK rejects deleting product",
                         "DELETE FROM dsbit_admin.products WHERE product_id='T-PROD-OK'",
                         (), "23503", "product_documents")
        expect_sql_error(conn, checks, "0005 product_documents FK rejects deleting document",
                         "DELETE FROM dsbit_admin.documents WHERE document_id='T-DOC-C'",
                         (), "23503", "product_documents")
        expect_sql_error(conn, checks, "0005 partial unlink fields rejected",
                         "UPDATE dsbit_admin.product_documents SET unlinked_at=now() WHERE link_id='T-LNK-1'",
                         (), "23514", "product_documents_unlink_fields_chk")
        expect_sql_error(conn, checks, "0005 active duplicate triple rejected",
                         "INSERT INTO dsbit_admin.product_documents (link_id,product_id,document_id,relation_role,linked_by,reason) VALUES ('T-LNK-DUP','T-PROD-OK','T-DOC-A','PRIMARY','T','dup')",
                         (), "23505", "product_documents_active_triple_uq")
        expect_sql_error(conn, checks, "0005 multiple active PRIMARY per product rejected",
                         "INSERT INTO dsbit_admin.product_documents (link_id,product_id,document_id,relation_role,linked_by,reason) VALUES ('T-LNK-DUP2','T-PROD-OK','T-DOC-B','PRIMARY','T','second primary')",
                         (), "23505", "product_documents_active_primary_uq")
        with conn.transaction():
            conn.execute("UPDATE dsbit_admin.product_documents SET unlinked_at=now(), unlinked_by='T', unlink_reason='synthetic unlink' WHERE link_id='T-LNK-1'")
            conn.execute("INSERT INTO dsbit_admin.product_documents (link_id,product_id,document_id,relation_role,linked_by,reason) VALUES ('T-LNK-1-NEW','T-PROD-OK','T-DOC-A','PRIMARY','T','relink new row')")
            preserved = conn.execute("SELECT unlinked_at, unlinked_by, unlink_reason FROM dsbit_admin.product_documents WHERE link_id='T-LNK-1'").fetchone()
            checks.check("0005 soft unlink preserves historical row and allows new active link",
                         preserved["unlinked_at"] is not None and preserved["unlink_reason"] == "synthetic unlink", dict(preserved))
        expect_sql_error(conn, checks, "0005 unlinked history immutable trigger rejects edits",
                         "UPDATE dsbit_admin.product_documents SET unlink_reason='tamper' WHERE link_id='T-LNK-1'",
                         (), "23514", "PRODUCT_DOCUMENT_UNLINKED_HISTORY_IMMUTABLE")
    finally:
        conn.rollback()


def cleanup_store_products(conn, product_ids: list[str], identity_ids: list[str]) -> None:
    with conn.transaction():
        for iid in identity_ids:
            conn.execute("DELETE FROM dsbit_admin.product_identities WHERE identity_id=%s", (iid,))
        for pid in product_ids:
            conn.execute("DELETE FROM dsbit_admin.products WHERE product_id=%s", (pid,))


def nested_tx_and_concurrency_checks(checks: Checks, url: str) -> None:
    suffix = uuid.uuid4().hex[:8].upper()
    ids = {k: f"S1B1-{k}-{suffix}" for k in (
        "A", "B", "C", "D", "IA", "IB", "IC", "ID", "CONC", "ICONC"
    )}
    db = IsolatedTestDatabase(url)
    with db.connection() as conn:
        assert_target(conn)
    store = PostgresAdminStore(db)

    def make_product(pid: str, label: str) -> Product:
        return Product(product_id=pid, product_label=label, created_by="S1-B1-SYNTHETIC-TEST",
                       product_business_key=generate_product_business_key())

    def make_identity(iid: str, pid: str) -> ProductIdentity:
        return ProductIdentity(identity_id=iid, product_id=pid, mpn_raw=f"MPN-{suffix}",
                               brand_raw="SYN", identity_state=IdentityState.RAW)

    # R3 nested savepoint rollback path using real PostgreSQL and real PostgresAdminStore
    try:
        with store.transaction():
            store.insert_product(make_product(ids["A"], "nested outer A"), make_identity(ids["IA"], ids["A"]))
            store.record_product_data_version(ids["A"])
            try:
                with store.transaction():
                    store.insert_product(make_product(ids["B"], "nested inner B"), make_identity(ids["IB"], ids["B"]))
                    store.record_product_data_version(ids["A"])
                    store.record_product_data_version(ids["B"])
                    raise RuntimeError("forced inner rollback")
            except RuntimeError as exc:
                if str(exc) != "forced inner rollback":
                    raise
        with db.connection() as conn:
            a = conn.execute("SELECT data_version FROM dsbit_admin.products WHERE product_id=%s", (ids["A"],)).fetchone()
            b = conn.execute("SELECT product_id FROM dsbit_admin.products WHERE product_id=%s", (ids["B"],)).fetchone()
        checks.check("R3 real-PG nested savepoint rollback: A incremented exactly once, B not leaked",
                     a is not None and a["data_version"] == 2 and b is None,
                     {"A_data_version": a, "B_row": b})
    finally:
        with db.connection() as conn:
            cleanup_store_products(conn, [ids["A"], ids["B"]], [ids["IA"], ids["IB"]])

    # R3 nested savepoint success path
    try:
        with store.transaction():
            store.insert_product(make_product(ids["C"], "nested outer C"), make_identity(ids["IC"], ids["C"]))
            store.record_product_data_version(ids["C"])
            with store.transaction():
                store.insert_product(make_product(ids["D"], "nested inner D"), make_identity(ids["ID"], ids["D"]))
                store.record_product_data_version(ids["C"])
                store.record_product_data_version(ids["D"])
        with db.connection() as conn:
            rows = [dict(r) for r in conn.execute(
                "SELECT product_id, data_version FROM dsbit_admin.products WHERE product_id = ANY(%s) ORDER BY product_id",
                ([ids["C"], ids["D"]],),
            ).fetchall()]
        checks.check("R3 real-PG nested success: C and D each incremented exactly once",
                     len(rows) == 2 and all(r["data_version"] == 2 for r in rows), rows)
    finally:
        with db.connection() as conn:
            cleanup_store_products(conn, [ids["C"], ids["D"]], [ids["IC"], ids["ID"]])

    # Real concurrency on products.data_version: 5 transactions lock row and increment once each.
    conc_id = ids["CONC"]
    conc_ident = ids["ICONC"]
    with psycopg.connect(url, row_factory=dict_row) as conn:
        with conn.transaction():
            conn.execute(
                "INSERT INTO dsbit_admin.products (product_id, lifecycle_stage, product_label, created_by, product_business_key) "
                "VALUES (%s,'L1','concurrency synthetic','S1-B1-SYNTHETIC-TEST',%s)",
                (conc_id, generate_product_business_key()),
            )
            conn.execute(
                "INSERT INTO dsbit_admin.product_identities (identity_id, product_id, mpn_raw, brand_raw) "
                "VALUES (%s,%s,'CONC-MPN','SYN')",
                (conc_ident, conc_id),
            )

    def worker(i: int) -> int:
        with psycopg.connect(url, row_factory=dict_row) as conn:
            with conn.transaction():
                row = conn.execute(
                    "SELECT data_version FROM dsbit_admin.products WHERE product_id=%s FOR UPDATE", (conc_id,)
                ).fetchone()
                conn.execute(
                    "UPDATE dsbit_admin.products SET data_version=data_version+1 WHERE product_id=%s", (conc_id,)
                )
                return int(row["data_version"]) + 1

    try:
        results = []
        with ThreadPoolExecutor(max_workers=5) as pool:
            results = list(pool.map(worker, range(5)))
        with psycopg.connect(url, row_factory=dict_row) as conn:
            final = conn.execute("SELECT data_version FROM dsbit_admin.products WHERE product_id=%s", (conc_id,)).fetchone()["data_version"]
            try:
                with conn.transaction():
                    conn.execute("UPDATE dsbit_admin.products SET data_version=data_version+1 WHERE product_id=%s", (conc_id,))
                    raise RuntimeError("forced rollback data_version")
            except RuntimeError:
                pass
    except Exception:
        raise
    finally:
        with psycopg.connect(url, row_factory=dict_row) as conn:
            rolled = None
            if "final" in locals():
                rolled = conn.execute("SELECT data_version FROM dsbit_admin.products WHERE product_id=%s", (conc_id,)).fetchone()["data_version"]
            cleanup_store_products(conn, [conc_id], [conc_ident])
    checks.check("real-PG row-lock concurrency: 5 workers increment data_version exactly 5 times",
                 sorted(results) == [2, 3, 4, 5, 6] and final == 6,
                 {"worker_return": results, "final": final})
    checks.check("real-PG transaction rollback does not change data_version",
                 rolled == 6, {"after_forced_rollback": rolled})


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default=os.environ.get("S1B1_ISOLATED_DATABASE_URL", DEFAULT_URL))
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    checks = Checks()
    with psycopg.connect(args.url, row_factory=dict_row) as conn:
        assert_target(conn)
        catalog = catalog_checks(conn, checks)
        rollback_only_functional_checks(conn, checks)
    nested_tx_and_concurrency_checks(checks, args.url)
    # final fixture count check
    with psycopg.connect(args.url, row_factory=dict_row) as conn:
        assert_target(conn)
        counts = {
            "products": conn.execute("SELECT count(*) AS n FROM dsbit_admin.products").fetchone()["n"],
            "product_identities": conn.execute("SELECT count(*) AS n FROM dsbit_admin.product_identities").fetchone()["n"],
            "documents": conn.execute("SELECT count(*) AS n FROM dsbit_admin.documents").fetchone()["n"],
            "document_versions": conn.execute("SELECT count(*) AS n FROM dsbit_admin.document_versions").fetchone()["n"],
            "product_documents": conn.execute("SELECT count(*) AS n FROM dsbit_admin.product_documents").fetchone()["n"],
            "audit_events": conn.execute("SELECT count(*) AS n FROM dsbit_admin.audit_events").fetchone()["n"],
            "schema_migrations": conn.execute("SELECT count(*) AS n FROM dsbit_admin.schema_migrations").fetchone()["n"],
        }
    checks.check("no rollback-only/test rows persisted after validation",
                 counts == {"products": 3, "product_identities": 2, "documents": 5,
                            "document_versions": 7, "product_documents": 3, "audit_events": 8,
                            "schema_migrations": 0},
                 counts)
    report = {
        "target_database": EXPECTED_DB,
        "current_user": EXPECTED_USER,
        "checks_total": len(checks.items),
        "checks_passed": sum(1 for x in checks.items if x["ok"]),
        "checks_failed": sum(1 for x in checks.items if not x["ok"]),
        "all_checks_ok": all(x["ok"] for x in checks.items),
        "checks": checks.items,
        "catalog": catalog,
        "final_counts": counts,
        "recorded_at": datetime.now(timezone.utc).isoformat(),
    }
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2, sort_keys=True, default=str)
    print(json.dumps({k: v for k, v in report.items() if k not in ("checks", "catalog")}, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if report["all_checks_ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())

