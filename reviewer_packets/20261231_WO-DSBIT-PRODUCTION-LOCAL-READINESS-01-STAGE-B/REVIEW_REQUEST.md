# 审核请求：WO-DSBIT-PRODUCTION-LOCAL-READINESS-01 阶段 B

| 字段 | 内容 |
|---|---|
| 请求日期 | 2026-12-31（Asia/Shanghai） |
| 工单 | `WO-DSBIT-PRODUCTION-LOCAL-READINESS-01` v1.0（P1） |
| 审核包类型 | 阶段 B 最小修复实施审核包（B1 性能 + B2a Parser 校验 + B2b Admin 错误保留） |
| 审核包路径 | `reviewer_packets/20261231_WO-DSBIT-PRODUCTION-LOCAL-READINESS-01-STAGE-B/` |
| 审核分支 | `review/20261231-wo-dsbit-production-local-readiness-01-stage-b` |
| 审核分支基线 | `b55e1785df76ab47d84531f90f61145212626087`（Stage A 审核提交） |
| 审核仓库 | `git@github.com:esanwu-bot/morrishk-site-upgrade-review.git` |
| 阶段 B 授权 | Owner `OWNER_AUTHORIZED`：B1/B2a/B2b 全部获准实施，不再拆分申请 |
| 业务源码状态 | 仅本地隔离分支提交：Admin `b66206c28a8eca46ecd80e727f323963a48b5f39`（`feat/wo-dsbit-readiness-01-stage-b`，基于 `f9bce6c`）；Parser `86bd55209b1ef521a511dee9049c6bba582ac514`（`feat/wo-dsbit-readiness-01-b2a-zero-param`，基于 `55852f1`）。**未 Push、未 PR、未 Merge、未部署** |
| 仍未授权 | 生产数据库、云服务器、OAuth/Keycloak、Morrishk 真实 Provider、数据库结构或权限变更、业务源码 Push/PR/Merge/部署，全部 `NOT_GRANTED` |
| 包状态 | `STAGE_B_REVIEW_PACKET_PUSHED_FOR_OWNER_REVIEW` |

## 审核目的与范围

本审核包提交 `WO-DSBIT-PRODUCTION-LOCAL-READINESS-01` 阶段 B 三项已授权修复的代码差异、测试结果与验收证据，供 Owner/独立复核方核对：

1. **B1 Results 性能**：单次 `list_artifact_reviews` + 内存最新审核索引是否消除 190 次逐条查询；同一规范 Run 7 次 HTTP 中位耗时是否 ≤ 1,000 ms；响应字段/内容/权限/数据完整性是否与基线不变（不得删字段或减数据换性能）。
2. **B2a Parser 零参数表 DuckDB 身份校验**：空参数表是否正确通过且非空表仍严格校验身份；是否覆盖空表、正确身份、缺失身份、错误身份、混合身份；真实 `32F8104` 是否从误报失败恢复为合法 COMPLETED（0 参数不伪造）、原成功 `74FCT` 是否回归一致、Quick Start Guide 是否仍保持 `PARSE_EMPTY` 失败。
3. **B2b Admin parse 失败错误保留**：Admin 是否将 parse 失败 manifest 的嵌套 `source.pdf` 副本按 `DUPLICATE_SOURCE_PDF` 排除并保留原始 `PARSE_EMPTY`；是否保持 FAILED 状态、不登记额外 Artifact、不把失败改为成功；未知 PDF 与副本 SHA 不一致是否仍 fail-closed。
4. **回归与边界**：原 178 项本地试点测试是否全部保持通过；是否存在未授权修改；是否未触碰生产/云/OAuth/Keycloak/Morrishk Provider/数据库结构权限/业务源码远端。
5. 核对包根与 `DELIVERY/` 的 SHA-256 清单、复算记录、代码差异与原始日志/JSON 一致。

## 交付材料索引

