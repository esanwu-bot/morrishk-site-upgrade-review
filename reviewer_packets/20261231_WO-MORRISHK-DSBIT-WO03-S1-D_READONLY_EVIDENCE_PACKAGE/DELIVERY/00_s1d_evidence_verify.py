"""S1-D read-only evidence inventory and hash verification.

Reads only local files and Git metadata (no database connections, no writes to
source/review repositories, no stage or authorization changes).
"""
from __future__ import annotations

import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REVIEW_REPO = Path(r"E:\workspace\.scratch\morrishk-dsbit-wo03-s1-c-a-rev2-review")
PACKETS = [
    ("S1-A R2", "20261231_WO-MORRISHK-DSBIT-WO03-S1-A", "review/20261231-wo-morrishk-dsbit-wo03-s1-a"),
    ("S1-A R3", "20261231_WO-MORRISHK-DSBIT-WO03-S1-A-R3", "review/20261231-wo-morrishk-dsbit-wo03-s1-a-r3"),
    ("S1-A R3 manual sync", "20261231_WO-MORRISHK-DSBIT-WO03-S1-A-R3-MANUAL-SYNC", "review/20261231-wo-morrishk-dsbit-wo03-s1-a-r3-manual-sync"),
    ("S1-B2", "20261231_WO-MORRISHK-DSBIT-WO03-S1-B2", "review/20261231-wo-morrishk-dsbit-wo03-s1-b2"),
    ("S1-B2 LR-A", "20261231_WO-MORRISHK-DSBIT-WO03-S1-B2-LR-A", "review/20261231-wo-morrishk-dsbit-wo03-s1-b2-lr-a"),
    ("S1-B2 LR-B", "20261231_WO-MORRISHK-DSBIT-WO03-S1-B2-LR-B", "review/20261231-wo-morrishk-dsbit-wo03-s1-b2-lr-b"),
    ("S1-C-A", "20261231_WO-MORRISHK-DSBIT-WO03-S1-C-A", "review/20261231-wo-morrishk-dsbit-wo03-s1-c-a"),
    ("S1-C-A REV1", "20261231_WO-MORRISHK-DSBIT-WO03-S1-C-A-REV1", "review/20261231-wo-morrishk-dsbit-wo03-s1-c-a-rev1"),
    ("S1-C-A REV2", "20261231_WO-MORRISHK-DSBIT-WO03-S1-C-A-REV2", "review/20261231-wo-morrishk-dsbit-wo03-s1-c-a-rev2"),
]

LOCAL_SETS = [
    ("S1-A R3 local delivery", Path(r"E:\workspace\.scratch\wo-morrishk-dsbit-wo03-s1a-delivery-r3"), "SHA256SUMS"),
    ("S1-B1 local delivery", Path(r"E:\workspace\.scratch\wo-morrishk-dsbit-wo03-s1b1-delivery-01"), "SHA256SUMS.txt"),
    ("S1-B2 local delivery", Path(r"E:\workspace\.scratch\wo-morrishk-dsbit-wo03-s1b2-delivery-01"), "09_SHA256SUMS.txt"),
    ("S1-B2 LR EXECUTION_01", Path(r"E:\workspace\.scratch\wo-morrishk-dsbit-wo03-s1b2-ledger-registration-01\EXECUTION_01"), "10_SHA256SUMS.txt"),
    ("S1-C-A original evidence", Path(r"E:\workspace\.scratch\wo-morrishk-dsbit-wo03-s1c-readonly-role-acl-01\S1_C_A_EVIDENCE"), "12_SHA256SUMS.txt"),
    ("S1-C-A supplement 01", Path(r"E:\workspace\.scratch\wo-morrishk-dsbit-wo03-s1c-readonly-role-acl-01\S1_C_A_SUPPLEMENT_01"), "12_SHA256SUMS.txt"),
    ("S1-C-A supplement 02", Path(r"E:\workspace\.scratch\wo-morrishk-dsbit-wo03-s1c-readonly-role-acl-01\S1_C_A_SUPPLEMENT_02"), "08_SHA256SUMS.txt"),
]


