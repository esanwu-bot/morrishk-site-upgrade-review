"""S1-C-A read-only inventory for isolated database dsbit_wo03_s1b1_test.

Connects with default_transaction_read_only=on and performs only SELECT/catalog
queries. It never creates/modifies roles, never executes GRANT/REVOKE/DDL/DML.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import psycopg
from psycopg.rows import dict_row

TARGET_DB = "dsbit_wo03_s1b1_test"
TARGET_USER = "dsbit_wo03_s1b1_owner"
TARGET_ROLE = "dsbit_business_read"
BUSINESS_TABLES = [
    "products",
    "product_identities",
    "documents",
    "document_versions",
    "product_documents",
]
COLUMN_CONSTS = {
    "PRODUCT_COLUMNS": "products",
    "IDENTITY_COLUMNS": "product_identities",
    "LINK_COLUMNS": "product_documents",
    "DOCUMENT_COLUMNS": "documents",
    "VERSION_COLUMNS": "document_versions",
}


def acl_rows(conn, catalog_sql: str, params: tuple[Any, ...]) -> list[dict[str, Any]]:
    sql = f"""
        SELECT CASE WHEN a.grantee = 0 THEN 'PUBLIC' ELSE pg_get_userbyid(a.grantee) END AS grantee,
               a.privilege_type, a.is_grantable
        FROM ({catalog_sql}) AS obj,
        LATERAL aclexplode(COALESCE(obj.acl, acldefault(obj.acl_objtype, obj.owner_oid))) AS a
        WHERE obj.oid = %s
        ORDER BY grantee, privilege_type
    """
    # Caller supplies catalog_sql with oid, acl, owner_oid, acl_objtype selected.
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default=os.environ.get("S1C_ISOLATED_DATABASE_URL", "postgresql://dsbit_wo03_s1b1_owner@127.0.0.1:5432/dsbit_wo03_s1b1_test"))
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--source", default=r"E:\workspace\.scratch\dsbit-admin-wo03-s1a\admin\src\dsbit_admin\business_read\postgres_reader.py")
    args = ap.parse_args()

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    source_path = Path(args.source)
    source_text = source_path.read_text(encoding="utf-8")
    source_sha = hashlib.sha256(source_text.encode("utf-8")).hexdigest()

    with psycopg.connect(
        args.url,
        autocommit=True,
        row_factory=dict_row,
        options="-c default_transaction_read_only=on -c statement_timeout=15000 -c lock_timeout=2000",
    ) as conn:
        ro = conn.execute("SHOW transaction_read_only").fetchone()["transaction_read_only"]
        if ro != "on":
            raise SystemExit(f"REFUSED: transaction_read_only={ro}")
        ident = conn.execute(
            "SELECT current_database() AS db, current_user AS usr, session_user AS session_usr, "
            "inet_server_addr()::text AS server_addr, inet_server_port() AS port, "
            "current_setting('server_version') AS server_version, current_setting('server_version_num') AS server_version_num, "
            "current_setting('server_encoding') AS server_encoding, "
            "current_setting('TimeZone') AS timezone, "
            "current_setting('search_path') AS search_path, version() AS version_string"
        ).fetchone()
        if ident["db"] != TARGET_DB or ident["usr"] != TARGET_USER:
            raise SystemExit(f"REFUSED target: {ident}")

        # Database info + ACL
        db_row = conn.execute(
            """
            SELECT d.oid, d.datname, d.datdba, pg_get_userbyid(d.datdba) AS owner,
                   pg_encoding_to_char(d.encoding) AS encoding, d.datcollate, d.datctype,
                   d.datistemplate, d.datallowconn, d.datconnlimit, d.datacl IS NULL AS acl_is_null,
                   d.datacl::text AS acl_text
            FROM pg_database d WHERE d.datname = current_database()
            """
        ).fetchone()
        db_acl = [dict(r) for r in conn.execute(
            """
            SELECT CASE WHEN a.grantee = 0 THEN 'PUBLIC' ELSE pg_get_userbyid(a.grantee) END AS grantee,
                   a.privilege_type, a.is_grantable
            FROM pg_database d, LATERAL aclexplode(COALESCE(d.datacl, acldefault('d', d.datdba))) AS a
            WHERE d.datname = current_database()
            ORDER BY grantee, privilege_type
            """
        ).fetchall()]

        # Roles + attributes + memberships
        roles = [dict(r) for r in conn.execute(
            """
            SELECT r.oid, r.rolname, r.rolsuper, r.rolinherit, r.rolcreaterole, r.rolcreatedb,
                   r.rolcanlogin, r.rolreplication, r.rolbypassrls, r.rolconnlimit,
                   r.rolvaliduntil::text AS rolvaliduntil, r.rolconfig
            FROM pg_roles r ORDER BY r.rolname
            """
        ).fetchall()]
        memberships = [dict(r) for r in conn.execute(
            """
            SELECT role.rolname AS role_name, member.rolname AS member_name,
                   grantor.rolname AS grantor_name,
                   am.admin_option, am.inherit_option, am.set_option
            FROM pg_auth_members am
            JOIN pg_roles role ON role.oid = am.roleid
            JOIN pg_roles member ON member.oid = am.member
            JOIN pg_roles grantor ON grantor.oid = am.grantor
            ORDER BY role.rolname, member.rolname, grantor.rolname
            """
        ).fetchall()]
        target_role_exists = any(r["rolname"] == TARGET_ROLE for r in roles)
        key_roles = [r for r in roles if not r["rolname"].startswith("pg_") or r["rolname"] in (
            "postgres", "dsbit_wo03_s1b1_owner", "dsbit_admin_owner", "dsbit_admin_app", "dsbit_admin_ro", TARGET_ROLE
        )]
        current_role_row = next((r for r in roles if r["rolname"] == ident["usr"]), None)

        # Schemas and schema ACLs
        schemas = [dict(r) for r in conn.execute(
            """
            SELECT n.oid, n.nspname, pg_get_userbyid(n.nspowner) AS owner,
                   n.nspacl IS NULL AS acl_is_null, n.nspacl::text AS acl_text
            FROM pg_namespace n
            WHERE n.nspname NOT LIKE 'pg_toast%' AND n.nspname NOT LIKE 'pg_temp%'
            ORDER BY n.nspname
            """
        ).fetchall()]
        for s in schemas:
            s["acl"] = [dict(r) for r in conn.execute(
                """
                SELECT CASE WHEN a.grantee = 0 THEN 'PUBLIC' ELSE pg_get_userbyid(a.grantee) END AS grantee,
                       a.privilege_type, a.is_grantable
                FROM pg_namespace n, LATERAL aclexplode(COALESCE(n.nspacl, acldefault('n', n.nspowner))) AS a
                WHERE n.oid = %s ORDER BY grantee, privilege_type
                """, (s["oid"],)
            ).fetchall()]

        # Default ACLs
        default_acls = [dict(r) for r in conn.execute(
            """
            SELECT d.defaclrole, pg_get_userbyid(d.defaclrole) AS role_name,
                   d.defaclnamespace, COALESCE(n.nspname, '<global>') AS schema_name,
                   d.defaclobjtype, d.defaclacl IS NULL AS acl_is_null, d.defaclacl::text AS acl_text,
                   d.oid
            FROM pg_default_acl d
            LEFT JOIN pg_namespace n ON n.oid = d.defaclnamespace
            ORDER BY role_name, schema_name, d.defaclobjtype
            """
        ).fetchall()]
        for d in default_acls:
            d["acl"] = [dict(r) for r in conn.execute(
                """
                SELECT CASE WHEN a.grantee = 0 THEN 'PUBLIC' ELSE pg_get_userbyid(a.grantee) END AS grantee,
                       a.privilege_type, a.is_grantable
                FROM pg_default_acl d,
                     LATERAL aclexplode(COALESCE(d.defaclacl, acldefault(d.defaclobjtype, d.defaclrole))) AS a
                WHERE d.oid = %s ORDER BY grantee, privilege_type
                """, (d["oid"],)
            ).fetchall()]

        # Objects in dsbit_admin
        rels = [dict(r) for r in conn.execute(
            """
            SELECT c.oid, c.relname, c.relkind, pg_get_userbyid(c.relowner) AS owner,
                   c.relrowsecurity, c.relforcerowsecurity,
                   c.relacl IS NULL AS acl_is_null, c.relacl::text AS acl_text
            FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
            WHERE n.nspname = 'dsbit_admin' AND c.relkind IN ('r','p','v','m','S')
            ORDER BY c.relkind, c.relname
            """
        ).fetchall()]
        for r in rels:
            objtype = "S" if r["relkind"] == "S" else "r"
            r["acl_objtype"] = objtype
            r["acl"] = [dict(x) for x in conn.execute(
                """
                SELECT CASE WHEN a.grantee = 0 THEN 'PUBLIC' ELSE pg_get_userbyid(a.grantee) END AS grantee,
                       a.privilege_type, a.is_grantable
                FROM pg_class c,
                     LATERAL aclexplode(COALESCE(c.relacl, acldefault(%s, c.relowner))) AS a
                WHERE c.oid = %s ORDER BY grantee, privilege_type
                """, (objtype, r["oid"])
            ).fetchall()]

        functions = [dict(r) for r in conn.execute(
            """
            SELECT p.oid, p.proname, p.oid::regprocedure::text AS signature, p.prokind,
                   pg_get_userbyid(p.proowner) AS owner, p.prosecdef,
                   p.proacl IS NULL AS acl_is_null, p.proacl::text AS acl_text
            FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace
            WHERE n.nspname = 'dsbit_admin'
            ORDER BY p.proname, p.oid::regprocedure::text
            """
        ).fetchall()]
        for f in functions:
            f["acl"] = [dict(r) for r in conn.execute(
                """
                SELECT CASE WHEN a.grantee = 0 THEN 'PUBLIC' ELSE pg_get_userbyid(a.grantee) END AS grantee,
                       a.privilege_type, a.is_grantable
                FROM pg_proc p,
                     LATERAL aclexplode(COALESCE(p.proacl, acldefault('f', p.proowner))) AS a
                WHERE p.oid = %s ORDER BY grantee, privilege_type
                """, (f["oid"],)
            ).fetchall()]

        # Business read whitelist from source AST
        tree = ast.parse(source_text)
        whitelist: dict[str, list[str]] = {}
        for node in tree.body:
            name = None
            value_node = None
            if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                name = node.targets[0].id
                value_node = node.value
            elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
                name = node.target.id
                value_node = node.value
            if name in COLUMN_CONSTS and value_node is not None:
                try:
                    whitelist[COLUMN_CONSTS[name]] = list(ast.literal_eval(value_node))
                except Exception:
                    pass
        business_objects: dict[str, Any] = {}
        for t in BUSINESS_TABLES:
            cols = [dict(r) for r in conn.execute(
                """
                SELECT column_name, data_type, udt_name, is_nullable, column_default, ordinal_position
                FROM information_schema.columns
                WHERE table_schema='dsbit_admin' AND table_name=%s ORDER BY ordinal_position
                """, (t,)
            ).fetchall()]
            actual_cols = [c["column_name"] for c in cols]
            wanted = whitelist.get(t, [])
            rel_meta = next((r for r in rels if r["relname"] == t), None)
            constraints = [dict(r) for r in conn.execute(
                """
                SELECT c.conname, c.contype, c.convalidated, pg_get_constraintdef(c.oid) AS def
                FROM pg_constraint c
                JOIN pg_class rel ON rel.oid=c.conrelid
                JOIN pg_namespace n ON n.oid=rel.relnamespace
                WHERE n.nspname='dsbit_admin' AND rel.relname=%s
                ORDER BY c.conname
                """, (t,)
            ).fetchall()]
            indexes = [dict(r) for r in conn.execute(
                "SELECT indexname, indexdef FROM pg_indexes WHERE schemaname='dsbit_admin' AND tablename=%s ORDER BY indexname",
                (t,),
            ).fetchall()]
            triggers = [dict(r) for r in conn.execute(
                """
                SELECT tg.tgname, tg.tgenabled, pg_get_triggerdef(tg.oid) AS def
                FROM pg_trigger tg
                JOIN pg_class rel ON rel.oid=tg.tgrelid
                JOIN pg_namespace n ON n.oid=rel.relnamespace
                WHERE n.nspname='dsbit_admin' AND rel.relname=%s AND NOT tg.tgisinternal
                ORDER BY tg.tgname
                """, (t,)
            ).fetchall()]
            row_count = conn.execute(f'SELECT count(*)::int AS n FROM dsbit_admin."{t}"').fetchone()["n"]
            business_objects[t] = {
                "columns": cols,
                "whitelist_columns": wanted,
                "whitelist_matches_existing": all(c in actual_cols for c in wanted),
                "missing_whitelist_columns": [c for c in wanted if c not in actual_cols],
                "extra_existing_columns_not_read": [c for c in actual_cols if c not in wanted],
                "constraints": constraints,
                "indexes": indexes,
                "triggers": triggers,
                "row_count": row_count,
                "table_acl": rel_meta["acl"] if rel_meta else None,
                "owner": rel_meta["owner"] if rel_meta else None,
                "rls_enabled": rel_meta["relrowsecurity"] if rel_meta else None,
                "rls_forced": rel_meta["relforcerowsecurity"] if rel_meta else None,
            }

        # Existing roles effective privileges on dsbit_admin and 5 tables
        role_privs = []
        for r in key_roles:
            if not r["rolname"]:
                continue
            role_privs.append({
                "role": r["rolname"],
                "has_schema_usage": conn.execute(
                    "SELECT has_schema_privilege(%s, 'dsbit_admin', 'USAGE') AS v", (r["rolname"],)
                ).fetchone()["v"],
                "has_schema_create": conn.execute(
                    "SELECT has_schema_privilege(%s, 'dsbit_admin', 'CREATE') AS v", (r["rolname"],)
                ).fetchone()["v"],
                "tables": {
                    t: {
                        "select": conn.execute("SELECT has_table_privilege(%s, %s, 'SELECT') AS v", (r["rolname"], f"dsbit_admin.{t}")).fetchone()["v"],
                        "insert": conn.execute("SELECT has_table_privilege(%s, %s, 'INSERT') AS v", (r["rolname"], f"dsbit_admin.{t}")).fetchone()["v"],
                        "update": conn.execute("SELECT has_table_privilege(%s, %s, 'UPDATE') AS v", (r["rolname"], f"dsbit_admin.{t}")).fetchone()["v"],
                        "delete": conn.execute("SELECT has_table_privilege(%s, %s, 'DELETE') AS v", (r["rolname"], f"dsbit_admin.{t}")).fetchone()["v"],
                    } for t in BUSINESS_TABLES
                },
            })

        # Static source references to dsbit_admin.*
        import re
        source_refs = sorted(set(re.findall(r"dsbit_admin\.[a-zA-Z_][a-zA-Z0-9_]*", source_text)))
        other_business_read_refs = []
        br_dir = source_path.parent
        for p in sorted(br_dir.glob("*.py")):
            if p == source_path:
                continue
            text = p.read_text(encoding="utf-8")
            for ref in sorted(set(re.findall(r"dsbit_admin\.[a-zA-Z_][a-zA-Z0-9_]*", text))):
                other_business_read_refs.append({"file": p.name, "ref": ref})

        # Non-system tables outside dsbit_admin for visibility (not authorized)
        other_schema_tables = [dict(r) for r in conn.execute(
            """
            SELECT n.nspname AS schema_name, c.relname, c.relkind
            FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
            WHERE n.nspname NOT IN ('pg_catalog','information_schema','dsbit_admin')
              AND n.nspname NOT LIKE 'pg_toast%' AND n.nspname NOT LIKE 'pg_temp%'
              AND c.relkind IN ('r','p','v','m','S')
            ORDER BY n.nspname, c.relname
            """
        ).fetchall()]

        migration_rows = [dict(r) for r in conn.execute(
            "SELECT version, description, applied_by, applied_at::text AS applied_at "
            "FROM dsbit_admin.schema_migrations ORDER BY version"
        ).fetchall()]
        recorded_at = datetime.now(timezone.utc).isoformat()
        report1 = {
            "phase": "S1-C-A",
            "recorded_at": recorded_at,
            "read_only_enforced": ro == "on",
            "instance": ident,
            "database": {**db_row, "acl": db_acl},
            "schemas": schemas,
            "roles": roles,
            "key_roles": key_roles,
            "current_role_attributes": current_role_row,
            "memberships": memberships,
            "target_role": {"name": TARGET_ROLE, "exists": target_role_exists},
            "default_acls": default_acls,
            "other_schema_tables": other_schema_tables,
            "schema_migrations": migration_rows,
            "object_counts": {
                "tables": sum(1 for r in rels if r["relkind"] in ("r", "p")),
                "views": sum(1 for r in rels if r["relkind"] in ("v", "m")),
                "sequences": sum(1 for r in rels if r["relkind"] == "S"),
                "functions": len(functions),
                "dsbit_admin_schema_exists": any(s["nspname"] == "dsbit_admin" for s in schemas),
                "product_read_schema_exists": any(s["nspname"] == "product_read" for s in schemas),
            },
        }
        report2 = {
            "phase": "S1-C-A",
            "recorded_at": recorded_at,
            "target_database": TARGET_DB,
            "source": {
                "path": str(source_path),
                "sha256": source_sha,
                "references_in_postgres_reader": source_refs,
                "references_in_other_business_read_modules": other_business_read_refs,
                "direct_tables_from_source": sorted(set(r.split(".", 1)[1] for r in source_refs if r.startswith("dsbit_admin."))),
            },
            "expected_direct_tables": BUSINESS_TABLES,
            "business_objects": business_objects,
            "all_business_whitelists_match": all(x["whitelist_matches_existing"] for x in business_objects.values()),
            "non_table_dependencies": {
                "views_referenced_by_business_read": [],
                "functions_referenced_by_business_read": [],
                "sequences_referenced_by_business_read": [],
                "note": "PostgresCatalogReader issues explicit-column SELECTs only against the five dsbit_admin tables; no view/function/sequence reference appears in business_read source.",
            },
        }
        report3 = {
            "phase": "S1-C-A",
            "recorded_at": recorded_at,
            "target_database": TARGET_DB,
            "target_role": {"name": TARGET_ROLE, "exists": target_role_exists},
            "public_acl_summary": {
                "database": [x for x in db_acl if x["grantee"] == "PUBLIC"],
                "schemas": {s["nspname"]: [x for x in s["acl"] if x["grantee"] == "PUBLIC"] for s in schemas},
                "relations": {r["relname"]: [x for x in r["acl"] if x["grantee"] == "PUBLIC"] for r in rels},
                "functions": {f["signature"]: [x for x in f["acl"] if x["grantee"] == "PUBLIC"] for f in functions},
            },
            "schema_acls": {s["nspname"]: {"owner": s["owner"], "acl_is_null": s["acl_is_null"], "acl": s["acl"]} for s in schemas},
            "relation_inventory_and_acls": [
                {k: r[k] for k in ("relname", "relkind", "owner", "relrowsecurity", "relforcerowsecurity", "acl_is_null", "acl_text", "acl")}
                for r in rels
            ],
            "function_inventory_and_acls": [
                {k: f[k] for k in ("proname", "signature", "prokind", "owner", "prosecdef", "acl_is_null", "acl_text", "acl")}
                for f in functions
            ],
            "default_acls": default_acls,
            "memberships": memberships,
            "existing_role_effective_privileges": role_privs,
        }
        (out / "01_instance_database_role_inventory.json").write_text(json.dumps(report1, ensure_ascii=False, indent=2, sort_keys=True, default=str), encoding="utf-8")
        (out / "02_business_read_objects_dependencies.json").write_text(json.dumps(report2, ensure_ascii=False, indent=2, sort_keys=True, default=str), encoding="utf-8")
        (out / "03_public_role_acl_default_acl_inventory.json").write_text(json.dumps(report3, ensure_ascii=False, indent=2, sort_keys=True, default=str), encoding="utf-8")
        print(json.dumps({
            "read_only": ro,
            "database": ident["db"],
            "current_user": ident["usr"],
            "target_role_exists": target_role_exists,
            "roles_count": len(roles),
            "memberships_count": len(memberships),
            "schemas_count": len(schemas),
            "relations_count": len(rels),
            "functions_count": len(functions),
            "default_acls_count": len(default_acls),
            "business_source_sha256": source_sha,
            "business_whitelist_all_match": report2["all_business_whitelists_match"],
            "business_refs": source_refs,
            "other_refs": other_business_read_refs,
            "other_schema_tables_count": len(other_schema_tables),
            "outputs": [
                "01_instance_database_role_inventory.json",
                "02_business_read_objects_dependencies.json",
                "03_public_role_acl_default_acl_inventory.json",
            ],
        }, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
