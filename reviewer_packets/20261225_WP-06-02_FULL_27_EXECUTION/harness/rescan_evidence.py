from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

HARNESS_ROOT = Path(r"F:\DsBit-Validation\WP-06-02\harness")
if str(HARNESS_ROOT) not in sys.path:
    sys.path.insert(0, str(HARNESS_ROOT))
from wp06_common import (  # noqa: E402
    EVIDENCE_ROOT,
    WORK_ROOT,
    json_dump,
    sha256_file,
)

CASES = ["CR-01", "CR-02", "CR-03", "CR-04", "CR-05", "CR-06", "CF-01", "CF-02", "CF-03", "CF-04", "CF-05"]


def scan(case_id: str) -> dict:
    evidence_dir = EVIDENCE_ROOT / case_id
    work_dir = WORK_ROOT / case_id
    canary_prefix = ("CANARY_" + "SECRET_").encode("utf-8")
    token_prefix = ("SYNTH_TOKEN_" + "NEVER_REAL_").encode("utf-8")
    hits = {"canary_hits": 0, "token_hits": 0, "scanned_object_files": 0,
            "scanned_db_event_rows": 0, "scanned_evidence_files": 0, "scanned_runtime_lines": 0}

    def scan_bytes(data: bytes) -> None:
        hits["canary_hits"] += data.count(canary_prefix)
        hits["token_hits"] += data.count(token_prefix)

    obj_dir = work_dir / "objects"
    if obj_dir.exists():
        for p in sorted(obj_dir.rglob("*")):
            if p.is_file():
                hits["scanned_object_files"] += 1
                scan_bytes(p.read_bytes())
    db = work_dir / "acc.sqlite3"
    if db.exists():
        conn = sqlite3.connect(str(db))
        try:
            for (event_json,) in conn.execute("SELECT event_json FROM events"):
                if event_json is not None:
                    hits["scanned_db_event_rows"] += 1
                    scan_bytes(str(event_json).encode("utf-8"))
        finally:
            conn.close()
    for p in sorted(evidence_dir.rglob("*")):
        if p.is_file() and p.name not in {"sensitive_scan.json", "EVIDENCE_SHA256SUMS.txt"}:
            hits["scanned_evidence_files"] += 1
            scan_bytes(p.read_bytes())
    for log_name in ("stdout.log", "stdout.txt", "stderr.log", "stderr.txt", "commands.log"):
        p = evidence_dir / log_name
        if p.is_file():
            for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
                hits["scanned_runtime_lines"] += 1
                scan_bytes(line.encode("utf-8"))
    result = {
        "scope": "case work directory objects, SQLite events.event_json, case evidence reports/logs/exceptions, and captured stdout/stderr",
        **hits,
        "ok": hits["canary_hits"] == 0 and hits["token_hits"] == 0,
    }
    json_dump(evidence_dir / "sensitive_scan.json", result)
    files = sorted(p for p in evidence_dir.rglob("*") if p.is_file() and p.name != "EVIDENCE_SHA256SUMS.txt")
    files.sort(key=lambda p: p.relative_to(evidence_dir).as_posix().encode("ascii"))
    lines = [f"{sha256_file(p)}  {p.relative_to(evidence_dir).as_posix()}" for p in files]
    (evidence_dir / "EVIDENCE_SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    out = {}
    for cid in CASES:
        out[cid] = scan(cid)
        print(cid, json.dumps(out[cid], ensure_ascii=False))
    json_dump(EVIDENCE_ROOT / "BATCH1_SENSITIVE_SCAN_SUMMARY.json", out)