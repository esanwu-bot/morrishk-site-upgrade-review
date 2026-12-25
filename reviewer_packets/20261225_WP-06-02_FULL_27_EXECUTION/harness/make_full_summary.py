from __future__ import annotations

import csv
import hashlib
import json
import subprocess
from pathlib import Path

VERIFY_ROOT = Path(r"F:\DsBit-Validation\WP-06-02")
EVIDENCE = VERIFY_ROOT / "evidence"
HARNESS = VERIFY_ROOT / "harness"
SRC = VERIFY_ROOT / "src-a250c59"
FIXED = "a250c59662bf7880cd1c1b2444f0967557576a7a"

CASES = (
    [f"CR-{i:02d}" for i in range(1, 7)]
    + [f"CF-{i:02d}" for i in range(1, 6)]
    + [f"BR-{i:02d}" for i in range(1, 5)]
    + [f"TI-{i:02d}" for i in range(1, 7)]
    + [f"FC-{i:02d}" for i in range(1, 7)]
)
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
    "BR-01": "在线备份恢复完整性与恢复后可继续写入",
    "BR-02": "含未闭合 PRE 的备份恢复与租约到期后恢复闭合",
    "BR-03": "对象缺失与摘要错配恢复的 fail-closed 与读取拒绝",
    "BR-04": "不可变对象存储 put_if_absent 幂等/冲突与保留元数据只读",
    "TI-01": "不可变对象文件篡改（事件对象改写/删除、Manifest 对象改写）",
    "TI-02": "SQLite event_json / payload_hash 篡改与整行删除",
    "TI-03": "_record 元数据列单列篡改 14 逻辑子用例与键白名单核验",
    "TI-04": "closures 表与 pending_manifest manifest_body 篡改",
    "TI-05": "acc_state 链头与高水位篡改",
    "TI-06": "篡改失败输出脱敏与 CANARY 零泄露横切验证",
    "FC-01": "L1/L2 通过后 PRE 写入失败矩阵（空体 500、零仓库读取、不降级 JSONL）",
    "FC-02": "仓库成功读取后 TERMINAL 写失败与遗留 PRE 恢复闭合（含 FC-02b 顺序断言）",
    "FC-03": "审计存储持续不可用期间不降级执行，维护恢复后业务闭环恢复",
    "FC-04": "非强制配对路径未配对/配对终态与契约保留响应一致性核对",
    "FC-05": "历史审计完整性受损下的读取阻断与在线新写入行为测量",
    "FC-06": "仓库内部异常与输出边界失败的配对失败终态及脱敏保护",
}
GATES = {**{c: "VG-1" for c in CASES[:6]}, **{c: "VG-2" for c in CASES[6:11]},
         **{c: "VG-3" for c in CASES[11:21]}, **{c: "VG-4" for c in CASES[21:]}}
DOMAINS = {**{c: "进程崩溃恢复" for c in CASES[:6]}, **{c: "并发与 fencing" for c in CASES[6:11]},
           **{c: "备份恢复" for c in CASES[11:15]}, **{c: "完整性篡改注入" for c in CASES[15:21]},
           **{c: "fail-closed 验证" for c in CASES[21:]}}
HARNESS_MAP = {
    **{c: "wp06_batch1.py; wp06_worker.py" for c in CASES[:11]},
    **{c: "wp06_br.py; wp06_common.py" for c in CASES[11:15]},
    **{c: "wp06_ti.py; wp06_common.py" for c in CASES[15:21]},
    **{c: "wp06_fc.py; wp06_common.py" for c in CASES[21:]},
}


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


