# 审核请求：WO-DSBIT-PRODUCTION-LOCAL-READINESS-01 阶段 A

| 字段 | 内容 |
|---|---|
| 请求日期 | 2026-12-31（Asia/Shanghai） |
| 工单 | `WO-DSBIT-PRODUCTION-LOCAL-READINESS-01` v1.0（P1） |
| 审核包类型 | 阶段 A 只读调查审核包（性能 + PDF 失败原因） |
| 审核包路径 | `reviewer_packets/20261231_WO-DSBIT-PRODUCTION-LOCAL-READINESS-01-STAGE-A/` |
| 审核分支 | `review/20261231-wo-dsbit-production-local-readiness-01-stage-a` |
| 审核分支基线 | `6fdfb397b632b03035e54293b46a5397a7026ca4`（`review/20261231-wo-dsbit-production-local-deployment-pilot-01` 审核提交） |
| 审核仓库 | `git@github.com:esanwu-bot/morrishk-site-upgrade-review.git` |
| 工单执行授权 | Owner 在本对话明确回复“批准阶段A”（仅阶段 A 只读调查） |
| 阶段 B 状态 | `NOT_GRANTED`（未进入；未修改任何业务/解析器源码） |
| 业务源码基线 | Admin/试点 worktree `f9bce6c441eca15ff4f361c5c4df682691fe320b`（未 Push、未 Merge、未部署）；Parser 基线 `55852f126d50971c67c42f0c2613ae585217adfd`（未修改） |
| 包状态 | `STAGE_A_REVIEW_PACKET_PUSHED_FOR_OWNER_REVIEW` |

## 审核目的与范围

本审核包仅提交 `WO-DSBIT-PRODUCTION-LOCAL-READINESS-01` **阶段 A 只读调查**报告与原始证据，供 Owner/独立复核方核对：

1. **A1 Results 接口性能**：是否以实际基准定位 `/api/parser-runs/{id}/results` 约 12.5 秒 / 259,321 bytes 的真实瓶颈；最小修复方案是否保持 API 路径、权限、响应字段和业务语义不变，不通过删字段/减数据/降完整性规避性能问题。
2. **A2 PDF 失败原因**：是否分别定位 `BT-MSPAUDSINK__Bluetooth_20_26_20MSP430_QSG.pdf` 的 `PARSE_EMPTY` 与 `32F8104-CNR__32F8104.pdf` 的 `DUCKDB_VERIFICATION_FAILED`，正确区分文件不兼容、解析器缺陷、空数据与校验逻辑错误，并明确是否需要代码修复及对其他 PDF 的影响；是否未将原始文件正文/敏感业务内容写入报告或日志。
3. **阶段 A 边界**：是否严格只读，未修改源代码、数据库、配置、解析数据，未进入阶段 B，未触碰生产、云服务器、OAuth/Keycloak、业务源 Push/Merge/部署。
4. 核对阶段 A 报告、原始基准/日志、SHA-256 清单与复算记录一致，审核包可独立复核。

## 交付材料索引

- `DELIVERY/WORK_ORDER.md`：工单正文与授权状态（阶段 A 已获批、阶段 B 未授权）；
- `DELIVERY/GIT_STATE.txt`：业务源/解析器 worktree 只读状态、审核分支基线与端口/数据库只读复核；
- `DELIVERY/COMMANDS_AND_EXIT_CODES.txt`：阶段 A 实际执行的只读检查、基准、Parser 探测命令及退出码摘要；
- `DELIVERY/REPORTS/LOCAL_READINESS_A1_RESULTS_PERFORMANCE_REPORT.md`：A1 性能调查报告；
- `DELIVERY/REPORTS/LOCAL_READINESS_A2_PDF_FAILURE_ANALYSIS.md`：A2 PDF 失败分析报告；
- `DELIVERY/REPORTS/LOCAL_READINESS_STAGE_A_SUMMARY.md`：阶段 A 汇总与拟议阶段 B 最小实施范围；
- `DELIVERY/REPORTS/LOCAL_READINESS_STAGE_A_SHA256SUMS.txt`：原始调查证据本地 SHA-256 清单（44 文件）；
- `DELIVERY/EVIDENCE/a1_benchmark/`：Results HTTP 基准原始 JSON（7 次请求）、插桩耗时分解 JSON、批量查询对照实测 JSON 及采集脚本；
- `DELIVERY/EVIDENCE/a2_pdf_probe/`：PDF 结构/解析摘要、Admin plan 只读探针输出、三个新探测 Run 的 CLI 日志及关键 run 产物（`run_manifest.json`、`logs/execution.log`、`domain/domain_result.json`、`lake/duckdb_verification.json`、parse 阶段 `tables.json`/`candidates.json`/`boundary_decisions.json` 等）；
- `DELIVERY/EVIDENCE/logs/`：A1 基准运行日志与 A2 结构摘要日志；
- `DELIVERY/00_FILE_MANIFEST.md`、`DELIVERY/SHA256SUMS.txt`、`DELIVERY/SHA256SUMS_VERIFICATION.txt`：交付目录逐文件清单与 SHA-256 复算；
- 包根 `SHA256SUMS.txt`、`SHA256SUMS_VERIFICATION.txt`：覆盖 `.gitattributes`、`REVIEW_REQUEST.md` 与 `DELIVERY/` 全部文件（包根自身除外）。

## 关键事实摘要

### A1（详细见 A1 报告）

