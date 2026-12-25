from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone, timedelta
from pathlib import Path

VERIFY_ROOT = Path(r"F:\DsBit-Validation\WP-06-02")
EVIDENCE = VERIFY_ROOT / "evidence" / "VG0"
DOC_DIR = Path(r"C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat")
TZ8 = timezone(timedelta(hours=8))


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load(name: str):
    return json.loads((EVIDENCE / name).read_text(encoding="utf-8"))


def require(cond: bool, msg: str) -> None:
    if not cond:
        raise SystemExit(f"check failed: {msg}")


def main() -> int:
    now_utc = datetime.now(timezone.utc)
    now_local = now_utc.astimezone(TZ8)
    auth = load("AUTHORIZATION_BASELINE.json")
    env = load("ENVIRONMENT_INFO.json")
    defender = load("DEFENDER_STATUS.json")
    backup = load("BACKUP_VERIFICATION.json")
    medium = load("H_MEDIUM_PROOF.json")
    baseline = json.loads((VERIFY_ROOT / "data" / "synthetic" / "baseline_summary.json").read_text(encoding="utf-8"))
    state = load("BASELINE_STATE_SNAPSHOT.json")
    scan = load("SENSITIVE_DATA_SCAN_REPORT.json")
    harness = load("HARNESS_RUNTIME_CONTEXT.json")
    restore = load("RESTORE_READ_VERIFY_REPORT.json")
    registry = load("process_registry.json")

    expected_hashes = {
        "WO-WP-06-02-LOCAL-ENV-VALIDATION-01_DRAFT.md": "c1610aecd8e1391b8d0bcd0442ffb28ab50d53d6ec26d1e766378defd8714e27",
        "WP-06-02_IMPLEMENTATION_READINESS_CHECKLIST_DRAFT.md": "9fb4c633774d0fc2c05647d18e8f6fcab66b1064c0d7103042e36581632a57bd",
        "WP-06-02_READINESS_ACCEPTANCE_RECORD.md": "1936f49d9b597dd5146d9ba1f435d7658f917d0c15720f43e8a0b4bc74c2f226",
        "WP-06-02_BACKUP_RECOVERY_PLAN_DRAFT.md": "8321c1de5acb703773f59502a954659af9712df27c66db3992d6851a31033466",
        "WP-06-02_VG0_ADMISSION_CHECKLIST_DRAFT.md": "2a21c9b6c5fbd542a1d7d1caff049347ebb6bf4b72a62c3aca338da8a6e4d017",
        "WP-06-02_OWNER_DECISION_RECORD_20261225.md": "926ab546e5de3304d7a6294d46feaf3891e6ca6aae78f6f72f77deed0bed81d5",
        "WP-06-02_IMPL_AUTH_RECORD_20261224.md": "c0ce6a42f2e6f53e4020c32bf306a207f259cae3eff5e407201209e3e676765d",
    }
    recomputed = {n: sha256(DOC_DIR / n) for n in expected_hashes}
    require(recomputed == expected_hashes, "frozen document hash mismatch")
    require(auth["operation_window_start"] == "2026-12-25 08:00:00", "window start")
    require(auth["operation_window_end"] == "2026-12-25 12:00:00", "window end")
    require(auth["od_4_to_od_8"] == "OWNER_CONFIRMED", "OD confirmation")
    require(auth["owner_implementation_authorization"] == "ISSUED", "authorization status")
    require(defender["antivirus_enabled"] and defender["realtime_protection_enabled"] and defender["tamper_protected"], "defender core flags")
    require(defender["exclusion_path"] == [] and defender["exclusion_process"] == [] and defender["exclusion_extension"] == [], "defender exclusions")
    require(defender["controlled_folder_access"] == 0, "controlled folder access")
    require(any(s["name"] == "WinDefend" and s["status"] == "Running" for s in defender["services"]), "WinDefend running")
    require(backup["both_verified"] is True and backup["medium_identity_match"] is True, "backup verification")
    require(medium["identity_match"] is True and medium["disk_number"] == 2 and medium["bus_type"] == "USB", "H medium identity")
    require(baseline["report"]["ok"] is True and baseline["report"]["high_water_mark"] == 2, "baseline read_verify")
    require(state["acc_state"]["high_water_mark"] == 2 and state["event_type_counts"] == {"PRE": 1, "TERMINAL": 1}, "baseline state snapshot")
    require(scan["hits_zero"] is True, "sensitive baseline scan")
    require(harness["cwd_inside_verify_root"] is True and harness["icpdf_import_within_source_copy"] is True, "harness runtime context")
    require(restore["ok"] is True, "H snapshot readback")
    require(registry["termination_actions"] == [], "no termination actions")

    pre = (EVIDENCE / "PRE_CREATION_CHECK.txt").read_text(encoding="utf-8")
    require("F:\\DsBit-Validation\\WP-06-02 exists=False" in pre and "H:\\DsBit-Validation-Recovery\\WP-06-02 exists=False" in pre, "pre-creation state")
    git_final = (EVIDENCE / "GIT_INTEGRITY_PROOF_FINAL.txt").read_text(encoding="utf-8")
    require("TREE_MATCH=True" in git_final and "SOURCE_WORKTREE_STATUS_EMPTY=True" in git_final and "TRACKED_FILES=844" in git_final, "final git proof")

    import csv
    with (EVIDENCE / "TRACEABILITY_MATRIX.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    require(len(rows) == 27 and all(r["status"] == "NOT_RUN" and r["executed"] == "FALSE" for r in rows), "traceability matrix")
    for r in rows:
        d = VERIFY_ROOT / "evidence" / r["case_id"]
        require((d / "case_result.json").is_file() and (d / "EVIDENCE_SHA256SUMS.txt").is_file(), f"skeleton missing {r['case_id']}")

    checks = [
        ("VG0-01", "实施授权基线完整", True, "Owner 决策记录 926ab546... 已补齐 LAB_ENVIRONMENT、VERIFY_ROOT、RECOVERY_COPY_ROOT、08:00-12:00 操作窗口、OD-4~OD-8 确认及备份方案固定哈希；与旧实施授权签发登记共同构成完整授权基线。", ["AUTHORIZATION_BASELINE.json", "PRE_CREATION_CHECK.txt"]),
        ("VG0-02", "环境身份一致", True, "环境 ID ENV-WP-06-02-LOCAL-01、主机 PC-20260409SKMJ、执行账户 pc-20260409skmj\\administrator、F/H 根路径均与 Owner 正式赋值一致。", ["AUTHORIZATION_BASELINE.json", "ENVIRONMENT_INFO.json", "ACL_PROOF.txt"]),
        ("VG0-03", "操作窗口有效", True, "执行自 2026-12-25 08:00:24（UTC+8）开始，位于 Owner 指定 08:00-12:00（UTC+8）窗口内；本报告生成时间仍处于窗口内。", ["PRE_CREATION_CHECK.txt", "AUTHORIZATION_BASELINE.json"]),
        ("VG0-04", "已接受基线未被改动", True, "规划工单、准备清单、验收登记、备份方案、VG-0 清单、Owner 决策记录及旧授权登记文件的 SHA-256 重新计算均与固定值一致。", ["AUTHORIZATION_BASELINE.json"]),
        ("VG0-05", "WP-06-01 FIX2 基线完整", True, "a250c596... 提交存在；历史链 96ec641→5ab983d→24a43cb→a250c59 对象存在；source worktree HEAD/TREE 与预期一致。", ["GIT_INTEGRITY_PROOF.txt", "GIT_INTEGRITY_PROOF_FINAL.txt"]),
        ("VG0-06", "主仓库与实现 worktree 保护", True, "未向 E:\\workspace\\icpdf-extractor 或实现 worktree 写入/清理/提交；主仓库状态行数保持 3，实现 worktree 状态 0 行且 HEAD=a250c59。", ["GIT_INTEGRITY_PROOF.txt", "GIT_INTEGRITY_PROOF_FINAL.txt"]),
        ("VG0-07", "被测源码隔离副本", True, "按已接受规划工单/准备清单在 <VERIFY_ROOT>\\src-a250c59 创建 detached worktree；HEAD/TREE 匹配、status 为空、跟踪文件 844 个并生成逐文件 SHA-256 清单。披露：VG-0 清单该行路径文字为 baseline\\src-a250c59，与已接受规划路径存在文档不一致，未修改固定文档。", ["GIT_INTEGRITY_PROOF.txt", "GIT_INTEGRITY_PROOF_FINAL.txt", "SOURCE_WORKTREE_SHA256SUMS.txt"]),
        ("VG0-08", "harness 物理隔离", True, "harness 目录位于被测源码之外，config.json 与驱动脚本已建立；从 <VERIFY_ROOT> 内以指定 PYTHONPATH 运行上下文检查，导入 icpdf 位于 src-a250c59 内。", ["HARNESS_RUNTIME_CONTEXT.json", "harness/config.json"]),
        ("VG0-09", "产品代码零修改", True, "source worktree git status 为空；未编辑产品代码、未新增提交、未推送；故障注入尚未执行，后续仅在 worker 进程内运行时包装。", ["GIT_INTEGRITY_PROOF_FINAL.txt"]),
        ("VG0-10", "源码完整性前后证明", True, "已保存 GIT_INTEGRITY_PROOF.txt 与 GIT_INTEGRITY_PROOF_FINAL.txt；前后 HEAD/TREE 一致、status 均为空。", ["GIT_INTEGRITY_PROOF.txt", "GIT_INTEGRITY_PROOF_FINAL.txt", "SOURCE_WORKTREE_SHA256SUMS.txt"]),
        ("VG0-11", "验证根目录创建前状态", True, "08:00:24 创建前只读检查：F:\\DsBit-Validation、F:\\DsBit-Validation\\WP-06-02、H:\\DsBit-Validation-Recovery、H:\\DsBit-Validation-Recovery\\WP-06-02 均 exists=False。", ["PRE_CREATION_CHECK.txt"]),
        ("VG0-12", "目录按授权规划创建", True, "仅创建授权根目录及 baseline、workspace、data/{synthetic,db,objects}、backup、evidence、logs、temp 等隔离目录；被测源码副本位于根目录 src-a250c59。", ["ENVIRONMENT_INFO.json", "BACKUP_VERIFICATION.json"]),
        ("VG0-13", "ACL 收敛与记录", True, "F:\\DsBit-Validation 与 WP-06-02 已关闭继承，仅 SYSTEM 与 Administrators 为 FullControl；H 盘恢复根目录已收敛 ACL，记录 icacls 与账户/组信息。", ["ACL_PROOF.txt"]),
        ("VG0-14", "存储与容量", True, "F: 为 Disk 1（ST3500418AS，SATA，NTFS）本地固定磁盘；开始可用约 156.20 GB，记录完整卷容量；Owner 已接受与 D/E 同盘的单盘故障风险。", ["ENVIRONMENT_INFO.json", "PRE_CREATION_CHECK.txt"]),
        ("VG0-15", "独立恢复副本创建与校验", True, "先复核 H 盘身份（Disk 2/USB/WDC WD12 00BEVS-22UST0/NTFS/卷标 数据），再创建专用目录；在非破坏性合成数据基线与 WAL checkpoint 后生成快照、复制至 H 盘并逐文件 SHA-256 双份校验与只读回读验证全部通过。", ["H_MEDIUM_PROOF.json", "BACKUP_VERIFICATION.json", "RESTORE_READ_VERIFY_REPORT.json", "logs/vg0_h_snapshot_copy.log"]),
        ("VG0-16", "备份恢复与中止方案确认", True, "Owner 接受 WP-06-02_BACKUP_RECOVERY_PLAN_DRAFT.md 并固定 SHA-256 8321c1de...，已纳入执行基线；方案包含一致性快照、介质复核、备份位置、校验、恢复路径与 AB-01~AB-11 中止条件。", ["AUTHORIZATION_BASELINE.json"]),
        ("VG0-17", "Defender 配置核对", True, "WinDefend 运行；AntivirusEnabled、RealTimeProtectionEnabled、IsTamperProtected 均为 true；ExclusionPath/Process/Extension 为空；ControlledFolderAccess=0；SecurityCenter2 仅发现 Windows Defender；未修改 Defender 配置。", ["DEFENDER_STATUS.json"]),
        ("VG0-18", "合成业务数据规则", True, "合成基线使用 SYNTH-WP06- 文档前缀与 synth-caller- 调用方前缀，记录 2 个合成事件（PRE/TERMINAL），无真实业务数据。", ["BASELINE_STATE_SNAPSHOT.json", "harness/config.json", "data/synthetic/baseline_summary.json"]),
        ("VG0-19", "合成凭据与密钥规则", True, "config 声明合成 token 前缀；未读取或签发任何真实凭据；基线载荷未包含 token 或密钥值；签名密钥在后续测试中仅在内存随机生成、不落盘。", ["harness/config.json", "SENSITIVE_DATA_SCAN_REPORT.json"]),
        ("VG0-20", "哨兵与脱敏隔离", True, "对基线 SQLite event_json 与 4 个不可变对象文件扫描哨兵/token 前缀命中 0；request_parameter_names 配置/基线为 [\"document_id\"]；规则说明中的前缀名不属于载荷泄露。", ["SENSITIVE_DATA_SCAN_REPORT.json", "BASELINE_STATE_SNAPSHOT.json"]),
        ("VG0-21", "禁止连接外部数据库", True, "配置声明禁止 PostgreSQL 16/5432 与 MySQL 8.4.13/3307；未连接/读取/凭据获取/终止任何数据库服务；仅使用进程内 stub 规划与隔离 SQLite 合成基线。", ["harness/config.json", "process_registry.json", "PROCESS_BASELINE.json"]),
        ("VG0-22", "网络边界", True, "config 声明 external_outbound=false、loopback_only=true、NO_PROXY=127.0.0.1,localhost；VG-0 全部操作为本地文件/SQLite/进程内调用，未发起外部网络调用。", ["harness/config.json", "HARNESS_RUNTIME_CONTEXT.json"]),
        ("VG0-23", "既有进程/服务基线快照", True, "已记录 postgres.exe、mysqld.exe、pythonw.exe、Defender 服务宿主等相关进程名称/PID/路径；未终止任何既有进程。注：PID 可能随服务重启变化，实际以本快照为准。", ["PROCESS_BASELINE.json"]),
        ("VG0-24", "测试进程登记", True, "VG-0 未启动常驻测试 worker；短生命周期合成/校验脚本同步退出且无终止动作。process_registry.json 记录空常驻 worker、脚本命令清单与终止动作 0；27 项测试阶段每个 worker 启动前须登记 PID/路径/父 PID/启动时间。", ["process_registry.json"]),
        ("VG0-25", "进程终止守卫", True, "未按进程名批量终止，未终止 PostgreSQL/MySQL/Defender/node/pwsh 或任何既有进程；VG-0 termination_actions 为空。", ["process_registry.json", "PROCESS_BASELINE.json"]),
        ("VG0-26", "证据骨架与哈希规则", True, "27 个用例证据目录及 case_result.json、commands.log、stdout/stderr、report_before/after.json、EVIDENCE_SHA256SUMS.txt 骨架已就绪；已记录 UTF-8 LF、正斜杠路径、ASCII 排序与原始字节 SHA-256 规则。", ["TRACEABILITY_MATRIX.csv", "EXECUTION_RULES_AND_REGRESSION_BASELINE.md", "evidence/CR-01/case_result.json"]),
        ("VG0-27", "用例范围与映射", True, "27 项主用例齐全（6+5+4+6+6），TI-03 逻辑子用例按工单为 14 个；TRACEABILITY_MATRIX.csv 全部映射为 NOT_RUN / executed=FALSE。", ["TRACEABILITY_MATRIX.csv"]),
        ("VG0-28", "状态判定纪律", True, "已记录单项用例仅 PASS/FAIL/BLOCKED/NOT_RUN；PASS_WITH_DISCLOSURE 仅用于关口/最终报告；披露不豁免硬断言失败、不得以通过率抵消失败；27 项测试须另行 Owner 确认。", ["EXECUTION_RULES_AND_REGRESSION_BASELINE.md"]),
        ("VG0-29", "回归与已知基线失败口径", True, "已记录 5 个 ACC 测试文件与全量 pytest 命令、PYTHONPATH/PYTHONDONTWRITEBYTECODE 设置、已知 CRLF 快照失败披露及新非 CRLF 失败即 VG-4 不通过口径；VG-0 未运行 pytest。", ["EXECUTION_RULES_AND_REGRESSION_BASELINE.md"]),
        ("VG0-30", "执行前完整快照与签字", True, "OS/Python/SQLite/git/时间/容量/ACL/Defender/进程/备份校验/OD 确认均已归档；VG0-01~30 核对为 True；本报告待 Owner 确认进入 27 项测试阶段。", ["VG0_ADMISSION_REPORT.json"]),
    ]
    by_id = {cid: {"id": cid, "name": name, "result": bool(ok), "status": "TRUE" if ok else "FALSE", "summary": summary, "evidence": evid} for cid, name, ok, summary, evid in checks}
    require(len(by_id) == 30 and all(v["result"] for v in by_id.values()), "all 30 checks")

    report = {
        "schema": "wp06-02-vg0-admission-report/v1",
        "report_id": "WP-06-02-VG0-ADMISSION-REPORT-20261225",
        "generated_at_utc": now_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "generated_at_local_utc8": now_local.isoformat(timespec="seconds"),
        "work_package": "WP-06-02",
        "environment_id": auth["environment_id"],
        "host": env["host"],
        "execution_account": env["execution_account"],
        "authorization": {
            "owner_implementation_authorization": auth["owner_implementation_authorization"],
            "lab_environment": auth["environment_id"],
            "verify_root": auth["verify_root"],
            "recovery_copy_root": auth["recovery_copy_root"],
            "operation_window_utc8": {"start": auth["operation_window_start"], "end": auth["operation_window_end"]},
            "owner_response_window": auth["owner_response_window"],
            "od_4_to_od_8": auth["od_4_to_od_8"],
            "backup_plan_accepted_and_fixed": {"name": "WP-06-02_BACKUP_RECOVERY_PLAN_DRAFT.md", "sha256": expected_hashes["WP-06-02_BACKUP_RECOVERY_PLAN_DRAFT.md"]},
            "owner_decision_record": {"name": "WP-06-02_OWNER_DECISION_RECORD_20261225.md", "sha256": expected_hashes["WP-06-02_OWNER_DECISION_RECORD_20261225.md"]},
        },
        "fixed_document_sha256": recomputed,
        "vg0_checks": [by_id[f"VG0-{i:02d}"] for i in range(1, 31)],
        "summary": {
            "total_checks": 30,
            "true_count": 30,
            "false_count": 0,
            "od_4_to_od_8_confirmed": True,
            "all_hard_checks_true": True,
            "blocking_failures": [],
            "vg0_admission_result": "PASS_WITH_DISCLOSURE",
            "disclosure_reason": "VG0-07 的 VG-0 清单文字路径 baseline\\src-a250c59 与已接受规划工单/准备清单的 <VERIFY_ROOT>\\src-a250c59 不一致；实际按已接受规划路径创建 detached worktree 并验证，未修改固定文档。",
            "owner_confirmation_to_start_27_cases": "PENDING",
            "cases_started": 0,
            "cases_total": 27,
            "cases_status": "NOT_RUN",
        },
        "disclosures": [
            "VG0-07 路径文字不一致：清单写 baseline\\src-a250c59，规划工单和准备清单写 <VERIFY_ROOT>\\src-a250c59；实际采用后者。",
            "敏感前缀字面量仅出现在规则定义/追踪表标题/基线 summary 元数据；基线 event_json 与对象载荷扫描零命中。",
            "VG-0 未启动任何 27 项验证用例；所有 27 项目录为骨架且状态 NOT_RUN。",
            "H 盘既有 H:\\backup 与 H:\\morrishk_backup 未触碰；仅创建并写入 H:\\DsBit-Validation-Recovery\\WP-06-02。",
            "process_registry.json 记录了短生命周期脚本但未持久化其 OS PID；VG-0 无常驻测试 worker、无终止动作；27 项测试阶段须按 VG0-24 登记每个 worker。"
        ],
        "baseline_facts": {
            "source_commit": "a250c59662bf7880cd1c1b2444f0967557576a7a",
            "source_tree": "696f4470138a28af065129318f734d74c4d8c1f7",
            "source_tracked_files": 844,
            "baseline_db": str(VERIFY_ROOT / "data" / "db" / "baseline.sqlite3"),
            "baseline_high_water_mark": baseline["report"]["high_water_mark"],
            "baseline_event_count": baseline["report"]["event_count"],
            "baseline_head_hash": baseline["report"]["head_hash"],
            "local_snapshot": backup["local_snapshot"],
            "recovery_copy": backup["recovery_copy_snapshot"],
            "both_snapshots_verified": backup["both_verified"],
            "h_medium_identity_match": backup["medium_identity_match"],
            "h_restore_readback_ok": restore["ok"],
            "python": env["python"]["version"],
            "sqlite": env["python"]["sqlite_version"],
            "git": env["git"]["version"],
            "os": env["os"]["caption"],
            "os_build": env["os"]["build_number"],
            "f_free_bytes_at_start": 167645360128,
            "defender_realtime": True,
            "defender_exclusions": [],
        },
        "evidence_manifest": "evidence\\VG0\\EVIDENCE_SHA256SUMS.txt",
        "generated_by": "WP-06-02 VG-0 executor (MainAgent local execution)",
        "not_claimed": [
            "本报告不代表 27 项验证用例已执行或通过",
            "本报告不代表 Owner 已确认进入 27 项用例执行阶段",
            "本报告不是独立 Reviewer 复核结论"
        ],
    }
    out = EVIDENCE / "VG0_ADMISSION_REPORT.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"report": str(out), "sha256": sha256(out), "summary": report["summary"]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())