- `DELIVERY/WORK_ORDER.md`：工单与 Owner 阶段 B 授权范围；
- `DELIVERY/GIT_STATE.txt`：业务源码/审核 worktree 分支、提交、clean 状态、端口与本地试点数据库只读复核；
- `DELIVERY/COMMANDS_AND_EXIT_CODES.txt`：阶段 B 实际命令与退出码摘要；
- `DELIVERY/REPORTS/LOCAL_READINESS_B1_RESULTS_PERFORMANCE_REPORT.md`：B1 报告；
- `DELIVERY/REPORTS/LOCAL_READINESS_B2A_ZERO_PARAM_DUCKDB_FIX_REPORT.md`：B2a 报告；
- `DELIVERY/REPORTS/LOCAL_READINESS_B2B_PARSE_EMPTY_ADMIN_FIX_REPORT.md`：B2b 报告；
- `DELIVERY/REPORTS/LOCAL_READINESS_STAGE_B_SUMMARY.md`：阶段 B 汇总与披露；
- `DELIVERY/REPORTS/LOCAL_READINESS_STAGE_B_SHA256SUMS.txt`：本地证据 SHA-256 清单；
- `DELIVERY/EVIDENCE/changes/`：Admin/Parser 本地提交元数据与完整 diff；
- `DELIVERY/EVIDENCE/b1/`：基准/基线响应采集/对比脚本、基线响应、修复后响应、HTTP 与插桩 JSON、对比 JSON；
- `DELIVERY/EVIDENCE/b2a/`：三个 PDF 重测 Run 输出（32F8104、74FCT、BT）、校验脚本与汇总 JSON；
- `DELIVERY/EVIDENCE/b2b/`：真实 `readiness-bt`/`stageb-bt` Admin plan/错误映射校验脚本与 JSON；
- `DELIVERY/EVIDENCE/logs/`：B1/B2a/B2b 校验日志、Admin/Parser pytest 全量日志、pilot E2E 摘要、最终只读检查；
- `DELIVERY/EVIDENCE/packet_src/`：本包根审核请求/工单/命令/Git 状态源文档；
- `DELIVERY/00_FILE_MANIFEST.md`、`DELIVERY/SHA256SUMS.txt`、`DELIVERY/SHA256SUMS_VERIFICATION.txt`：交付目录逐文件清单与 SHA-256 复算；
- 包根 `SHA256SUMS.txt`、`SHA256SUMS_VERIFICATION.txt`：覆盖 `.gitattributes`、`REVIEW_REQUEST.md` 与 `DELIVERY/` 全部文件（包根自身除外）。

## 关键事实摘要

### B1 Results 性能（Admin 提交 b66206c）
- 代码：`service.py` 用单次 `store.list_artifact_reviews(parser_run_id=...)` + 内存 `(target_type,target_id)→latest` 索引替换逐条查询；复用 run artifacts 列表；artifact 校验简述复用。未改路径、`doc.read` 权限、字段或业务语义，无数据库结构/缓存/分页/异步变更。
- 同一规范 Run `ar-20261231T095042-fb9cf4ce`（本地试点库，固定只读 R5 Principal，uvicorn 127.0.0.1:18092 + urllib）：7 次 HTTP 均 200，响应体均 **259,321 bytes**，中位 **588.321 ms**（min 487.676 / max 772.000），**≤ 1,000 ms 验收目标 PASS**；阶段 A 基线中位 12,547.145 ms（约 21.3× 提升）。
- 响应体 SHA-256：`4993ab5ae25e03a251cd1f123e7ce5a5a5af3a72bfd6eab718d8bc63decf18e2`，与阶段 A 记录基线完全一致；与 f9bce6c 基线响应解析后逐字段比较 `diff_count=0`；7 次响应体 SHA 完全一致。
- 插桩：`store.list_artifact_reviews` 1 次 61.861 ms；`store.get_latest_artifact_review` **0 次**（基线 190 次 / 11,218.528 ms / 94.8%）；直接服务调用 435.616 ms；序列化 6.698 ms；`list_artifacts` 2 次（134.019 ms）。
- 权限：R5 HTTP 200；无角色 Principal 返回 403 `FORBIDDEN`；数据量：28 参数 / 162 Evidence 条目 / 21 artifacts（verified=20、not_produced=1）与基线一致。

### B2a Parser 零参数表校验（Parser 提交 86bd552）
- 代码：`lake.py` 中 `parameter_run_identity` 期望改为 `0 if expected_parameters == 0 else 1`；新增 `parameter_identity_missing`（任一身份字段 NULL/空串计数期望 0）与 `parameter_identity_values`（期望 `[]` 或精确当前 Run 四元组）；其余 DuckDB 校验与失败语义保持不变。
- 新增测试 `tests/integration/test_stage_b1_parameter_identity.py` **8 passed**：空表 PASS、正确身份 PASS、缺失身份（NULL/空串×3）FAIL、错误身份 FAIL、混合身份 FAIL、期望空表却有参数行 FAIL；相关 stage_b1 e2e + 新测试 **20 passed**。
- 真实 PDF 重测：`32F8104`（原 FAILED duckdb `parameter_run_identity result 0 != expected 1`）修复后 **COMPLETED / PASS_WITH_WARNINGS**，1 页/1 表/6 candidates/6 evidence/0 隔离参数/0 正式参数，DuckDB PASS（identity result=0 expected=0、missing=0、values=[]），manifest 23 文件哈希/大小校验 OK；成功对照 `74FCT` 保持 COMPLETED / PASS_WITH_WARNINGS（8 页/14 表/426 candidates/426 evidence/28 隔离参数/0 正式参数，DuckDB PASS，28 产物校验 OK）；Quick Start Guide `BT` 保持 **FAILED / parse / PARSE_EMPTY**（未伪造成功）。
- 全量 Parser 测试：1138 passed, 21 skipped, 2 xfailed, 1 failed（既有 CRLF 行尾测试 `test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot`；未修改基线 worktree 55852f1 同样失败；pipeline.py CRLF SHA `86c005...`，LF 归一化后 SHA `3394bb66...` 等于测试期望，属环境行尾问题，非本次修改）。

