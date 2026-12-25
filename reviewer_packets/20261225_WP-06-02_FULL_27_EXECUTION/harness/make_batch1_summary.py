from __future__ import annotations

import csv
import hashlib
import json
import os
import sqlite3
import subprocess
import sys
from pathlib import Path

VERIFY_ROOT = Path(r"F:\DsBit-Validation\WP-06-02")
EVIDENCE = VERIFY_ROOT / "evidence"
HARNESS = VERIFY_ROOT / "harness"
SRC = VERIFY_ROOT / "src-a250c59"
CASES = ["CR-01", "CR-02", "CR-03", "CR-04", "CR-05", "CR-06", "CF-01", "CF-02", "CF-03", "CF-04", "CF-05"]
TITLES = {
    "CR-01": "T0 提交后、事件对象写入前强制终止（残留 OPEN intent）",
    "CR-02": "事件对象写入完成后、T1 提交前强制终止（孤儿对象与 CONTROL_ABORT 共存）",
    "CR-03": "T1 提交后、Manifest 物化前强制终止（PENDING manifest 从事务日志恢复）",
    "CR-04": "Manifest 对象已写入、SQLite 确认前强制终止（同哈希对象幂等确认）",
    "CR-05": "已提交 PRE 后请求进程强杀，过期前后两阶段恢复闭合",
    "CR-06": "崩溃恢复后的幂等重试与同键异载荷冲突（跨进程重启边界）",
    "CF-01": "单机多线程并发提交与同一 PRE 闭合竞争",
    "CF-02": "单机多进程共享本地 SQLite 与对象目录的跨进程并发（同 leader_id）",
    "CF-03": "不同 leader_id 租约互斥、到期接管与旧 leader fencing",
    "CF-04": "同 leader_id 跨 fencing epoch 接续旧 intent 的 T1 拒绝（FIX1 防护环境级复验）",
    "CF-05": "闭合竞争中的幂等重放、CONFLICT 记录与异常分支精确核验",
}
DOMAINS = {**{c: "VG-1 进程崩溃恢复" for c in CASES[:6]}, **{c: "VG-2 并发与 fencing" for c in CASES[6:]}}


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_case_sums(case_id: str) -> dict:
    d = EVIDENCE / case_id
    sums_path = d / "EVIDENCE_SHA256SUMS.txt"
    expected = {}
    for line in sums_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, rel = line.split("  ", 1)
        expected[rel] = digest
    actual_files = sorted(
        p.relative_to(d).as_posix() for p in d.rglob("*")
        if p.is_file() and p.name != "EVIDENCE_SHA256SUMS.txt"
    )
    mismatches = []
    for rel, digest in expected.items():
        p = d / rel
        if not p.is_file():
            mismatches.append({"path": rel, "problem": "missing"})
        elif sha256_file(p) != digest:
            mismatches.append({"path": rel, "problem": "sha256_mismatch"})
    return {
        "case_id": case_id,
        "listed": len(expected),
        "present": len(actual_files),
        "unlisted": sorted(set(actual_files) - set(expected)),
        "mismatches": mismatches,
        "ok": len(expected) == len(actual_files) and not mismatches and set(actual_files) == set(expected),
    }


