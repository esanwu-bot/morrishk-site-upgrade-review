# LOCAL_READINESS_STAGE_B_SUMMARY

- 工单：`WO-DSBIT-PRODUCTION-LOCAL-READINESS-01` v1.0（P1，本地生产准备修复与验证）
- 阶段：**阶段 B 已按 Owner `OWNER_AUTHORIZED` 完成 B1 / B2a / B2b 全部三项**；待 Owner 审核
- 日期：2026-12-31（Asia/Shanghai）
- 环境：Windows 本地开发环境 / 本地 PostgreSQL `dsbit_production_pilot_local` / `D:\Program Files (x86)\python\python.exe` 3.13.15
- 边界：仅本地代码修复、本地测试与现有本地试点数据；未连接或修改生产数据库，未改 Role/ACL/Schema/Migration，未触碰 OAuth/Keycloak、云服务器或 Morrishk 真实 Provider，未 Push/PR/Merge 业务源码，未部署。

## 1. 三项实施与验收结果

| 工作项 | 分支 / 提交 | 代码变更 | 验收结果 | 报告 |
|---|---|---|---|---|
| **B1** Results 性能优化 | Admin `feat/wo-dsbit-readiness-01-stage-b` @ `b66206c28a8eca46ecd80e727f323963a48b5f39`（基于 `f9bce6c`） | `service.py`：单次 `list_artifact_reviews` + 内存最新审核索引；复用 run artifacts 列表；artifact 校验简述只算一次 | 7 次 HTTP 中位 **588.321 ms ≤ 1,000 ms**（阶段 A 12,547.145 ms）；响应 259,321 bytes 且 SHA 与阶段 A 基线完全一致 `4993ab5a...`；与基线逐字段比较 `diff_count=0`；7 次均 HTTP 200 且响应体完全相同；无角色 403 FORBIDDEN；`list_artifact_reviews=1`、`get_latest_artifact_review=0`（原 190 次） | `LOCAL_READINESS_B1_RESULTS_PERFORMANCE_REPORT.md` |
| **B2a** 零参数表 DuckDB 身份校验修复 | Parser `feat/wo-dsbit-readiness-01-b2a-zero-param` @ `86bd55209b1ef521a511dee9049c6bba582ac514`（基于 `55852f1`） | `src/icpdf/stage_b1/lake.py`：空表 `parameter_run_identity` 期望 0 / 非空期望 1；新增 `parameter_identity_missing` 与 `parameter_identity_values` 精确校验 | 新增 8 项测试全部通过（空表、正确身份、缺失身份×3、错误身份、混合身份、期望空表却有行 fail-closed）；原失败 PDF `32F8104` 重测 **COMPLETED / PASS_WITH_WARNINGS**、0 隔离参数、0 正式参数、DuckDB PASS、23 个产物哈希/大小全部校验 OK；成功 PDF `74FCT` 回归 COMPLETED / 8 页 14 表 426 candidates 426 evidence 28 参数 / DuckDB PASS / 28 产物校验 OK；Quick Start Guide 仍 FAILED / parse / `PARSE_EMPTY` | `LOCAL_READINESS_B2A_ZERO_PARAM_DUCKDB_FIX_REPORT.md` |
| **B2b** Admin 失败原因保留 | 同 Admin `b66206c` | `parser_run_plan.py`：parse 失败且 `parser_run_dir=null` 时精确识别 `parse/<run_id>-parse/source.pdf`，SHA 与 canonical 相同则按 `DUPLICATE_SOURCE_PDF` 排除；mismatch 仍报错；未知 PDF 仍拒绝 | 真实 `readiness-bt` / `stageb-bt` Run 校验：plan 为 FAILED/parse，`error.code=PARSE_EMPTY`，`_parser_process_error` 返回 `PARSE_EMPTY` + failed_stage parse，失败状态未被改写；新增 2 项测试通过（真实 plan + 服务终态；未知 PDF/mismatch 负向保留） | `LOCAL_READINESS_B2B_PARSE_EMPTY_ADMIN_FIX_REPORT.md` |

## 2. 回归测试汇总

| 套件 | 结果 | 日志 |
|---|---|---|
| Admin 全量（`DS_PILOT_E2E=1`，与本地试点原命令一致） | **180 passed, 10 skipped, 0 failed**（原试点 178 项全部保持通过 + 本次新增 2 项） | `logs/admin_pytest_full_with_pre_pilot_e2e.log` |
| Admin 全量（不启用 pilot E2E） | 177 passed, 13 skipped, 0 failed | `logs/admin_pytest_full_without_e2e.log` |
| Admin `test_parser_run_review.py` | 9 passed | 包含在 Admin 全量中 |
| Parser 相关回归（`test_stage_b1_e2e.py` + 新 B2a 测试） | 20 passed | 见 Parser 全量日志及测试文件 |
| Parser 全量 | 1138 passed, 21 skipped, 2 xfailed, 1 failed（既有 CRLF 行尾测试，见下披露） | `logs/parser_pytest_full.log` |

### 必须披露的事项