### B2b Admin 失败原因保留（Admin 提交 b66206c）
- 代码：`parser_run_plan.py` 在 `FAILED` + `failed_stage=parse` + `parser_run_dir is None` 时精确识别 `parse/<run_id>-parse/source.pdf`；SHA 等于 canonical `source_sha256` 时按 `DUPLICATE_SOURCE_PDF` 排除，不登记 Artifact；mismatch 仍抛 `PARSER_RUN_SOURCE_COPY_MISMATCH`，其他 PDF 仍抛 `PARSER_RUN_UNEXPECTED_PDF`。
- 真实 parse-empty Run 验证（`readiness-bt`、`stageb-bt`）：`build_parser_run_plan` 均返回 `run_status=FAILED`、`failed_stage=parse`、`error.code=PARSE_EMPTY`；嵌套 source.pdf 排除且不在 artifacts 中（artifact_count=15）；`_parser_process_error` 返回 `("PARSE_EMPTY", "parser returned zero candidates (empty parse result)", "parse")`，失败状态未被改写。
- 新增 2 项 Admin 测试：直接 plan 负向（mismatch / 未知 PDF 仍 fail-closed）与 in-memory 服务终态（`run_status=FAILED`、`failed_stage=parse`、`error_code=PARSE_EMPTY`、`version.parse_status=FAILED`、无嵌套 source Artifact、parse JSON 正常登记）；`test_parser_run_review.py` 9 passed。

### 回归测试与披露
- Admin 全量（`DS_PILOT_E2E=1`，同原试点命令）：**180 passed, 10 skipped, 0 failed**（原 178 项全部保持通过 + 本次新增 2 项）。
- 披露 1：本地 pilot E2E 测试创建了新的合成夹具（`LOCAL_PILOT_TEST_DATA_NOT_PRODUCTION`），本地试点库行数由执行前 `parser_runs=10 / artifact_reviews=0 / document_artifacts=203 / documents=15 / products=22` 变为 `11 / 0 / 226 / 17 / 24`；规范 Run `ar-20261231T095042-fb9cf4ce` 未受影响（COMPLETED、artifacts=21、reviews=0）；未改 Role/ACL/Schema/Migration，未访问生产。
- 披露 2：Admin 既有真实 Parser 测试仍使用基线 Parser worktree `E:\workspace\icpdf-extractor-stage-b1`（55852f1）；B2a 新逻辑与真实 PDF 重测在独立 Parser worktree（86bd552）执行；B2b 真实 Run 校验只读调用新 Admin 代码。若要求 Admin 真实测试切换到 B2a 新 Parser worktree，需要单独配置并重新运行，本阶段未修改既有测试常量。
- 最终只读复核：既有基线 worktree clean 且 HEAD 未变；新分支 worktree clean；端口 8091/8092/8093/18092 无监听；规范 Run 未变。

## 请求核对事项

1. 核对包根与 `DELIVERY/` SHA-256 清单及复算记录；核对代码 diff 与提交哈希、工作树 clean 状态。
2. 核对 B1 的 7 次 HTTP 基准、与阶段 A/基线响应的字节/字段等价、权限与数据完整性、插桩计数是否支持验收结论。
3. 核对 B2a 的空表/非空表/缺失/错误/混合身份测试和真实 PDF 重测证据，确认未降低 DuckDB 校验标准且未伪造参数或成功。
4. 核对 B2b 对真实 Quick Start Guide `PARSE_EMPTY` 的保留、FAILED 状态与负向 fail-closed 行为。
5. 核对原 178 项测试回归及披露的本地 pilot 测试夹具副作用，核对所有未授权状态未被扩大。

## 结论边界

本审核包仅提交阶段 B 已授权本地修复与验证材料，供 Owner 审核；不构成 Owner 验收，不授权生产数据库/云服务器/OAuth/Keycloak/Morrishk 真实 Provider/数据库结构或权限变更，也不授权业务源码 Push/PR/Merge/部署。审核仓库的提交与推送仅属审核材料交付。