def cf02_retry_summary() -> dict:
    d = EVIDENCE / "CF-02"
    workers = []
    total_attempts = 0
    total_recovery = 0
    total_exhausted = 0
    total_errors = 0
    for i in range(1, 5):
        lines = [json.loads(l) for l in (d / f"cf02_worker_{i}.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
        ok_rows = [r for r in lines if r["outcome"] == "ok"]
        retry_rows = [r for r in lines if r["outcome"] == "retry"]
        exhausted_rows = [r for r in lines if r["outcome"] == "exhausted"]
        error_rows = [r for r in lines if r["outcome"] == "error"]
        max_consecutive = 0
        current = 0
        for r in lines:
            if r["outcome"] == "retry":
                current += 1
                max_consecutive = max(max_consecutive, current)
            else:
                current = 0
        bad_retry = [r for r in retry_rows if r["seq"] is not None or r["commit_seq"] is not None]
        workers.append({
            "worker_index": i,
            "log_entries": len(lines),
            "ok_entries": len(ok_rows),
            "recovery_required_retries": len(retry_rows),
            "exhausted_entries": len(exhausted_rows),
            "error_entries": len(error_rows),
            "max_consecutive_retries": max_consecutive,
            "retry_entries_with_partial_seq_or_commit": len(bad_retry),
            "exhausted_request_ids": sorted({r["request_id"] for r in exhausted_rows}),
        })
        total_attempts += len(lines)
        total_recovery += len(retry_rows)
        total_exhausted += len(exhausted_rows)
        total_errors += len(error_rows)
    db = VERIFY_ROOT / "work" / "CF-02" / "acc.sqlite3"
    conn = sqlite3.connect(str(db))
    try:
        seqs = [r[0] for r in conn.execute("SELECT seq FROM events ORDER BY seq")]
        events = conn.execute("SELECT count(*) FROM events").fetchone()[0]
        closures = conn.execute("SELECT count(*) FROM closures").fetchone()[0]
        opens = conn.execute("SELECT count(*) FROM open_intent").fetchone()[0]
        pending_unverified = conn.execute("SELECT count(*) FROM pending_manifest WHERE state != 'VERIFIED'").fetchone()[0]
    finally:
        conn.close()
    report_after = json.loads((d / "report_after.json").read_text(encoding="utf-8"))
    return {
        "total_log_entries": total_attempts,
        "total_recovery_required_retries": total_recovery,
        "total_exhausted_entries": total_exhausted,
        "total_error_entries": total_errors,
        "workers": workers,
        "db_snapshot_after_run": {
            "event_count": events,
            "high_water_mark": report_after["high_water_mark"],
            "closure_count": closures,
            "open_intent_count": opens,
            "pending_manifest_not_verified": pending_unverified,
            "sequence_continuous_1_to_event_count": seqs == list(range(1, events + 1)),
            "dangling_pre": report_after["dangling_pre"],
            "sequence_gaps": report_after["sequence_gaps"],
            "read_verify_ok": report_after["ok"],
        },
        "conclusion": "安全不变量通过（序列无洞无重、无残留 open_intent/manifest、31 个闭合完整）；可用性基准未达（31/32 对完成，1 个 PRE 在 20 次重试后耗尽）。按规划工单 CF-02 验收标准第 301 行，总判定为 FAIL（可用性指标未达规划基准），不得改写为整体 PASS。",
    }


def main() -> None:
    case_summaries = []
    for cid in CASES:
        cr = json.loads((EVIDENCE / cid / "case_result.json").read_text(encoding="utf-8"))
        passed = sum(1 for a in cr["assertions"] if a["passed"])
        total = len(cr["assertions"])
        reg = json.loads((EVIDENCE / cid / "process_registry.json").read_text(encoding="utf-8"))
        scan = json.loads((EVIDENCE / cid / "sensitive_scan.json").read_text(encoding="utf-8"))
        sums = verify_case_sums(cid)
        case_summaries.append({
            "case_id": cid,
            "title": TITLES[cid],
            "domain": DOMAINS[cid],
            "status": cr["status"],
            "assertions_passed": passed,
            "assertions_total": total,
            "started_at": cr["started_at"],
            "ended_at": cr["ended_at"],
            "registered_worker_count": len(reg["registered_workers"]),
            "registered_workers": reg["registered_workers"],
            "sensitive_scan_ok": scan["ok"],
            "case_evidence_sums_ok": sums["ok"],
            "case_evidence_sums_checked": sums["listed"],
            "summary": cr["summary"],
        })
    case_sums_ok = all(c["case_evidence_sums_ok"] for c in case_summaries)

    git_head = subprocess.check_output(["git", "-C", str(SRC), "rev-parse", "HEAD"], text=True).strip()
    git_status = subprocess.check_output(["git", "-C", str(SRC), "status", "--porcelain=v1"], text=True).strip()
    git_hash = hashlib.sha256()
    for p in sorted(SRC.rglob("*")):
        if p.is_file() and ".git" not in p.parts:
            git_hash.update(p.relative_to(SRC).as_posix().encode("utf-8"))
            git_hash.update(b"\0")
            git_hash.update(sha256_file(p).encode("ascii"))
            git_hash.update(b"\n")
    git_proof = {
        "fixed_commit": "a250c59662bf7880cd1c1b2444f0967557576a7a",
        "observed_head": git_head,
        "worktree_status_porcelain": git_status,
        "worktree_clean": git_status == "",
        "head_matches_fixed_commit": git_head == "a250c59662bf7880cd1c1b2444f0967557576a7a",
        "non_git_worktree_files": sum(1 for p in SRC.rglob("*") if p.is_file() and ".git" not in p.parts),
        "worktree_tree_digest_sha256": git_hash.hexdigest(),
        "note": "树摘要按相对路径 ASCII 排序后对 路径+\\0+文件SHA256+\\n 聚合，仅用于说明验证结束时工作树状态；不等于 Git commit 对象。",
    }
    (EVIDENCE / "GIT_INTEGRITY_PROOF_BATCH1.json").write_text(
        json.dumps(git_proof, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    retry = cf02_retry_summary()
    (EVIDENCE / "CF-02" / "cf02_retry_summary.json").write_text(
        json.dumps(retry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    # Refresh CF-02 case sums because we added a file.
    d = EVIDENCE / "CF-02"
    files = sorted(p for p in d.rglob("*") if p.is_file() and p.name != "EVIDENCE_SHA256SUMS.txt")
    files.sort(key=lambda p: p.relative_to(d).as_posix().encode("ascii"))
    (d / "EVIDENCE_SHA256SUMS.txt").write_text(
        "\n".join(f"{sha256_file(p)}  {p.relative_to(d).as_posix()}" for p in files) + "\n",
        encoding="utf-8", newline="\n")
    sums_cf02 = verify_case_sums("CF-02")
    for c in case_summaries:
        if c["case_id"] == "CF-02":
            c["case_evidence_sums_ok"] = sums_cf02["ok"]
            c["case_evidence_sums_checked"] = sums_cf02["listed"]

    # cf02 retry summary hash is now included; record its sha in summary
    retry_sha = sha256_file(d / "cf02_retry_summary.json")
    overall = {
        "batch": "WP-06-02 batch 1 (CR/CF)",
        "fixed_commit": "a250c59662bf7880cd1c1b2444f0967557576a7a",
        "owner_window": "2026-12-25 08:30:00–12:30:00 (UTC+8)",
        "batch_scope": "CR-01..CR-06, CF-01..CF-05",
        "cases_total": len(CASES),
        "cases_pass": sum(1 for c in case_summaries if c["status"] == "PASS"),
        "cases_fail": sum(1 for c in case_summaries if c["status"] == "FAIL"),
        "cases_not_run": 0,
        "vg1_status": "PASS" if all(c["status"] == "PASS" for c in case_summaries if c["case_id"].startswith("CR-")) else "FAIL",
        "vg2_status": "FAIL (CF-01/03/04/05 PASS; CF-02 FAIL on availability baseline 31/32; safety invariants passed)",
        "case_summaries": case_summaries,
        "all_case_evidence_sums_ok": all(c["case_evidence_sums_ok"] for c in case_summaries),
        "all_sensitive_scans_ok": all(c["sensitive_scan_ok"] for c in case_summaries),
        "cf02_retry_summary_file": "CF-02/cf02_retry_summary.json",
        "cf02_retry_summary_sha256": retry_sha,
        "cf02_retry_summary": retry,
        "git_proof": git_proof,
        "harness_hashes": {
            name: sha256_file(HARNESS / name)
            for name in ["wp06_common.py", "wp06_worker.py", "wp06_batch1.py", "rescan_evidence.py", "make_batch1_summary.py"]
        },
        "boundaries": [
            "本批次未启动 BR-01..BR-04、TI-01..TI-06、FC-01..FC-06；这些用例仍为 NOT_RUN。",
            "本批次仅覆盖单机 Windows 本机进程和本地 SQLite/对象目录，不代表多主机分布式 ACC、云端 WORM、真实主机断电或物理介质损坏。",
            "各用例敏感扫描覆盖该用例工作目录对象、SQLite events.event_json、证据目录报告/日志/异常文件以及运行输出行；不构成全盘或未来用例的替代。",
            "未修改产品源码；被测源码树 HEAD 与工作树清洁状态见 GIT_INTEGRITY_PROOF_BATCH1.json。",
        ],
    }
    (EVIDENCE / "BATCH1_EXECUTION_SUMMARY.json").write_text(
        json.dumps(overall, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    # traceability CSV
    csv_path = EVIDENCE / "BATCH1_TRACEABILITY_MATRIX.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["case_id", "domain_gate", "title", "harness", "result", "evidence_path"])
        for c in case_summaries:
            w.writerow([c["case_id"], c["domain"], c["title"],
                        f"harness/wp06_batch1.py::{c['case_id']}; harness/wp06_worker.py",
                        c["status"], f"evidence/{c['case_id']}/case_result.json"])

    # root sums: all files under evidence except root sums itself
    files = sorted(p for p in EVIDENCE.rglob("*") if p.is_file() and p.name != "EVIDENCE_SHA256SUMS.txt")
    files.sort(key=lambda p: p.relative_to(EVIDENCE).as_posix().encode("ascii"))
    (EVIDENCE / "EVIDENCE_SHA256SUMS.txt").write_text(
        "\n".join(f"{sha256_file(p)}  {p.relative_to(EVIDENCE).as_posix()}" for p in files) + "\n",
        encoding="utf-8", newline="\n")

    print(json.dumps({
        "cases_pass": overall["cases_pass"], "cases_fail": overall["cases_fail"],
        "all_case_evidence_sums_ok": all(c["case_evidence_sums_ok"] for c in case_summaries),
        "all_sensitive_scans_ok": overall["all_sensitive_scans_ok"],
        "cf02_summary_sha256": retry_sha,
        "root_sums_sha256": sha256_file(EVIDENCE / "EVIDENCE_SHA256SUMS.txt"),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()