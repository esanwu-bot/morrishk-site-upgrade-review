"""S1-C-A supplement: read-only instance-level database CONNECT / PUBLIC ACL check.

Only SELECT/catalog reads; default_transaction_read_only=on. Does not repeat the
full S1-C-A object inventory.
"""
from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import psycopg
from psycopg.rows import dict_row


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default=os.environ.get("S1C_ISOLATED_DATABASE_URL", "postgresql://dsbit_wo03_s1b1_owner@127.0.0.1:5432/dsbit_wo03_s1b1_test"))
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)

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
            "current_setting('server_version') AS server_version, "
            "current_setting('server_version_num') AS server_version_num, version() AS version_string"
        ).fetchone()
        if ident["db"] != "dsbit_wo03_s1b1_test" or ident["usr"] != "dsbit_wo03_s1b1_owner":
            raise SystemExit(f"REFUSED target: {ident}")

        dbs = [dict(r) for r in conn.execute(
            """
            SELECT d.oid, d.datname, d.datdba, pg_get_userbyid(d.datdba) AS owner,
                   d.datistemplate, d.datallowconn, d.datconnlimit,
                   d.datacl IS NULL AS acl_is_null, d.datacl::text AS acl_text
            FROM pg_database d
            ORDER BY d.datname
            """
        ).fetchall()]
        for d in dbs:
            acl = [dict(r) for r in conn.execute(
                """
                SELECT CASE WHEN a.grantee = 0 THEN 'PUBLIC' ELSE pg_get_userbyid(a.grantee) END AS grantee,
                       a.privilege_type, a.is_grantable
                FROM pg_database d,
                     LATERAL aclexplode(COALESCE(d.datacl, acldefault('d', d.datdba))) AS a
                WHERE d.oid = %s
                ORDER BY grantee, privilege_type
                """, (d["oid"],)
            ).fetchall()]
            d["acl"] = acl
            public = [x for x in acl if x["grantee"] == "PUBLIC"]
            d["public_privileges"] = sorted(x["privilege_type"] for x in public)
            d["public_connect"] = any(x["privilege_type"] == "CONNECT" for x in public)
            d["public_temporary"] = any(x["privilege_type"] in ("TEMPORARY", "TEMP") for x in public)
            d["public_create"] = any(x["privilege_type"] == "CREATE" for x in public)
            d["effective_public_connect"] = bool(d["datallowconn"] and d["public_connect"])
            d["owner_privileges"] = sorted(x["privilege_type"] for x in acl if x["grantee"] == d["owner"])
            d["other_grantees"] = sorted({x["grantee"] for x in acl if x["grantee"] not in ("PUBLIC", d["owner"])})

        non_template = [d for d in dbs if not d["datistemplate"]]
        public_connect_dbs = [d for d in dbs if d["effective_public_connect"]]
        no_public_connect_dbs = [d for d in dbs if not d["effective_public_connect"]]
        report = {
            "phase": "S1-C-A-SUPPLEMENT-01",
            "recorded_at": datetime.now(timezone.utc).isoformat(),
            "read_only_enforced": ro == "on",
            "instance": ident,
            "database_count_total": len(dbs),
            "databases": dbs,
            "summary": {
                "total_databases": len(dbs),
                "non_template_databases": len(non_template),
                "effective_public_connect_databases": [d["datname"] for d in public_connect_dbs],
                "effective_public_connect_count": len(public_connect_dbs),
                "no_effective_public_connect_databases": [
                    {"datname": d["datname"], "datallowconn": d["datallowconn"], "public_connect": d["public_connect"],
                     "datistemplate": d["datistemplate"]}
                    for d in no_public_connect_dbs
                ],
                "public_temporary_databases": [d["datname"] for d in dbs if d["public_temporary"]],
                "public_create_databases": [d["datname"] for d in dbs if d["public_create"]],
                "datallowconn_false_databases": [d["datname"] for d in dbs if not d["datallowconn"]],
                "datacl_is_null_databases": [d["datname"] for d in dbs if d["acl_is_null"]],
                "databases_with_explicit_other_grantees": [
                    {"datname": d["datname"], "other_grantees": d["other_grantees"]}
                    for d in dbs if d["other_grantees"]
                ],
            },
        }
        (out / "01_instance_database_connect_public_acl_inventory.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True, default=str), encoding="utf-8"
        )
        print(json.dumps({
            "read_only": ro,
            "current_database": ident["db"],
            "current_user": ident["usr"],
            "recorded_at": report["recorded_at"],
            "summary": report["summary"],
            "databases": [
                {"datname": d["datname"], "owner": d["owner"], "datistemplate": d["datistemplate"],
                 "datallowconn": d["datallowconn"], "acl_is_null": d["acl_is_null"],
                 "public_privileges": d["public_privileges"], "effective_public_connect": d["effective_public_connect"],
                 "other_grantees": d["other_grantees"]}
                for d in dbs
            ],
        }, ensure_ascii=False, indent=2, sort_keys=True, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
