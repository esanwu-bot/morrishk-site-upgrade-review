# LOCAL_READINESS_B2B_PARSE_EMPTY_ADMIN_FIX_REPORT

- 工单：`WO-DSBIT-PRODUCTION-LOCAL-READINESS-01` 阶段 B（B2b）
- 授权：Owner `OWNER_AUTHORIZED`
- 实施分支：`feat/wo-dsbit-readiness-01-stage-b`（Admin worktree `E:\workspace\.scratch\dsbit-readiness-01-admin`，基于 `f9bce6c441eca15ff4f361c5c4df682691fe320b`）
- 实施提交：`b66206c28a8eca46ecd80e727f323963a48b5f39`（与 B1 同一 Admin 提交）
- 变更文件：`admin/src/dsbit_admin/parser_run_plan.py`；测试 `admin/tests/test_parser_run_review.py`
- 日期：2026-12-31（Asia/Shanghai）

## 1. 根因与修复

parse 阶段失败时（如 Quick Start Guide 的 `PARSE_EMPTY`），Parser 根 manifest 的 `parser_run_id=null`、`parser_run_dir=null`，但 Parser 已在 `parse/<run_id>-parse/source.pdf` 留有与 canonical `input/source.pdf` SHA-256 相同的副本。旧版 Admin 仅在 `parser_run_dir` 非空时识别重复 source 副本，否则落入 `lower.endswith(".pdf")` 分支抛出 `PARSER_RUN_UNEXPECTED_PDF`，覆盖了 manifest 中的真实 `PARSE_EMPTY`。

最小修复：
1. 统一确定 `source_copy_name`：当根 manifest 提供非空 `parser_run_dir` 时沿用既有 `f"{parser_run_dir}/source.pdf"`；仅当 `run_status == "FAILED"`、`failed_stage == "parse"` 且 `parser_run_dir is None` 时，精确识别 `f"parse/{run_id}-parse/source.pdf"`。
2. 该路径 SHA-256 等于规范 `source_sha256` 时，按既有分类加入 excluded（`category="DUPLICATE_SOURCE_PDF"`，不登记额外 Artifact 行）；若 SHA 不一致仍抛 `PARSER_RUN_SOURCE_COPY_MISMATCH`；其他任何 PDF 仍抛 `PARSER_RUN_UNEXPECTED_PDF`。
3. 保持 `run_status=FAILED` / `failed_stage=parse` / `error.code=PARSE_EMPTY` 语义，不改变 Parser Run 与 Artifact 状态机，不将失败改为成功。

## 2. 验证结果

### 2.1 真实 parse-empty Parser Run（Quick Start Guide）

脚本：`b2b/verify_parse_empty_admin_plan.py`；结果：`b2b/parse_empty_plan_verification.json`、`logs/b2b_plan_verify.log`。

对阶段 A 的 `readiness-bt` 与阶段 B 重跑的 `stageb-bt`（均为真实 Parser `PARSE_EMPTY` 输出目录）只读调用修复后的 `build_parser_run_plan` 与 `_parser_process_error`：

| 项目 | `readiness-bt` | `stageb-bt` |
|---|---|---|
| `plan.run_status` | FAILED | FAILED |
| `plan.failed_stage` | parse | parse |
| `plan.error.code` / message | `PARSE_EMPTY` / `parser returned zero candidates (empty parse result)` | 同左 |
| 嵌套 `parse/<run_id>-parse/source.pdf` | excluded as `DUPLICATE_SOURCE_PDF`，不在 artifacts 中 | 同左 |
| Artifact 数量 | 15（输入 PDF/JSON、parse JSON、QC、root manifest；无额外 source 副本） | 15 |
| `_parser_process_error` 映射 | `("PARSE_EMPTY", "parser returned zero candidates (empty parse result)", "parse")` | 同左 |
| 失败状态是否被改写 | 否，保持 FAILED | 否，保持 FAILED |

结论：Quick Start Guide 的失败原因正确保留为 `PARSE_EMPTY`，不再被 `PARSER_RUN_UNEXPECTED_PDF` 覆盖，也未变成成功。

### 2.2 新增自动化测试（Admin）

在 `admin/tests/test_parser_run_review.py` 新增：
1. `test_parse_stage_failure_duplicate_source_copy_and_unknown_pdf`：
   - parse 失败 manifest + 嵌套相同 SHA 副本 → plan FAILED/parse/`PARSE_EMPTY`，副本被 excluded 为 `DUPLICATE_SOURCE_PDF`，不进入 artifacts；
   - 嵌套副本 SHA 不一致 → 仍抛 `PARSER_RUN_SOURCE_COPY_MISMATCH`；
   - 真正的未知 PDF（`misc/extra.pdf`）→ 仍抛 `PARSER_RUN_UNEXPECTED_PDF`。
2. `test_parse_empty_manifest_service_preserves_parse_error_and_failed_status`：
   - 通过 in-memory Admin harness + `StaticRunner` 写出 parse 阶段失败 manifest 并启动 Parser Run；
   - 终态 `run_status=FAILED`、`failed_stage=parse`、`error_code=PARSE_EMPTY`、`error_message` 含 "zero candidates"、`version.parse_status=FAILED`；无嵌套 source 副本 Artifact；parse JSON Artifact 正常登记。

测试结果：
- `pytest tests/test_parser_run_review.py -q`：**9 passed**（含 7 项既有测试 + 2 项新增测试）。
- Admin 全量（`DS_PILOT_E2E=1`）：**180 passed, 10 skipped, 0 failed**（原 178 项全部保持通过 + 本次新增 2 项）。
- 日志：`logs/admin_pytest_full_with_pre_pilot_e2e.log`。

## 3. 证据文件

- 代码差异：`changes/admin_stage_b.diff`、`changes/admin_commit.txt`
- 真实 Run 校验：`b2b/verify_parse_empty_admin_plan.py`、`b2b/parse_empty_plan_verification.json`、`logs/b2b_plan_verify.log`
- Admin 测试日志：`logs/admin_pytest_full_with_pre_pilot_e2e.log`、`logs/admin_pytest_full_without_e2e.log`
