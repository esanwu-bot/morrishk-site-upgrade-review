"""Read-only catalog + data fingerprint for isolated DB before/after rollback refusal."""
from __future__ import annotations

import argparse
import hashlib
import json
import os

import psycopg
from psycopg.rows import dict_row

DEFAULT_URL = "postgresql://dsbit_wo03_s1b1_owner@127.0.0.1:5432/dsbit_wo03_s1b1_test"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default=os.environ.get("S1B1_ISOLATED_DATABASE_URL", DEFAULT_URL))
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    with psycopg.connect(args.url, row_factory=dict_row) as conn:
        ident = conn.execute("SELECT current_database() AS db, current_user AS usr").fetchone()
        if ident["db"] != "dsbit_wo03_s1b1_test" or ident["usr"] != "dsbit_wo03_s1b1_owner":
            raise SystemExit(f"REFUSED target: {ident}")
        catalog = {}
        catalog["columns"] = [dict(r) for r in conn.execute(
            "SELECT table_name, column_name, data_type, is_nullable, column_default, ordinal_position "
            "FROM information_schema.columns WHERE table_schema='dsbit_admin' "
            "ORDER BY table_name, ordinal_position"
        ).fetchall()]
        catalog["constraints"] = [dict(r) for r in conn.execute(
            "SELECT conname, contype, conrelid::regclass::text AS table_name, pg_get_constraintdef(oid) AS def "
            "FROM pg_constraint WHERE connamespace='dsbit_admin'::regnamespace ORDER BY conname"
        ).fetchall()]
        catalog["triggers"] = [dict(r) for r in conn.execute(
            "SELECT tgname, tgrelid::regclass::text AS table_name, tgenabled, pg_get_triggerdef(oid) AS def "
            "FROM pg_trigger WHERE NOT tgisinternal AND tgrelid::regclass::text LIKE 'dsbit_admin.%' ORDER BY tgname"
        ).fetchall()]
        catalog["indexes"] = [dict(r) for r in conn.execute(
            "SELECT tablename, indexname, indexdef FROM pg_indexes WHERE schemaname='dsbit_admin' "
            "ORDER BY tablename, indexname"
        ).fetchall()]
        catalog["views"] = [dict(r) for r in conn.execute(
            "SELECT table_name, view_definition FROM information_schema.views "
            "WHERE table_schema='dsbit_admin' ORDER BY table_name"
        ).fetchall()]
        catalog["functions"] = [dict(r) for r in conn.execute(
            "SELECT p.proname, pg_get_functiondef(p.oid) AS def FROM pg_proc p "
            "JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='dsbit_admin' ORDER BY p.proname"
        ).fetchall()]
        tables = [r["tablename"] for r in conn.execute(
            "SELECT tablename FROM pg_tables WHERE schemaname='dsbit_admin' ORDER BY tablename"
        ).fetchall()]
        data = {}
        for t in tables:
            row = conn.execute(
                f'SELECT count(*) AS n, md5(coalesce(string_agg(to_jsonb(x)::text, \'|\' ORDER BY to_jsonb(x)::text), \'\')) AS digest '
                f'FROM dsbit_admin."{t}" x'
            ).fetchone()
            data[t] = {"row_count": row["n"], "digest": row["digest"]}
    catalog_text = json.dumps(catalog, ensure_ascii=False, sort_keys=True, default=str)
    data_text = json.dumps(data, ensure_ascii=False, sort_keys=True, default=str)
    report = {
        "target_database": "dsbit_wo03_s1b1_test",
        "catalog_sha256": hashlib.sha256(catalog_text.encode("utf-8")).hexdigest(),
        "data_sha256": hashlib.sha256(data_text.encode("utf-8")).hexdigest(),
        "table_data": data,
        "catalog": catalog,
    }
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2, sort_keys=True, default=str)
    print(json.dumps({k: report[k] for k in ("target_database", "catalog_sha256", "data_sha256", "table_data")}, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