def git(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True, encoding="utf-8").strip()


def verify_manifest(base: Path, manifest: str) -> dict[str, Any]:
    mf = base / manifest
    entries = []
    if not mf.exists():
        return {"manifest": manifest, "exists": False, "entries": 0, "ok": 0, "bad": [{"error": "manifest missing"}], "all_ok": False}
    for line in mf.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split("  ", 1)
        if len(parts) != 2:
            parts = line.split(None, 1)
        if len(parts) != 2:
            entries.append({"line": line, "ok": False, "error": "unparseable"})
            continue
        expected, rel = parts[0].strip(), parts[1].strip()
        target = base / rel
        if not target.is_file():
            entries.append({"file": rel, "ok": False, "error": "missing"})
            continue
        actual = hashlib.sha256(target.read_bytes()).hexdigest()
        entries.append({"file": rel, "ok": actual == expected, "expected": expected, "actual": actual})
    bad = [e for e in entries if not e.get("ok")]
    return {
        "manifest": manifest,
        "exists": True,
        "entries": len(entries),
        "ok": len(entries) - len(bad),
        "bad": bad,
        "all_ok": len(bad) == 0,
    }


def main() -> int:
    out_dir = Path(r"E:\workspace\.scratch\wo-morrishk-dsbit-wo03-s1d-evidence-package-01")
    packets = []
    for label, name, branch in PACKETS:
        path = REVIEW_REPO / "reviewer_packets" / name
        head = git(REVIEW_REPO, "rev-parse", branch)
        parent = git(REVIEW_REPO, "log", "-1", "--format=%P", branch)
        subject = git(REVIEW_REPO, "log", "-1", "--format=%s", branch)
        diff = git(REVIEW_REPO, "diff", "--name-status", parent, head) if parent else ""
        diff_lines = [x for x in diff.splitlines() if x.strip()]
        file_count = sum(1 for p in path.rglob("*") if p.is_file()) if path.exists() else 0
        packets.append({
            "label": label,
            "packet": name,
            "branch": branch,
            "commit": head,
            "parent": parent,
            "subject": subject,
            "diff_file_count": len(diff_lines),
            "diff_status_counts": {s: sum(1 for x in diff_lines if x.startswith(s)) for s in sorted({x.split('\t', 1)[0][0] for x in diff_lines})},
            "packet_file_count": file_count,
            "root_manifest": verify_manifest(path, "SHA256SUMS.txt") if path.exists() else {"exists": False, "all_ok": False},
        })
    local_sets = []
    for label, path, manifest in LOCAL_SETS:
        file_count = sum(1 for p in path.rglob("*") if p.is_file()) if path.exists() else 0
        local_sets.append({
            "label": label,
            "path": str(path),
            "file_count": file_count,
            "manifest_check": verify_manifest(path, manifest),
        })
    src = Path(r"E:\workspace\.scratch\dsbit-admin-wo03-s1a")
    src_head = git(src, "rev-parse", "HEAD")
    src_parent = git(src, "log", "-1", "--format=%P", "HEAD")
    src_status = git(src, "status", "--short")
    report = {
        "phase": "S1-D-READONLY-EVIDENCE-PREP",
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "review_repo": str(REVIEW_REPO),
        "review_repo_head": git(REVIEW_REPO, "rev-parse", "HEAD"),
        "packets": packets,
        "local_evidence_sets": local_sets,
        "source_repo": {
            "path": str(src),
            "branch": git(src, "rev-parse", "--abbrev-ref", "HEAD"),
            "head": src_head,
            "parent": src_parent,
            "working_tree_clean": src_status == "",
            "status": src_status,
        },
        "boundary": {
            "database_connected": False,
            "sql_executed": False,
            "files_modified_in_source_or_review_repos": False,
            "stage_status_changed": False,
        },
    }
    out = out_dir / "01_s1d_evidence_inventory_and_hash_verification.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