- 规范 Run `ar-20261231T095042-fb9cf4ce`，同一数据集；7 次真实 HTTP GET 均 200，响应体均 **259,321 bytes**，中位耗时 **12547.145 ms**（min 12213.926 / max 13181.087）。
- 插桩分解：`get_latest_artifact_review` 被调用 **190 次**（162 Evidence + 28 参数），累计 **11218.528 ms**，占服务总耗时 11830.825 ms 的 **94.8%**；每次调用新建 PostgreSQL 连接（非事务上下文）再执行单行点查询，是主瓶颈。
- 非瓶颈：JSON 序列化 6.3 ms；262 KB 响应 `parameters` 占 232,048 bytes（89.5%）；未返回完整 426 条 raw evidence，仅 162 条引用条目及 links。
- 次要冗余：`list_artifacts` 3 次（同 run 重复 2 次 + 按 version 1 次）；4 个 JSON 先 `verify` 再 `read_bytes` 重复完整读取/哈希；`artifact_verification_summary` 重复计算 21 次 `_artifact_verification_brief`。
- 建议阶段 B 最小修复 M1：循环前单次 `list_artifact_reviews(parser_run_id=...)` 建 `(target_type,target_id)→latest revision` 内存索引，保持无记录 PENDING/0 语义；只读实测批量查询中位 68.7 ms，估算总耗时约 0.68–0.75 秒（待阶段 B 同数据集实测验证，不承诺最终阈值）。M2 复用 artifacts 列表/合并 verify+read/复用校验简述。不删除响应字段、不改权限或完整性、不预用分页/缓存/异步/数据库结构变更。

### A2（详细见 A2 报告）

- **BT-MSPAUDSINK PDF**（21,947 bytes，SHA-256 `19b943e2...`，2 页原生文本，未加密，0 图像）：Parser 未识别到被接受表格（tables=0、candidates=0），parse 阶段按设计抛出 `PARSE_EMPTY: parser returned zero candidates`；`domain/evidence/eval/parquet/duckdb` 全部 SKIPPED。属非数据手册/无表格结构的输入兼容性限制；**不建议修改 Parser**。另确认 Admin 侧缺陷：parse 失败时 root manifest `parser_run_dir=null`，嵌套副本 `parse/readiness-bt-parse/source.pdf` 被 `parser_run_plan.py:450-451` 误判为 `PARSER_RUN_UNEXPECTED_PDF`，掩盖真实 `PARSE_EMPTY`；建议阶段 B 可选最小修复以保留真实错误码（B2b，待 Owner 授权）。
- **32F8104 PDF**（33,163 bytes，SHA-256 `abaceb57...`，1 页原生文本，未加密）：parse 识别 1 个 partial 表、6 candidates（symbol 2 / value 4），但 `normalized_value` 全为 null，domain 合法跳过 3 个 row group（`no_numeric_value_role_candidate`）→ 0 隔离参数、0 行 `parameters.parquet`；DuckDB 其余 9 项检查均通过（`parameter_row_count=0` 期望即 0），唯一失败 `parameter_run_identity: count(DISTINCT identity) result 0 != expected 1`（`lake.py:286-294` 对空参数表仍要求 1）。属 **Parser DuckDB 校验逻辑对合法零参数表的处理缺陷**，需阶段 B 窄范围修复（B2a）：`expected_parameters==0` 时空表身份校验通过；`>0` 时保留并补强身份值精确核对；补测试，不伪造空解析成功、不降低其他标准。
- **成功对照 74FCT PDF**：新探测 `readiness-74fct` 完整复现 `COMPLETED / PASS_WITH_WARNINGS`（8 页/14 表/426 candidates/426 evidence/28 隔离参数/0 正式参数，DuckDB 全通过）。

### 边界与合规

- 两个业务/解析器 worktree 调查前后 `git status --short` 均为空，HEAD 未变；阶段 A 未改任何源码、数据库、配置、解析数据，试点库行数保持 `parser_runs=10 / artifact_reviews=0 / document_artifacts=203`；A1 基准使用依赖覆盖的固定只读 Principal R5，未调用登录接口、未写 session/audit；端口 8091/8092/8093/18092 无监听。
- 本审核包不含原始 PDF 正文/敏感业务数据摘录，不含 token/密钥/生产凭据。

## 请求核对事项

1. 核对包根与 `DELIVERY/` 的 SHA-256 清单、复算记录一致；核对报告与原始基准/日志/探测摘要一致。
2. 核对 A1 的 7 次 HTTP 基准、190 次 `get_latest_artifact_review` 插桩分解、批量查询对照等原始记录是否支持“逐条审核查询为 94.8% 主瓶颈、响应体与序列化非瓶颈”的结论；核对推荐方案 M1/M2 是否满足最小修改、保留全部字段/权限/完整性语义。
3. 核对 A2 对两个失败 PDF 的分类是否成立：BT 为输入文档结构兼容性限制（Parser 不应强行兼容）且 Admin 错误掩盖属于独立诊断缺陷；32F8104 为合法零参数表触发 `parameter_run_identity` 空集校验缺陷，需要修复但不伪造成功。
4. 核对阶段 A 只读边界与未授权范围均有证据支持（worktree clean、DB 行数未变、端口关闭、无生产/云端/OAuth/业务源 Push 操作）。
5. 核对阶段 B 拟议分组（B1 Admin 性能最小修复、B2a Parser 零参数 DuckDB 校验修复、B2b Admin parse 失败错误保留）是否范围清晰、是否需要调整或拆分；**本审核包不自动批准阶段 B，也不授权任何实施或生产操作**。

## 结论边界

本审核包仅交付阶段 A 只读调查材料，不构成阶段 B 授权、代码修复、数据库/配置/ACL 变更、生产部署、云服务器操作、OAuth/Keycloak 接入或业务源码仓库 Push/Merge 授权。业务源码仓库与审核仓库的推送行为仅属审核材料交付，不改变业务源码未 Push、未部署状态。阶段 B 保持 `NOT_GRANTED`，等待 Owner 审阅后再单独决定授权范围与验收阈值。
