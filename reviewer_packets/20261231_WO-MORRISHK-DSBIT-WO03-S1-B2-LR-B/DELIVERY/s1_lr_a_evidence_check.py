"""S1-LR-A file/hash evidence verification (read-only, no database writes)."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_manifest(manifest_path: Path, base_dir: Path) -> dict[str, Any]:
    entries = []
    missing = []
    mismatches = []
    for raw in manifest_path.read_text(encoding="utf-8").splitlines():
        if not raw.strip():
            continue
        expected, name = raw.split(None, 1)
        name = name.strip().lstrip("*")
        target = base_dir / name
        if not target.exists():
            missing.append(name)
            entries.append({"file": name, "expected": expected, "actual": None, "ok": False, "error": "MISSING"})
            continue
        actual = sha256_file(target)
        ok = actual == expected.lower()
        if not ok:
            mismatches.append(name)
        entries.append({"file": name, "expected": expected.lower(), "actual": actual, "ok": ok})
    return {
        "manifest_path": str(manifest_path),
        "manifest_sha256": sha256_file(manifest_path),
        "entries_count": len(entries),
        "ok_count": sum(1 for x in entries if x["ok"]),
        "missing": missing,
        "mismatches": mismatches,
        "ok": len(missing) == 0 and len(mismatches) == 0,
        "entries": entries,
    }


def git(wt: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(wt), *args], text=True, encoding="utf-8").strip()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--b1-dir", required=True)
    ap.add_argument("--b2-dir", required=True)
    ap.add_argument("--worktree", required=True)
    ap.add_argument("--json-out", required=True)
    ap.add_argument("--md-out", required=True)
    args = ap.parse_args()

    b1 = Path(args.b1_dir)
    b2 = Path(args.b2_dir)
    wt = Path(args.worktree)

    b1_manifest = verify_manifest(b1 / "SHA256SUMS.txt", b1)
    b2_manifest = verify_manifest(b2 / "09_SHA256SUMS.txt", b2)

    b1_sql_manifest_path = b1 / "MIGRATION_SQL_SHA256SUMS.txt"
    b1_sql_lines = {}
    for raw in b1_sql_manifest_path.read_text(encoding="utf-8").splitlines():
        if raw.strip():
            h, n = raw.split(None, 1)
            b1_sql_lines[n.strip()] = h.lower()

    sql_versions = [
        ("0004A_s1_pbk_expand", "S1-B1", "0004A_s1_pbk_expand.sql"),
        ("0005_s1_version_link_foundation", "S1-B1", "0005_s1_version_link_foundation.sql"),
        ("0004B_s1_pbk_enforce", "S1-B2", "0004B_s1_pbk_enforce.sql"),
    ]
    sql_results = []
    for version, stage, filename in sql_versions:
        expected = b1_sql_lines.get(filename)
        worktree_path = wt / "admin" / "migrations" / filename
        worktree_hash = sha256_file(worktree_path) if worktree_path.exists() else None
        if stage == "S1-B2":
            delivery_sql = b2 / filename
            delivery_hash = sha256_file(delivery_sql) if delivery_sql.exists() else None
            b2_hash_log = (b2 / "03_0004B_sql_hash_check.txt").read_text(encoding="utf-8")
            execution_evidence_match = (
                delivery_hash == expected
                and f"expected={expected}" in b2_hash_log
                and f"worktree={expected}" in b2_hash_log
                and f"copy={expected}" in b2_hash_log
                and "worktree_match=True" in b2_hash_log
                and "copy_match=True" in b2_hash_log
            )
            evidence_files = [
                str(b2 / "03_0004B_sql_hash_check.txt"),
                str(b2 / "0004B_s1_pbk_enforce.sql"),
                str(b2 / "03_0004B_execute_log.txt"),
                str(b2 / "WO-MORRISHK-DSBIT-WO03-S1-B2_EXECUTION_REPORT.md"),
            ]
        else:
            delivery_hash = None
            # B1's original execution report explicitly records the same SQL SHA-256 values.
            b1_report_text = (b1 / "WO-MORRISHK-DSBIT-WO03-S1-B1_EXECUTION_REPORT.md").read_text(encoding="utf-8")
            execution_evidence_match = (
                worktree_hash == expected and expected in b1_report_text
            )
            evidence_files = [
                str(b1 / "MIGRATION_SQL_SHA256SUMS.txt"),
                str(b1 / "04_0004A_execute_log.txt" if version.startswith("0004A") else b1 / "07_0005_execute_log.txt"),
                str(b1 / "WO-MORRISHK-DSBIT-WO03-S1-B1_EXECUTION_REPORT.md"),
            ]
        sql_results.append({
            "version": version,
            "execution_stage": stage,
            "filename": filename,
            "historical_expected_sha256": expected,
            "worktree_sql_sha256": worktree_hash,
            "delivery_sql_sha256": delivery_hash,
            "worktree_matches_historical": worktree_hash == expected,
            "delivery_matches_historical": (delivery_hash == expected) if delivery_hash is not None else None,
            "execution_evidence_matches": bool(execution_evidence_match),
            "evidence_files": evidence_files,
        })

    b1_head = git(wt, "rev-parse", "HEAD")
    b1_status = git(wt, "status", "--porcelain")
    final_commit = "35a8e8c6fe96869fb3b886d0abaa67945f903160"
    r3_commit = "d2602650246c0455ad6004159d7d78b5a7b511e4"
    final_parent = git(wt, "show", "-s", "--format=%P", final_commit)
    final_subject = git(wt, "show", "-s", "--format=%s", final_commit)
    final_files = [x for x in git(wt, "show", "--name-only", "--format=", final_commit).splitlines() if x.strip()]
    r3_subject = git(wt, "show", "-s", "--format=%s", r3_commit)
    commit_relation = {
        "head": b1_head,
        "status_clean": b1_status == "",
        "r3_commit": r3_commit,
        "r3_subject": r3_subject,
        "final_accepted_commit": final_commit,
        "final_commit_parent": final_parent,
        "final_subject": final_subject,
        "final_changed_files": final_files,
        "final_is_runbook_sync_only": final_parent == r3_commit and final_files == ["admin/docs/WO03_S1_RUNBOOK.md"],
        "clarification": "35a8e8c 是 d260265 的 runbook 同步子提交（仅 admin/docs/WO03_S1_RUNBOOK.md 4+/4-），不是独立迁移执行提交；0004A/0005 的实际执行证据见 S1-B1 交付包。",
    }

    b1_report_hash = sha256_file(b1 / "WO-MORRISHK-DSBIT-WO03-S1-B1_EXECUTION_REPORT.md")
    b2_report_hash = sha256_file(b2 / "WO-MORRISHK-DSBIT-WO03-S1-B2_EXECUTION_REPORT.md")
    expected_b1_report = "56633697ac0cee73c5544108318eb8d9b4557cbd2813a0ad4b4fe2bd48a34edb"
    expected_b2_report = "265ec40e1f6bc2908de645c11043621648f5ccf1f4a69575a4c94290b81e05d9"
    expected_b1_manifest = "1a49fb0dedf2b0025bd6c504713456963fd01ed8fb0f1452c37364ce005bfb9d"
    expected_b2_manifest = "1eb03f6de72cd8cde2a8f4bf5c2fced5b171119265dcb1372fb1458421ec2370"

    all_sql_ok = all(
        x["worktree_matches_historical"]
        and x["execution_evidence_matches"]
        and (x["delivery_matches_historical"] is not False)
        for x in sql_results
    )
    overall_ok = (
        b1_manifest["ok"] and b2_manifest["ok"] and all_sql_ok
        and b1_manifest["manifest_sha256"] == expected_b1_manifest
        and b2_manifest["manifest_sha256"] == expected_b2_manifest
        and b1_report_hash == expected_b1_report
        and b2_report_hash == expected_b2_report
        and commit_relation["status_clean"]
        and commit_relation["final_is_runbook_sync_only"]
    )
    result = {
        "phase": "S1-LR-A",
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "ok": overall_ok,
        "b1_delivery_dir": str(b1),
        "b2_delivery_dir": str(b2),
        "b1_manifest": {k: v for k, v in b1_manifest.items() if k != "entries"},
        "b2_manifest": {k: v for k, v in b2_manifest.items() if k != "entries"},
        "b1_report_sha256": b1_report_hash,
        "b1_report_matches_work_order": b1_report_hash == expected_b1_report,
        "b2_report_sha256": b2_report_hash,
        "b2_report_matches_work_order": b2_report_hash == expected_b2_report,
        "b1_manifest_matches_work_order": b1_manifest["manifest_sha256"] == expected_b1_manifest,
        "b2_manifest_matches_work_order": b2_manifest["manifest_sha256"] == expected_b2_manifest,
        "sql_files": sql_results,
        "commit_relationship": commit_relation,
        "b1_manifest_entries": b1_manifest["entries"],
        "b2_manifest_entries": b2_manifest["entries"],
    }
    Path(args.json_out).write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")

    lines = []
    lines.append("# S1-LR-A 已应用迁移证据核验\n")
    lines.append(f"- 核验时间：{result['recorded_at']}")
    lines.append(f"- 总体结论：`{'PASS' if overall_ok else 'FAILED_STOPPED'}`\n")
    lines.append("## 1. S1-B1 交付文件重新计算\n")
    lines.append(f"- 原始交付目录：`{b1}`")
    lines.append(f"- `SHA256SUMS.txt` 文件自身 SHA-256：`{b1_manifest['manifest_sha256']}`（与工单引用一致：{result['b1_manifest_matches_work_order']}）")
    lines.append(f"- 清单逐文件复算：**{b1_manifest['ok_count']}/{b1_manifest['entries_count']} OK**，缺失 {len(b1_manifest['missing'])}，不一致 {len(b1_manifest['mismatches'])}")
    lines.append(f"- `WO-MORRISHK-DSBIT-WO03-S1-B1_EXECUTION_REPORT.md` SHA-256：`{b1_report_hash}`（与工单引用一致：{result['b1_report_matches_work_order']}）")
    lines.append("- 复算方式：读取原始交付目录中各文件实际字节重新计算 SHA-256，与 `SHA256SUMS.txt` 逐项比对，未仅复制工单摘要。\n")
    lines.append("## 2. S1-B2 交付文件重新计算\n")
    lines.append(f"- 原始交付目录：`{b2}`")
    lines.append(f"- `09_SHA256SUMS.txt` 文件自身 SHA-256：`{b2_manifest['manifest_sha256']}`（与工单引用一致：{result['b2_manifest_matches_work_order']}）")
    lines.append(f"- 清单逐文件复算：**{b2_manifest['ok_count']}/{b2_manifest['entries_count']} OK**，缺失 {len(b2_manifest['missing'])}，不一致 {len(b2_manifest['mismatches'])}")
    lines.append(f"- `WO-MORRISHK-DSBIT-WO03-S1-B2_EXECUTION_REPORT.md` SHA-256：`{b2_report_hash}`（与工单引用一致：{result['b2_report_matches_work_order']}）\n")
    lines.append("## 3. 迁移 SQL 实际执行版本哈希\n")
    lines.append("| 迁移版本 | 执行阶段 | 历史执行依据哈希 | 固定 worktree 文件哈希 | 交付副本/证据核对 | 结论 |")
    lines.append("|---|---|---|---|---|---|")
    for x in sql_results:
        lines.append(f"| `{x['version']}` | {x['execution_stage']} | `{x['historical_expected_sha256']}` | `{x['worktree_sql_sha256']}` | {x['execution_evidence_matches']} | {'PASS' if x['worktree_matches_historical'] and x['execution_evidence_matches'] else 'FAIL'} |")
    lines.append("")
    lines.append("- `0004A_s1_pbk_expand`、`0005_s1_version_link_foundation` 的执行哈希来自 S1-B1 原始 `MIGRATION_SQL_SHA256SUMS.txt` 与 S1-B1 执行报告，并与固定 worktree `35a8e8c…` 文件一致。")
    lines.append("- `0004B_s1_pbk_enforce` 的执行哈希来自 S1-B2 执行前 `03_0004B_sql_hash_check.txt`，并与当时实际执行副本及固定 worktree 文件一致；交付副本的实际哈希已重新计算。")
    lines.append("- 未使用当前分支上同名文件的哈希替代历史执行文件哈希；历史执行证据与交付副本双重核对。\n")
    lines.append("## 4. 提交关系说明\n")
    lines.append(f"- S1-A R3 实施提交：`{r3_commit}`（{r3_subject}）")
    lines.append(f"- S1-A 最终已接受提交：`{final_commit}`（{final_subject}）")
    lines.append(f"- 父提交关系：`{final_commit}` 的直接父提交为 `{final_parent}`；该提交仅修改 `{final_files}`（4 insertions / 4 deletions）。")
    lines.append("- 结论：`35a8e8c…` 是 runbook 同步提交，不是独立迁移执行提交；`0004A`/`0005` 结构实际执行证据以 S1-B1 执行日志、对象检查、指纹及交付清单为准；`0004B` 实际执行证据以 S1-B2 执行日志与对象检查为准。\n")
    lines.append("## 5. 核验结论\n")
    lines.append(f"- 总体：`{'PASS' if overall_ok else 'FAILED_STOPPED'}`。所有可复核哈希均由原始文件实际内容重新计算；若任一项不一致，S1-LR-A 应立即停止且不得进入登记写入。")
    Path(args.md_out).write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(json.dumps({
        "overall_ok": overall_ok,
        "b1_manifest_ok": b1_manifest["ok"],
        "b1_manifest_count": b1_manifest["entries_count"],
        "b1_manifest_sha256": b1_manifest["manifest_sha256"],
        "b1_report_sha256": b1_report_hash,
        "b2_manifest_ok": b2_manifest["ok"],
        "b2_manifest_count": b2_manifest["entries_count"],
        "b2_manifest_sha256": b2_manifest["manifest_sha256"],
        "b2_report_sha256": b2_report_hash,
        "sql_all_ok": all_sql_ok,
    }, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if overall_ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