1. **本地试点回归副作用（已披露）**：按原试点命令（`DS_PILOT_E2E=1`）运行 Admin 全量测试时，其中的本地 PostgreSQL E2E 测试向本地 `dsbit_production_pilot_local` 创建了新的合成测试夹具（LOCAL_PILOT_TEST_DATA_NOT_PRODUCTION）。只读复核显示行数由执行前的 `parser_runs=10 / artifact_reviews=0 / document_artifacts=203 / documents=15 / products=22` 变为执行后的 `parser_runs=11 / artifact_reviews=0 / document_artifacts=226 / documents=17 / products=24`。规范 Run `ar-20261231T095042-fb9cf4ce` 未受影响（仍 COMPLETED、artifacts=21、reviews=0）；未修改任何 Role/ACL/Schema/Migration，未访问生产。该副作用仅限本地试点测试数据，未删除/清理以保留可追溯性。
2. **Parser 全量唯一失败为既有环境行尾问题**：`tests/unit/test_assembly.py::test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot` 在本次 Parser 分支与未修改的基线 worktree `E:\workspace\icpdf-extractor-stage-b1`（55852f1）上同样失败。仓库 `core.autocrlf=true` 使 `pipeline.py` 为 CRLF（SHA `86c005...`），测试期望 LF 快照 `3394bb66...`；CRLF→LF 归一化后哈希正好等于期望值。与 B2a 修改无关，未修改该测试或基线。
3. 测试关联说明：Admin 的既有真实 Parser 测试仍指向基线 Parser worktree `E:\workspace\icpdf-extractor-stage-b1`（55852f1），B2a 的新逻辑测试与真实 PDF 重测在独立 Parser worktree `E:\workspace\.scratch\dsbit-readiness-01-parser`（86bd552）执行；B2b 真实 Run 校验读取阶段 A/B 的 parse-empty 输出目录，只读调用新 Admin 代码。
4. 审批边界：业务源码仓库（`https://codeup.aliyun.com/.../icpdf-extractor`）未 Push/PR/Merge；仅在本地隔离分支提交 `b66206c`（Admin）与 `86bd552`（Parser）。生产数据库、云服务器、OAuth/Keycloak、Morrishk 真实 Provider、数据库结构/权限变更、业务源码 Push/PR/Merge/部署全部仍为 `NOT_GRANTED`。

## 3. 最终只读边界检查

`logs/final_readonly_checks.txt` 记录：
- 既有基线 worktree `dsbit-production-pilot-local`（f9bce6c）与 `icpdf-extractor-stage-b1`（55852f1）均 clean、HEAD 未变；
- 阶段 B 新 worktree Admin（`feat/wo-dsbit-readiness-01-stage-b` @ b66206c）与 Parser（`feat/wo-dsbit-readiness-01-b2a-zero-param` @ 86bd552）均 clean；
- 端口 8091 / 8092 / 8093 / 18092 无监听；
- 规范 Run 保持 `COMPLETED / artifacts=21 / reviews=0`。

## 4. 交付物清单（证据目录 `E:\workspace\.scratch\wo-dsbit-production-local-readiness-01-stage-b`）

- 报告：`LOCAL_READINESS_B1_RESULTS_PERFORMANCE_REPORT.md`、`LOCAL_READINESS_B2A_ZERO_PARAM_DUCKDB_FIX_REPORT.md`、`LOCAL_READINESS_B2B_PARSE_EMPTY_ADMIN_FIX_REPORT.md`、`LOCAL_READINESS_STAGE_B_SUMMARY.md`（本文件）
- 代码差异与提交：`changes/admin_stage_b.diff`、`changes/admin_commit.txt`、`changes/parser_b2a.diff`、`changes/parser_commit.txt`
- B1 证据：`b1/`（脚本、基线/修复后响应、基准 JSON、对比 JSON、日志）
- B2a 证据：`b2a/`（3 个重测 Run 目录与校验 JSON、脚本）、`logs/stageb-*.cli.log`
- B2b 证据：`b2b/`（真实 parse-empty 校验脚本与 JSON）
- 测试与边界日志：`logs/`（Admin/Parser 测试日志、pilot E2E 摘要、最终只读检查）
- SHA-256 清单与独立审核包：见根目录 `LOCAL_READINESS_STAGE_B_SHA256SUMS.txt` 及审核仓库分支 `review/20261231-wo-dsbit-production-local-readiness-01-stage-b` 下 `reviewer_packets/20261231_WO-DSBIT-PRODUCTION-LOCAL-READINESS-01-STAGE-B/`。

## 5. 结论

阶段 B 三项已按授权范围完成：B1 性能目标达成且响应/权限/数据完整性不变；B2a 修复空参数表误报且保持严格非空校验与真实解析失败语义；B2b 保留 Quick Start Guide 的 `PARSE_EMPTY` 并保持 FAILED 状态。原 178 项本地试点测试全部保持通过（含新增 2 项共 180 passed / 0 failed）。未授权事项边界未被扩大，等待 Owner 审核。
