from __future__ import annotations

import json
import os
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True

VERIFY_ROOT = Path(r"F:\DsBit-Validation\WP-06-02")
CONFIG_PATH = VERIFY_ROOT / "harness" / "config.json"
SOURCE_ROOT = VERIFY_ROOT / "src-a250c59"
if str(SOURCE_ROOT) not in sys.path:
    sys.path.insert(0, str(SOURCE_ROOT))
SRC_ROOT = SOURCE_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from icpdf.api.audit_store import AuditCommitCoordinator, LocalImmutableObjectStore


def main() -> int:
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    db_path = Path(cfg["database_path"])
    obj_root = Path(cfg["object_root"])
    if not db_path.resolve().is_relative_to(VERIFY_ROOT.resolve()):
        raise RuntimeError("db path escapes verify root")
    if not obj_root.resolve().is_relative_to(VERIFY_ROOT.resolve()):
        raise RuntimeError("object root escapes verify root")
    if db_path.exists() or obj_root.exists():
        raise RuntimeError("synthetic baseline target already exists; refusing to overwrite")

    db_path.parent.mkdir(parents=True, exist_ok=True)
    obj_root.mkdir(parents=True, exist_ok=True)

    store = LocalImmutableObjectStore(obj_root)
    coord = AuditCommitCoordinator(
        db_path,
        store,
        leader_id="synth-leader-baseline",
        lease_seconds=300.0,
        request_lease_seconds=300.0,
    )

    pre = coord.append_pre(
        idempotency_key="SYNTH-WP06-BASELINE-PRE-001",
        operation="product.read",
        correlation_id="SYNTH-WP06-BASELINE-001",
        caller_client_id="synth-caller-1",
        request_parameter_names=["document_id"],
        event_id="SYNTH-WP06-BASELINE-EVT-PRE-001",
    )
    term = coord.append_terminal(
        original_pre_seq=pre.seq,
        idempotency_key="SYNTH-WP06-BASELINE-TERM-001",
        operation="product.read",
        correlation_id="SYNTH-WP06-BASELINE-001",
        outcome="success",
        reason="ok",
        status_code=200,
        caller_client_id="synth-caller-1",
        request_parameter_names=["document_id"],
        terminal_status="SUCCESS",
        event_id="SYNTH-WP06-BASELINE-EVT-TERM-001",
    )

    report = coord.read_verify()
    report_dict = report.as_dict()
    if not report.ok:
        raise RuntimeError(f"baseline read_verify failed: {json.dumps(report_dict, ensure_ascii=False)}")
    if report.sequence_gaps != () or report.dangling_pre != ():
        raise RuntimeError("baseline invariants failed: sequence_gaps/dangling_pre not empty")
    if report.object_integrity_errors or report.manifest_integrity_errors or report.closure_integrity_errors:
        raise RuntimeError("baseline invariants failed: integrity errors present")

    # Checkpoint WAL so baseline DB is a self-contained consistent snapshot for copy.
    conn = sqlite3.connect(str(db_path), timeout=30.0)
    try:
        checkpoint = conn.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchall()
    finally:
        conn.close()

    summary = {
        "case_id": "VG0-SYNTHETIC-BASELINE",
        "created_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "commit": cfg["fixed_commit"],
        "db_path": str(db_path),
        "object_root": str(obj_root),
        "pre_seq": pre.seq,
        "terminal_seq": term.seq,
        "pre_object_key": pre.object_key,
        "terminal_object_key": term.object_key,
        "pre_object_sha256": pre.object_sha256,
        "terminal_object_sha256": term.object_sha256,
        "wal_checkpoint": [list(row) for row in checkpoint],
        "report": report_dict,
        "data_prefixes": {
            "document_id": "SYNTH-WP06-",
            "caller": "synth-caller-",
            "token": "SYNTH_TOKEN_NEVER_REAL_",
            "canary": "CANARY_SECRET_",
        },
    }
    summary_path = VERIFY_ROOT / "data" / "synthetic" / "baseline_summary.json"
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())