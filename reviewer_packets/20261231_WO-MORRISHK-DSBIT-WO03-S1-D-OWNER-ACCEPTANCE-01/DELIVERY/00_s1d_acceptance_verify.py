"""S1-D Owner Acceptance materials — read-only reconciliation verification.

Only reads files and Git metadata. Does not connect to any database, execute SQL,
rerun tests, or modify evidence/source repositories.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REVIEW_REPO = Path(r"E:\workspace\.scratch\morrishk-dsbit-wo03-s1-d-owner-acceptance-review")
PACKETS_ROOT = REVIEW_REPO / "reviewer_packets"

WORK_ORDER_EXPECTED_S1D_PACKET = "20261231_WO-MORRISHK-DSBIT-WO03-S1-D-EVIDENCE-01"
ACTUAL_S1D_PACKET = "20261231_WO-MORRISHK-DSBIT-WO03-S1-D_READONLY_EVIDENCE_PACKAGE"

CHAIN = [
    ("S1-A R2", "3935eb23ddd4a2844283f6ac516c38ccbf6db2e4", "316bd8ecaea396646564a29e55ce8932a39ef7e1", "20261231_WO-MORRISHK-DSBIT-WO03-S1-A"),
    ("S1-A R3", "6bb43af78112d535c6e488dd9130abbb958e9a3f", "3935eb23ddd4a2844283f6ac516c38ccbf6db2e4", "20261231_WO-MORRISHK-DSBIT-WO03-S1-A-R3"),
    ("S1-A R3 manual sync", "2715a21b9f5b111a6bffcc65cdca8a7073d1805b", "6bb43af78112d535c6e488dd9130abbb958e9a3f", "20261231_WO-MORRISHK-DSBIT-WO03-S1-A-R3-MANUAL-SYNC"),
    ("S1-B2", "d973166fb448940b71e3f2f9d01a41dc813a2c10", "2715a21b9f5b111a6bffcc65cdca8a7073d1805b", "20261231_WO-MORRISHK-DSBIT-WO03-S1-B2"),
    ("S1-B2 LR-A", "7a7032223c16234a1f0dde0c7ab5bb3d63094254", "d973166fb448940b71e3f2f9d01a41dc813a2c10", "20261231_WO-MORRISHK-DSBIT-WO03-S1-B2-LR-A"),
    ("S1-B2 LR-B", "48b97db5c35a9e44265b95e74c2a85e0539f05cf", "7a7032223c16234a1f0dde0c7ab5bb3d63094254", "20261231_WO-MORRISHK-DSBIT-WO03-S1-B2-LR-B"),
    ("S1-C-A original", "8dd690f7d60d31149cd11a2281d612296d68b71d", "48b97db5c35a9e44265b95e74c2a85e0539f05cf", "20261231_WO-MORRISHK-DSBIT-WO03-S1-C-A"),
    ("S1-C-A REV1", "1138ca6a00d11b44ff602488207ef4c62ce348c2", "8dd690f7d60d31149cd11a2281d612296d68b71d", "20261231_WO-MORRISHK-DSBIT-WO03-S1-C-A-REV1"),
    ("S1-C-A REV2", "e271510d32a8017589518cf423408b3b1628880a", "1138ca6a00d11b44ff602488207ef4c62ce348c2", "20261231_WO-MORRISHK-DSBIT-WO03-S1-C-A-REV2"),
    ("S1-D evidence package", "cd160fac4a1141f55d6acc83a8fed9492168db8d", "e271510d32a8017589518cf423408b3b1628880a", ACTUAL_S1D_PACKET),
]

LOCAL_SETS = [
    ("S1-A R3 local delivery", Path(r"E:\workspace\.scratch\wo-morrishk-dsbit-wo03-s1a-delivery-r3"), "SHA256SUMS"),
    ("S1-B1 local delivery", Path(r"E:\workspace\.scratch\wo-morrishk-dsbit-wo03-s1b1-delivery-01"), "SHA256SUMS.txt"),
    ("S1-B2 local delivery", Path(r"E:\workspace\.scratch\wo-morrishk-dsbit-wo03-s1b2-delivery-01"), "09_SHA256SUMS.txt"),
    ("S1-B2 Ledger EXECUTION_01", Path(r"E:\workspace\.scratch\wo-morrishk-dsbit-wo03-s1b2-ledger-registration-01\EXECUTION_01"), "10_SHA256SUMS.txt"),
    ("S1-C-A original evidence", Path(r"E:\workspace\.scratch\wo-morrishk-dsbit-wo03-s1c-readonly-role-acl-01\S1_C_A_EVIDENCE"), "12_SHA256SUMS.txt"),
    ("S1-C-A supplement 01", Path(r"E:\workspace\.scratch\wo-morrishk-dsbit-wo03-s1c-readonly-role-acl-01\S1_C_A_SUPPLEMENT_01"), "12_SHA256SUMS.txt"),
    ("S1-C-A supplement 02", Path(r"E:\workspace\.scratch\wo-morrishk-dsbit-wo03-s1c-readonly-role-acl-01\S1_C_A_SUPPLEMENT_02"), "08_SHA256SUMS.txt"),
]


def git(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True, encoding="utf-8").strip()


def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_manifest(base: Path, manifest_name: str) -> dict[str, Any]:
    mf = base / manifest_name
    if not mf.exists():
        return {"manifest": manifest_name, "exists": False, "entries": 0, "ok": 0, "all_ok": False, "bad": [{"error": "manifest missing"}]}
    entries = []
    for line in mf.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split("  ", 1)
        if len(parts) != 2:
            entries.append({"line": line, "ok": False, "error": "unparseable"})
            continue
        expected, rel = parts[0].strip(), parts[1].strip()
        target = base / rel
        if not target.is_file():
            entries.append({"file": rel, "ok": False, "error": "missing"})
            continue
        actual = file_sha(target)
        entries.append({"file": rel, "ok": actual == expected})
    bad = [e for e in entries if not e.get("ok")]
    return {"manifest": manifest_name, "exists": True, "entries": len(entries), "ok": len(entries) - len(bad), "bad": bad, "all_ok": len(bad) == 0}


def main() -> int:
    chain_results = []
    chain_ok = True
    for label, commit, expected_parent, packet_name in CHAIN:
        parent = git(REVIEW_REPO, "log", "-1", "--format=%P", commit)
        subject = git(REVIEW_REPO, "log", "-1", "--format=%s", commit)
        diff = git(REVIEW_REPO, "diff", "--name-status", parent, commit) if parent else ""
        lines = [x for x in diff.splitlines() if x.strip()]
        status_counts: dict[str, int] = {}
        for x in lines:
            s = x.split("\t", 1)[0][0]
            status_counts[s] = status_counts.get(s, 0) + 1
        pkt = PACKETS_ROOT / packet_name
        file_count = sum(1 for p in pkt.rglob("*") if p.is_file()) if pkt.exists() else 0
        root_manifest = verify_manifest(pkt, "SHA256SUMS.txt") if pkt.exists() else {"exists": False, "all_ok": False}
        parent_ok = parent == expected_parent
        added_only = status_counts.get("A", 0) == len(lines)
        if not (parent_ok and added_only and root_manifest.get("all_ok")):
            chain_ok = False
        chain_results.append({
            "label": label,
            "commit": commit,
            "parent": parent,
            "expected_parent": expected_parent,
            "parent_matches": parent_ok,
            "subject": subject,
            "diff_file_count": len(lines),
            "diff_status_counts": status_counts,
            "added_only": added_only,
            "packet_path": f"reviewer_packets/{packet_name}",
            "packet_exists": pkt.exists(),
            "packet_file_count": file_count,
            "root_manifest": root_manifest,
        })

    actual_s1d = PACKETS_ROOT / ACTUAL_S1D_PACKET
    expected_s1d = PACKETS_ROOT / WORK_ORDER_EXPECTED_S1D_PACKET

    s1d_commit = "cd160fac4a1141f55d6acc83a8fed9492168db8d"
    s1d_parent = git(REVIEW_REPO, "log", "-1", "--format=%P", s1d_commit)
    s1d_diff = [x for x in git(REVIEW_REPO, "diff", "--name-status", s1d_parent, s1d_commit).splitlines() if x.strip()]
    s1d_status_counts: dict[str, int] = {}
    for x in s1d_diff:
        s = x.split("\t", 1)[0][0]
        s1d_status_counts[s] = s1d_status_counts.get(s, 0) + 1

    delivery_dir = actual_s1d / "DELIVERY"
    local_sets = []
    for label, path, manifest in LOCAL_SETS:
        file_count = sum(1 for p in path.rglob("*") if p.is_file()) if path.exists() else 0
        local_sets.append({
            "label": label,
            "path": str(path),
            "file_count": file_count,
            "manifest_check": verify_manifest(path, manifest),
        })

    acceptance_record = Path(r"E:\workspace\.scratch\wo-morrishk-dsbit-wo03-s1c-readonly-role-acl-01\OWNER_ACCEPTANCE_RECORD.md")
    acceptance_text = acceptance_record.read_text(encoding="utf-8") if acceptance_record.exists() else ""
    acceptance_record_info = {
        "path": str(acceptance_record),
        "exists": acceptance_record.exists(),
        "sha256": file_sha(acceptance_record) if acceptance_record.exists() else None,
        "states_owner_accepted_with_disclosure": "OWNER_ACCEPTED_WITH_DISCLOSURE" in acceptance_text,
        "states_s1_c_b_not_granted_or_held": "NOT_GRANTED / HELD_AUTH_PRECONDITION" in acceptance_text,
        "mentions_pgpassfile_gap": "PGPASSFILE" in acceptance_text,
        "mentions_show_hba_file_gap": "SHOW hba_file" in acceptance_text,
        "mentions_pg_hba_file_rules_denial": "pg_hba_file_rules" in acceptance_text,
        "mentions_s1_d_not_stage_acceptance": "不等于阶段验收" in acceptance_text,
    }

    s1d_packet_root_manifest = verify_manifest(actual_s1d, "SHA256SUMS.txt")
    s1d_packet_delivery_manifest = verify_manifest(delivery_dir, "08_SHA256SUMS.txt")
    old_s1c_a_note = delivery_dir / "00_S1C_A_ACCEPTANCE_STATUS_NOTE.md"
    old_note_text = old_s1c_a_note.read_text(encoding="utf-8") if old_s1c_a_note.exists() else ""
    old_s1d_boundary = delivery_dir / "07_s1d_boundary_report.md"
    old_boundary_text = old_s1d_boundary.read_text(encoding="utf-8") if old_s1d_boundary.exists() else ""

    report = {
        "work_order": "WO-MORRISHK-DSBIT-WO03-S1-D-OWNER-ACCEPTANCE-01",
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "review_repo": str(REVIEW_REPO),
        "review_branch_base_commit": s1d_commit,
        "work_order_reference": {
            "expected_s1d_packet_path": f"reviewer_packets/{WORK_ORDER_EXPECTED_S1D_PACKET}",
            "expected_s1d_packet_exists": expected_s1d.exists(),
            "actual_s1d_packet_path": f"reviewer_packets/{ACTUAL_S1D_PACKET}",
            "actual_s1d_packet_exists": actual_s1d.exists(),
            "path_mismatch": expected_s1d.exists() != actual_s1d.exists() or WORK_ORDER_EXPECTED_S1D_PACKET != ACTUAL_S1D_PACKET,
        },
        "s1d_commit": {
            "commit": s1d_commit,
            "parent": s1d_parent,
            "expected_parent": "e271510d32a8017589518cf423408b3b1628880a",
            "parent_matches": s1d_parent == "e271510d32a8017589518cf423408b3b1628880a",
            "diff_file_count": len(s1d_diff),
            "diff_status_counts": s1d_status_counts,
            "only_added": set(s1d_status_counts.keys()) == {"A"},
            "packet_file_count": sum(1 for p in actual_s1d.rglob("*") if p.is_file()),
            "root_manifest": s1d_packet_root_manifest,
            "delivery_manifest_08": s1d_packet_delivery_manifest,
        },
        "historical_s1d_packet_snapshot": {
            "s1_c_a_note_exists": old_s1c_a_note.exists(),
            "s1_c_a_note_states_pending": "COMPLETED_PENDING_OWNER_ACCEPTANCE" in old_note_text,
            "s1_c_a_note_states_not_self_declared": "未自行登记" in old_note_text or "待 Owner" in old_note_text,
            "boundary_report_states_s1_d_not_granted": "S1-D: NOT_GRANTED" in old_boundary_text,
            "note": "Historic packet is frozen; later Owner acceptance record supersedes S1-C-A status without altering old packet.",
        },
        "chain": chain_results,
        "chain_all_ok": chain_ok,
        "local_evidence_sets": local_sets,
        "s1_c_a_owner_acceptance_record": acceptance_record_info,
        "boundary": {
            "database_connected": False,
            "sql_executed": False,
            "tests_or_db_validation_rerun": False,
            "source_or_db_modified": False,
            "existing_review_packets_modified": False,
            "stage_acceptance_self_declared": False,
        },
    }
    out = Path(__file__).resolve().parent / "01_s1d_acceptance_verification.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps({
        "chain_all_ok": chain_ok,
        "s1d_commit": report["s1d_commit"],
        "work_order_reference": report["work_order_reference"],
        "local_sets": [{"label": x["label"], "ok": x["manifest_check"].get("ok"), "entries": x["manifest_check"].get("entries"), "all_ok": x["manifest_check"].get("all_ok")} for x in local_sets],
        "acceptance_record": acceptance_record_info,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