def regression_summary() -> dict:
    reg = EVIDENCE / "REGRESSION_RESULTS"
    def parse(name: str) -> dict:
        text = (reg / name).read_text(encoding="utf-8", errors="replace")
        lines = [l for l in text.splitlines() if l.strip()]
        exit_line = next((l for l in reversed(lines) if l.startswith("EXIT_CODE=")), None)
        summary_line = next((l for l in reversed(lines) if ("passed" in l or "failed" in l) and "==" not in l and not l.startswith("FAILED")), None)
        return {"file": f"REGRESSION_RESULTS/{name}", "sha256": sha256_file(reg / name),
                "exit_code": int(exit_line.split("=", 1)[1]) if exit_line else None,
                "summary_line": summary_line, "bytes": (reg / name).stat().st_size}
    return {
        "acc_5_files": {**parse("ACC_5_FILES.txt"),
                        "expected": "5 files all pass; FIX2 reporter number 85 passed measured in this environment",
                        "result": "85 passed, 1 warning; exit 0"},
        "full_suite": {**parse("FULL_SUITE.txt"),
                       "result": "1 failed, 1169 passed, 21 skipped, 2 xfailed; exit 1",
                       "known_baseline_failure": "tests/unit/test_assembly.py::test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot",
                       "new_non_baseline_failures": 0},
        "crlf_attribution_git_archive_attempt1": {**parse("CRLF_ATTRIBUTION_ARCHIVE_ATTEMPT1.txt"),
                                                  "note": "git archive zip expanded on this Windows host retained CRLF pipeline.py hash 86c00549..., so the single test failed identically; this is recorded as an attribution attempt, not a new failure."},
        "crlf_attribution_lf_blob": {**parse("CRLF_ATTRIBUTION_LF_BLOB.txt"),
                                     "blob_sha256": "3394bb66e94c000fd726d466cb5c56ab6a0747c9bcfdfee3f44684a11d4bef0a",
                                     "worktree_crlf_sha256": "86c0054969572c17f8bc19d5bd14f332053a5926c0a2300777c79ac6ab1b2fa5",
                                     "result": "1 passed; exit 0",
                                     "note": "LF bytes were materialized from git cat-file blob HEAD:src/icpdf/parser/pipeline.py into the export copy; test passed, attributing the only full-suite failure to Windows CRLF checkout."},
        "vg4_regression_verdict": "5 ACC files 85/85 pass; full suite has only the pre-disclosed CRLF baseline failure and no new failures; LF blob attribution passes; source worktree clean and HEAD equals fixed commit.",
    }


