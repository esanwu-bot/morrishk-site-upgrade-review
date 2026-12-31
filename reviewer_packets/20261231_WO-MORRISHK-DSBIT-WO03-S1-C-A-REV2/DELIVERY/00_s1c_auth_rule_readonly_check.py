"""S1-C-A supplement 02: read-only applicable pg_hba authentication rule check.

Reads only database catalog/state in a transaction_read_only=on session and
reads local PostgreSQL configuration files without modifying them. Does not
connect to any other database, does not execute ALTER/GRANT/REVOKE/DDL/DML,
and does not reload or modify pg_hba.conf.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import psycopg
from psycopg.rows import dict_row

DEFAULT_HBA = r"D:\Program Files (x86)\PostgreSQL\16\data\pg_hba.conf"
DEFAULT_CONF = r"D:\Program Files (x86)\PostgreSQL\16\data\postgresql.conf"
DEFAULT_AUTO = r"D:\Program Files (x86)\PostgreSQL\16\data\postgresql.auto.conf"
HBA_RULE_TYPES = {
    "local",
    "host",
    "hostssl",
    "hostnossl",
    "hostgssenc",
    "hostnogssenc",
}
PASSWORDLESS_METHODS = {"trust", "peer"}


def strip_comment(line: str) -> str:
    in_quotes = False
    out = []
    for ch in line:
        if ch == '"':
            in_quotes = not in_quotes
        if ch == "#" and not in_quotes:
            break
        out.append(ch)
    return "".join(out).strip()


def parse_hba(path: Path) -> dict[str, Any]:
    raw = path.read_bytes()
    text = raw.decode("utf-8", errors="replace")
    active_lines: list[dict[str, Any]] = []
    includes: list[dict[str, Any]] = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        effective = strip_comment(line)
        if not effective:
            continue
        parts = effective.split()
        keyword = parts[0].lower()
        if keyword.startswith("include"):
            includes.append({"line_number": lineno, "raw": effective, "keyword": keyword})
            continue
        if keyword not in HBA_RULE_TYPES:
            active_lines.append({"line_number": lineno, "raw": effective, "parsed": None})
            continue
        rule: dict[str, Any] = {
            "line_number": lineno,
            "type": keyword,
            "database": parts[1] if len(parts) > 1 else None,
            "user": parts[2] if len(parts) > 2 else None,
            "raw": effective,
        }
        if keyword == "local":
            rule["method"] = parts[3] if len(parts) > 3 else None
            rule["options"] = parts[4:] if len(parts) > 4 else []
        else:
            rule["address"] = parts[3] if len(parts) > 3 else None
            rule["method"] = parts[4] if len(parts) > 4 else None
            rule["options"] = parts[5:] if len(parts) > 5 else []
        active_lines.append({"line_number": lineno, "raw": effective, "parsed": rule})
    return {
        "path": str(path),
        "size_bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "mtime_utc": datetime.fromtimestamp(path.stat().st_mtime, tz=timezone.utc).isoformat(),
        "includes": includes,
        "active_rules": active_lines,
    }


def parse_config_overrides(paths: list[Path]) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    for path in paths:
        if not path.exists():
            findings.append({"path": str(path), "exists": False, "active_directives": []})
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        active: list[dict[str, Any]] = []
        for lineno, line in enumerate(text.splitlines(), start=1):
            effective = strip_comment(line)
            if not effective:
                continue
            m = re.match(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=?\s*(.*)$", effective)
            if not m:
                continue
            key = m.group(1).lower()
            if key in {"hba_file", "include", "include_if_exists", "include_dir"}:
                active.append({"line_number": lineno, "directive": key, "value": m.group(2).strip()})
        findings.append({"path": str(path), "exists": True, "active_directives": active})
    return {
        "files": findings,
        "hba_file_override_present": any(
            d["directive"] == "hba_file" for f in findings for d in f["active_directives"]
        ),
        "include_directive_present": any(
            d["directive"].startswith("include") for f in findings for d in f["active_directives"]
        ),
    }


def first_matching_rule(
    rules: list[dict[str, Any]], rule_type: str, address: str | None, database: str, user: str
) -> dict[str, Any] | None:
    for item in rules:
        r = item.get("parsed")
        if not r or r["type"] not in (rule_type, "hostssl", "hostnossl", "hostgssenc", "hostnogssenc"):
            continue
        if rule_type != "local" and r.get("address") not in (address, address.replace("/32", "") if address else None):
            continue
        db_ok = r.get("database") in ("all", database)
        user_ok = r.get("user") in ("all", user)
        if db_ok and user_ok:
            return r
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--url",
        default=os.environ.get(
            "S1C_ISOLATED_DATABASE_URL",
            "postgresql://dsbit_wo03_s1b1_owner@127.0.0.1:5432/dsbit_wo03_s1b1_test",
        ),
    )
    ap.add_argument("--pg-hba-file", default=DEFAULT_HBA)
    ap.add_argument("--pg-config-file", default=DEFAULT_CONF)
    ap.add_argument("--pg-auto-conf-file", default=DEFAULT_AUTO)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    hba_path = Path(args.pg_hba_file)
    cfg_path = Path(args.pg_config_file)
    auto_path = Path(args.pg_auto_conf_file)

    with psycopg.connect(
        args.url,
        autocommit=True,
        row_factory=dict_row,
        options="-c default_transaction_read_only=on -c statement_timeout=5000 -c lock_timeout=2000",
    ) as conn:
        ro = conn.execute("SHOW transaction_read_only").fetchone()["transaction_read_only"]
        if ro != "on":
            raise SystemExit(f"REFUSED: transaction_read_only={ro}")
        ident = conn.execute(
            "SELECT current_database() AS db, current_user AS usr, session_user AS session_usr, "
            "inet_server_addr()::text AS server_addr, inet_server_port() AS port, "
            "current_setting('server_version') AS server_version, "
            "pg_postmaster_start_time()::text AS postmaster_start_time, "
            "pg_conf_load_time()::text AS conf_load_time"
        ).fetchone()
        if ident["db"] != "dsbit_wo03_s1b1_test" or ident["usr"] != "dsbit_wo03_s1b1_owner":
            raise SystemExit(f"REFUSED target: {ident}")
        try:
            view_rows = [
                dict(r)
                for r in conn.execute(
                    """
                    SELECT rule_number, file_name, line_number, type, database, user_name,
                           address, netmask, auth_method, options, error
                    FROM pg_hba_file_rules
                    ORDER BY line_number
                    """
                ).fetchall()
            ]
            view_state: dict[str, Any] = {"readable": True, "rows": view_rows, "error": None}
        except Exception as exc:  # psycopg.errors.InsufficientPrivilege expected
            view_state = {
                "readable": False,
                "rows": None,
                "error_type": type(exc).__name__,
                "error": str(exc),
            }

    hba = parse_hba(hba_path)
    overrides = parse_config_overrides([cfg_path, auto_path])
    rules = [x["parsed"] for x in hba["active_rules"] if x.get("parsed")]
    matched_tcp_v4 = first_matching_rule(
        hba["active_rules"], "host", "127.0.0.1/32", "dsbit_wo03_s1b1_test", "dsbit_business_read"
    )
    matched_tcp_v6 = first_matching_rule(
        hba["active_rules"], "host", "::1/128", "dsbit_wo03_s1b1_test", "dsbit_business_read"
    )
    matched_local = first_matching_rule(
        hba["active_rules"], "local", None, "dsbit_wo03_s1b1_test", "dsbit_business_read"
    )
    pgpass = Path(os.environ.get("APPDATA", "")) / "postgresql" / "pgpass.conf"
    url_has_embedded_password = bool(re.search(r"://[^/@:]+:[^/@]+@", args.url)) or "password=" in args.url
    password_sources = {
        "url_contains_embedded_password": url_has_embedded_password,
        "PGPASSWORD_env_set": bool(os.environ.get("PGPASSWORD")),
        "pgpass_file_exists": pgpass.exists(),
    }
    risk = {
        "target_role": "dsbit_business_read",
        "target_database": "dsbit_wo03_s1b1_test",
        "tcp_loopback_v4_first_match": matched_tcp_v4,
        "tcp_loopback_v6_first_match": matched_tcp_v6,
        "local_socket_first_match": matched_local,
        "passwordless_tcp_loopback_v4": bool(
            matched_tcp_v4 and matched_tcp_v4.get("method") in PASSWORDLESS_METHODS
        ),
        "passwordless_tcp_loopback_v6": bool(
            matched_tcp_v6 and matched_tcp_v6.get("method") in PASSWORDLESS_METHODS
        ),
        "passwordless_local_socket": bool(
            matched_local and matched_local.get("method") in PASSWORDLESS_METHODS
        ),
        "existing_connection_succeeded_without_password_source": all(
            not v for v in password_sources.values()
        ),
        "conclusion": (
            "PASSWORDLESS_TRUST_CONFIRMED_FOR_LOCAL_TCP"
            if matched_tcp_v4 and matched_tcp_v4.get("method") == "trust"
            else "CHECK_REQUIRED"
        ),
        "implication": (
            "A new LOGIN role with PASSWORD NULL would match the host all all 127.0.0.1/32 trust rule "
            "and could connect without a password to every database where it has CONNECT; all 8 "
            "non-template databases currently have effective PUBLIC CONNECT. Per targeted review, "
            "defer S1-C-B LOGIN-role execution until Owner decides the authentication scheme."
        ),
    }
    result = {
        "phase": "S1-C-A-SUPPLEMENT-02",
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "read_only_enforced": ro == "on",
        "identity": ident,
        "transaction_read_only": ro,
        "password_sources_checked": password_sources,
        "pg_hba_file": hba,
        "postgresql_config_override_check": overrides,
        "pg_hba_file_rules_catalog_view": view_state,
        "risk_assessment": risk,
        "boundary": {
            "other_databases_connected": False,
            "write_statements_executed": False,
            "pg_hba_modified": False,
            "reload_or_restart_executed": False,
            "role_created_or_modified": False,
        },
    }
    (out / "01_pg_hba_auth_rule_readonly_check.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True, default=str), encoding="utf-8"
    )
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

