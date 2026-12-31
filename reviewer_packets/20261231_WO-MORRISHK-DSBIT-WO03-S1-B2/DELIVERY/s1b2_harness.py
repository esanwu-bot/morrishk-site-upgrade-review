"""S1-B1 isolated-DB PBK backfill execution harness.

Uses the accepted S1-A domain/store code unchanged via a test-only
PostgresDatabase subclass that points at the explicitly authorized isolated
database. Connects directly with psycopg; does not alter repository source.
"""
from __future__ import annotations

import argparse
import contextlib
import json
import os
import threading
import uuid
from datetime import datetime, timezone
from typing import Iterator

import psycopg
from psycopg.rows import dict_row

from dsbit_admin.db import PostgresDatabase
from dsbit_admin.postgres_store import PostgresAdminStore
from dsbit_admin.product_key import generate_product_business_key, is_valid_product_business_key
from dsbit_admin.tools.wo03_s1_backfill_pbk import plan_pbk_backfill, verify_pbk_set

DEFAULT_URL = "postgresql://dsbit_wo03_s1b1_owner@127.0.0.1:5432/dsbit_wo03_s1b1_test"


class IsolatedTestDatabase(PostgresDatabase):
    """Test-only wrapper preserving PostgresDatabase interface for SQL tests."""

    def __init__(self, database_url: str) -> None:
        if "/dsbit_wo03_s1b1_test" not in database_url:
            raise ValueError("isolated test harness refuses non-isolated target")
        self._database_url = database_url
        self._connect_timeout = 5
        self._local = threading.local()

    @contextlib.contextmanager
    def connection(self) -> Iterator[psycopg.Connection]:
        active = getattr(self._local, "conn", None)
        if active is not None and not active.closed:
            yield active
            return
        with psycopg.connect(self._database_url, connect_timeout=5, row_factory=dict_row) as conn:
            yield conn

    @contextlib.contextmanager
    def transaction(self) -> Iterator[psycopg.Connection]:
        active = getattr(self._local, "conn", None)
        if active is not None and not active.closed:
            with active.transaction():
                yield active
            return
        with psycopg.connect(self._database_url, connect_timeout=5, row_factory=dict_row) as conn:
            self._local.conn = conn
            try:
                with conn.transaction():
                    yield conn
            finally:
                self._local.conn = None


def audit_count(db: IsolatedTestDatabase) -> int:
    with db.connection() as conn:
        return int(conn.execute(
            "SELECT count(*) AS n FROM dsbit_admin.audit_events WHERE reason='S1_PBK_BACKFILL'"
        ).fetchone()["n"])


def add_audit(db: IsolatedTestDatabase, product_id: str, key: str) -> None:
    with db.connection() as conn:
        conn.execute(
            """
            INSERT INTO dsbit_admin.audit_events
                (audit_id, event_code, actor_id, actor_name, object_type, object_id, outcome,
                 reason, request_id, before_values, after_values, scope)
            VALUES (%s, 'PRODUCT_CHANGE', 's1-b1-backfill', 'WO-03 S1-B1 PBK backfill',
                    'product', %s, 'SUCCESS', 'S1_PBK_BACKFILL', 'WO03-S1-B1', %s::jsonb, %s::jsonb, 'default')
            """,
            (f"AUD-S1B1-PBK-{uuid.uuid4().hex[:16].upper()}", product_id,
             json.dumps({"product_business_key": None}),
             json.dumps({"product_business_key": key})),
        )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default=os.environ.get("S1B1_ISOLATED_DATABASE_URL", DEFAULT_URL))
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    db = IsolatedTestDatabase(args.url)
    with db.connection() as conn:
        ident = conn.execute("SELECT current_database() AS db, current_user AS usr").fetchone()
        if ident["db"] != "dsbit_wo03_s1b1_test" or ident["usr"] != "dsbit_wo03_s1b1_owner":
            raise SystemExit(f"REFUSED target: {ident}")
    store = PostgresAdminStore(db)
    before = [p.model_dump(mode="json") for p in store.list_products()]
    identities = [i.model_dump(mode="json") for i in store.list_identities()]
    legacy_values = {i.get("product_business_key") for i in identities if i.get("product_business_key") is not None}
    plan = plan_pbk_backfill(before)
    audit_before = audit_count(db)

    # Rollback proof: assign one NULL row + audit in nested tx, then roll back.
    rollback_target = plan[0]["product_id"] if plan else None
    rollback_key = generate_product_business_key()
    rollback_probe = {"executed": False, "rolled_back": False, "target": rollback_target}
    if rollback_target is not None:
        try:
            with store.transaction():
                with store.transaction():
                    store.assign_product_business_key_if_null(rollback_target, rollback_key)
                    add_audit(db, rollback_target, rollback_key)
                    raise RuntimeError("synthetic forced rollback for PBK backfill")
        except RuntimeError as exc:
            if str(exc) != "synthetic forced rollback for PBK backfill":
                raise
        after_probe = [p.model_dump(mode="json") for p in store.list_products()]
        probe_row = next(p for p in after_probe if p["product_id"] == rollback_target)
        rollback_probe["rolled_back"] = (
            probe_row.get("product_business_key") is None and audit_count(db) == audit_before
        )
        if not rollback_probe["rolled_back"]:
            raise SystemExit("ROLLBACK_PROBE_FAILED: scene preserved; FAILED_STOPPED")

    executed: list[dict[str, str]] = []
    if plan:
        with store.transaction():
            for action in plan:
                pid = action["product_id"]
                while True:
                    key = generate_product_business_key()
                    if key not in legacy_values:
                        break
                updated = store.assign_product_business_key_if_null(pid, key)
                if updated.product_business_key != key:
                    raise SystemExit(f"ASSIGN_MISMATCH for {pid}")
                add_audit(db, pid, key)
                executed.append({"product_id": pid, "product_business_key": key, "source": "csprng_not_derived"})

    after = [p.model_dump(mode="json") for p in store.list_products()]
    verification = verify_pbk_set(after)
    audit_after = audit_count(db)
    legacy_after = {i.product_business_key for i in store.list_identities() if i.product_business_key is not None}
    not_copied = all(e["product_business_key"] not in legacy_values for e in executed)
    report = {
        "target_database": "dsbit_wo03_s1b1_test",
        "dry_run_before": True,
        "planned": len(plan),
        "executed": len(executed),
        "assignments": executed,
        "rollback_probe": rollback_probe,
        "verification_after": verification,
        "audit_before": audit_before,
        "audit_after": audit_after,
        "audit_delta": audit_after - audit_before,
        "audit_complete": (audit_after - audit_before) == len(executed),
        "legacy_identity_values_unchanged": legacy_values == legacy_after,
        "legacy_identity_pbk_not_copied": not_copied,
        "legacy_identity_values": sorted(v for v in legacy_values if v is not None),
        "all_checks_ok": bool(
            verification["ok"] and not_copied and (audit_after - audit_before) == len(executed)
            and legacy_values == legacy_after and rollback_probe["rolled_back"]
        ),
        "recorded_at": datetime.now(timezone.utc).isoformat(),
    }
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2, sort_keys=True)
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if report["all_checks_ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