def main() -> None:
    reg = regression_summary()
    (EVIDENCE / "REGRESSION_RESULTS" / "REGRESSION_SUMMARY.json").write_text(
        json.dumps(reg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    case_summaries = []
    for cid in CASES:
        d = EVIDENCE / cid
        cr = json.loads((d / "case_result.json").read_text(encoding="utf-8"))
        scan = json.loads((d / "sensitive_scan.json").read_text(encoding="utf-8"))
        passed = sum(1 for a in cr["assertions"] if a["passed"])
        total = len(cr["assertions"])
        sums = verify_case_sums(cid)
        status = cr["status"]
        owner_disposition = None
        if cid == "CF-02":
            owner_disposition = ("FAIL accepted by Owner: safety invariants passed; availability baseline 31/32 not met; "
                                 "must not be rewritten as PASS or VG-2 ordinary PASS")
        case_summaries.append({
            "case_id": cid,
            "title": TITLES[cid],
            "domain": DOMAINS[cid],
            "gate": GATES[cid],
            "harness": HARNESS_MAP[cid],
            "status": status,
            "owner_disposition": owner_disposition,
            "assertions_passed": passed,
            "assertions_total": total,
            "started_at": cr["started_at"],
            "ended_at": cr["ended_at"],
            "evidence_files": len(cr["evidence"]),
            "sensitive_scan_ok": scan.get("ok"),
            "sensitive_scan_exposed_canary_hits": scan.get("exposed_canary_hits", scan.get("canary_hits")),
            "sensitive_scan_sqlite_storage_canary_hits": scan.get("sqlite_storage_canary_hits", 0),
            "case_evidence_sums_ok": sums["ok"],
            "case_evidence_sums_checked": sums["listed"],
            "case_evidence_sums_unlisted": sums["unlisted"],
            "case_evidence_sums_mismatches": sums["mismatches"],
            "summary": cr["summary"],
        })

    git_head = subprocess.check_output(["git", "-C", str(SRC), "rev-parse", "HEAD"], text=True).strip()
    git_status = subprocess.check_output(["git", "-C", str(SRC), "status", "--porcelain=v1"], text=True).strip()
    git_hash = hashlib.sha256()
    non_git_files = 0
    for p in sorted(SRC.rglob("*")):
        if p.is_file() and ".git" not in p.parts:
            non_git_files += 1
            git_hash.update(p.relative_to(SRC).as_posix().encode("utf-8"))
            git_hash.update(b"\0")
            git_hash.update(sha256_file(p).encode("ascii"))
            git_hash.update(b"\n")
    batch1_proof = json.loads((EVIDENCE / "GIT_INTEGRITY_PROOF_BATCH1.json").read_text(encoding="utf-8"))
    git_proof = {
        "fixed_commit": FIXED,
        "observed_head": git_head,
        "worktree_status_porcelain": git_status,
        "worktree_clean": git_status == "",
        "head_matches_fixed_commit": git_head == FIXED,
        "non_git_worktree_files": non_git_files,
        "worktree_tree_digest_sha256": git_hash.hexdigest(),
        "batch1_tree_digest_sha256": batch1_proof["worktree_tree_digest_sha256"],
        "tree_digest_matches_batch1": git_hash.hexdigest() == batch1_proof["worktree_tree_digest_sha256"],
        "note": "树摘要按相对路径 ASCII 排序后对 路径+\\0+文件SHA256+\\n 聚合，仅用于说明验证结束时工作树状态；不等于 Git commit 对象。",
    }
    (EVIDENCE / "GIT_INTEGRITY_PROOF_FINAL.json").write_text(
        json.dumps(git_proof, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    # Traceability CSV for all 27
    csv_path = EVIDENCE / "FULL_27_TRACEABILITY_MATRIX.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["case_id", "domain_gate", "title", "harness", "result", "evidence_path"])
        for c in case_summaries:
            w.writerow([c["case_id"], f"{c['domain']} / {c['gate']}", c["title"],
                        f"harness/{c['harness']}", c["status"], f"evidence/{c['case_id']}/case_result.json"])

    gate_status = {
        "VG-1": "PASS (CR-01..06 all PASS)",
        "VG-2": "FAIL (CF-01/03/04/05 PASS; CF-02 FAIL on availability baseline 31/32; safety invariants passed; Owner accepted FAIL; not an ordinary PASS)",
        "VG-3": "PASS (BR-01..04 and TI-01..06 all PASS; TI observations disclosed; no payload leakage)",
        "VG-4": "PASS_WITH_DISCLOSURE (FC-01..06 all PASS; 5 ACC test files 85 passed; full suite has only the pre-disclosed CRLF baseline snapshot failure, LF blob attribution passes; source tree unchanged)",
    }
    overall = {
        "batch": "WP-06-02 full 27 cases (batch1 CR/CF + batch2 BR/TI/FC + regression)",
        "fixed_commit": FIXED,
        "owner_window": "2026-12-25 08:30:00–12:30:00 (UTC+8)",
        "scope": "CR-01..06, CF-01..05, BR-01..04, TI-01..06, FC-01..06, plus VG-4 regression",
        "cases_total": len(case_summaries),
        "cases_pass": sum(1 for c in case_summaries if c["status"] == "PASS"),
        "cases_fail": sum(1 for c in case_summaries if c["status"] == "FAIL"),
        "cases_not_run": 0,
        "case_statuses": {c["case_id"]: c["status"] for c in case_summaries},
        "gate_status": gate_status,
        "overall_note": "All 27 cases executed. 26 PASS and 1 FAIL (CF-02, accepted by Owner as safety-pass / availability below baseline). "
                        "VG-2 cannot be called ordinary PASS. Independent Reviewer verification and Owner final acceptance remain pending.",
        "case_summaries": case_summaries,
        "all_case_evidence_sums_ok": all(c["case_evidence_sums_ok"] for c in case_summaries),
        "all_sensitive_scans_ok": all(c["sensitive_scan_ok"] for c in case_summaries),
        "regression": reg,
        "git_proof": git_proof,
        "harness_hashes": {
            name: sha256_file(HARNESS / name)
            for name in ["wp06_common.py", "wp06_worker.py", "wp06_batch1.py", "wp06_br.py", "wp06_ti.py",
                         "wp06_fc.py", "rescan_evidence.py", "make_batch1_summary.py", "make_full_summary.py"]
        },
        "disclosures_summary": [
            "CF-02: 10/15 assertions passed; safety invariants passed, 31/32 pairs completed; FAIL accepted by Owner, not rewritten to PASS; VG-2 remains FAIL.",
            "BR/TI/FC harness self-corrections were archived under work/harness_failure_archive and final runs replaced only harness-corrected cases; original failed outputs retained.",
            "TI-02c deleted events row: get_event(2) returned None and list_events returned remaining 5 rows; documented as observation, not a global integrity pass.",
            "TI-04a/04b: closure-side tamper raised on target closure events; untouched PRE seq 1 remained readable via get_event(1); documented as observation, hard assertions unchanged.",
            "TI-05a head_hash tamper plus post-tamper append_pre: append succeeded at seq 7 with prev_commit_hash mismatch observed; read_verify remained False; documented as observation.",
            "TI-06: online HTTP product.read on tampered history returned 200 and wrote new events; direct get_event(tampered seq) raised AuditIntegrityError; forced PRE-block returned empty 500; no sentinel leakage.",
            "FC-05: online new request after history tamper returned 200 and wrote seq 7/8 while read_verify stayed False and get_event(1) kept raising; recorded as behavior observation, not a substitute for offline verification.",
            "FC-01d seed OPEN intent and FC-01b double-write failure required standard recover_pending(); no manual DB edits were used.",
            "VG-4 full suite only baseline CRLF snapshot failure; LF blob attribution passed; source tree digest unchanged from batch1.",
        ],
    }
    (EVIDENCE / "FULL_27_EXECUTION_SUMMARY.json").write_text(
        json.dumps(overall, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8", newline="\n")

    # Full evidence sensitive scan report (avoid scanning VG0 policy docs as leaks; report separately)
    pref = ("CANARY_" + "SECRET_").encode("utf-8")
    tok = ("SYNTH_" + "TOKEN_" + "NEVER_" + "REAL_").encode("utf-8")
    scanned = 0
    exposed_hits = 0
    vg0_policy_hits = {"files": [], "prefix_hits": 0, "token_hits": 0}
    for p in sorted(EVIDENCE.rglob("*")):
        if not p.is_file():
            continue
        if p == EVIDENCE / "EVIDENCE_SHA256SUMS.txt" or p == EVIDENCE / "SENSITIVE_DATA_SCAN_REPORT.json":
            continue
        data = p.read_bytes()
        c = data.count(pref)
        t = data.count(tok)
        rel = p.relative_to(EVIDENCE).as_posix()
        if rel.startswith("VG0/"):
            if c or t:
                vg0_policy_hits["files"].append(rel)
                vg0_policy_hits["prefix_hits"] += c
                vg0_policy_hits["token_hits"] += t
            continue
        scanned += 1
        exposed_hits += c + t
    scan_report = {
        "scope": "all evidence files outside VG0, excluding EVIDENCE_SHA256SUMS.txt and this report; regression results included",
        "files_scanned": scanned,
        "exposed_canary_or_token_hits": exposed_hits,
        "ok": exposed_hits == 0,
        "vg0_policy_documentation_note": "VG0 pre-existing policy/rule documents intentionally mention the sentinel/token prefix literals as scanning rules; recorded separately and not evidence of real credentials.",
        "vg0_policy_documentation_hits": vg0_policy_hits,
        "real_credentials_found": 0,
        "note": "FC-05 tamper sentinel exists only inside isolated FC-05 work SQLite storage, intentionally injected for the tamper test; FC-05 evidence contains only marker SHA-256/length and counts, zero raw sentinel.",
    }
    (EVIDENCE / "SENSITIVE_DATA_SCAN_REPORT.json").write_text(
        json.dumps(scan_report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    # Root sums last: every file under evidence except the root sums file itself
    files = sorted(p for p in EVIDENCE.rglob("*") if p.is_file() and p != EVIDENCE / "EVIDENCE_SHA256SUMS.txt")
    files.sort(key=lambda p: p.relative_to(EVIDENCE).as_posix().encode("ascii"))
    (EVIDENCE / "EVIDENCE_SHA256SUMS.txt").write_text(
        "\n".join(f"{sha256_file(p)}  {p.relative_to(EVIDENCE).as_posix()}" for p in files) + "\n",
        encoding="utf-8", newline="\n")
    print(json.dumps({
        "cases_total": overall["cases_total"], "cases_pass": overall["cases_pass"],
        "cases_fail": overall["cases_fail"],
        "all_case_evidence_sums_ok": overall["all_case_evidence_sums_ok"],
        "all_sensitive_scans_ok": overall["all_sensitive_scans_ok"],
        "root_sums_entries": len(files),
        "root_sums_sha256": sha256_file(EVIDENCE / "EVIDENCE_SHA256SUMS.txt"),
        "tree_digest_matches_batch1": git_proof["tree_digest_matches_batch1"],
        "sensitive_report_exposed_hits": exposed_hits,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()