# LOCAL_READINESS_STAGE_A_SUMMARY

- 工单：`WO-DSBIT-PRODUCTION-LOCAL-READINESS-01` v1.0（P1，本地生产准备修复与验证）
- 阶段：**阶段 A 只读调查已完成**；阶段 B 尚未授权（`NOT_GRANTED`）
- 调查日期：2026-12-31
- 授权依据：Owner 批准阶段 A（仅只读调查）；本工单原文“阶段 A 只读调查”为 `PENDING_OWNER_AUTHORIZATION`，阶段 B 本地代码修复、云端/生产、OAuth/Keycloak、业务源码 Push/Merge 均为 `NOT_GRANTED`。

## 1. 阶段 A 结论

### 1.1 A1：Results 接口性能

| 项目 | 结论 |
|---|---|
| 基线接口实测（7 次 HTTP GET） | 中位 **12547.145 ms**（min 12213.926 / max 13181.087），响应体 **259,321 bytes**，与历史试点一致 |
| 主瓶颈 | `get_parser_run_results` 对 162 个 Evidence + 28 个参数逐条调用 `store.get_latest_artifact_review`，共 **190 次**；每次新建 PostgreSQL 连接 + 点查询，实测 **11218.528 ms**，占总服务耗时 11830.825 ms 的 **94.8%** |
| 次要冗余 | 同一 parser_run 的 `list_artifacts` 查询 2 次（另按 version 查 1 次）；4 个 JSON 先 `verify` 后 `read_bytes` 两次读取/校验；`artifact_verification_summary` 重复调用 `_artifact_verification_brief` 21 次。合计约 350–400 ms |
| 非瓶颈 | JSON 序列化 6.3 ms；响应体 259 KB 中 `parameters` 占 232,048 bytes（89.5%）；HTTP 传输不是 12.5 秒的原因 |
| 字段需求 | 现有字段大多被 `static/app.js` 直接渲染，少数未直接渲染但属于既有 API 合同/追溯字段；响应字段没有明显整表冗余。阶段 B 不应删字段或减数据换性能 |
| 最小修复方案 | **M1（主）**：逐条审核查询改为一次 `list_artifact_reviews(parser_run_id=...)` 批量读取并建内存 `(target_type,target_id)→latest` 索引，保持 PENDING/0 与最新 revision 语义不变。只读实测批量查询中位 **68.733 ms**，仅替换该项预计总耗时约 **0.68–0.75 秒**（估算，需阶段 B 实测确认）。**M2（次）**：复用 `artifacts` 列表、合并 `verify` 与 `read_bytes`、复用 artifact 校验简述 |
| 方案边界 | 不预先采用分页、缓存、异步化、数据库结构/索引变更；不跳过权限验证；不改响应字段和业务语义 |

详细报告：`LOCAL_READINESS_A1_RESULTS_PERFORMANCE_REPORT.md`  
原始基准：`a1_benchmark/results_http_benchmark.json`、`a1_benchmark/results_breakdown.json`、`a1_benchmark/batch_alt_measurement.json`、`logs/a1_benchmark_run.log`

### 1.2 A2：PDF 失败原因

| 用例 | 根因结论 | 是否需要代码修复 |
|---|---|---|
| `BT-MSPAUDSINK__Bluetooth_20_26_20MSP430_QSG.pdf` | 2 页原生文本 Quick Start Guide，未识别到任何被接受的表格（tables=0 → candidates=0），在 parse 阶段按设计抛出 `PARSE_EMPTY`；未进入 domain/DuckDB。不是文件损坏/加密/扫描件，属输入文档类型与表格结构**兼容性限制** | **Parser：不需要**，不建议为单个文件强行修改或放宽 `PARSE_EMPTY`。**Admin 诊断映射：有独立缺陷**——parse 阶段失败时 root manifest `parser_run_dir=null`，嵌套副本 `parse/<run_id>-parse/source.pdf` 被 `parser_run_plan.py:450-451` 误判为 `PARSER_RUN_UNEXPECTED_PDF`，掩盖真实 `PARSE_EMPTY`；建议最小修复以保留真实错误信息（需 Owner 决定与授权） |
| `32F8104-CNR__32F8104.pdf` | 1 页原生文本 PDF，识别 1 个 partial 表、6 个 candidates（2 symbol / 4 value），但 6 个 candidate 的 `normalized_value` 全为 null，domain 合法跳过 3 个 row group（`no_numeric_value_role_candidate`），产生 0 个隔离参数、0 行 `parameters.parquet`；DuckDB 的 `parameter_run_identity` 对空表仍要求 `DISTINCT identity` 计数为 1，实际 0 → `DUCKDB_VERIFICATION_FAILED`（rest 9 项均通过，`parameter_row_count` 期望本就是 0） | **需要**。属 Parser `lake.py:286-294` 的 **DuckDB 校验逻辑对空参数表处理错误**（代码缺陷），不是空解析/数据损坏。建议阶段 B 窄范围修复：`expected_parameters==0` 时空表 identity 校验通过，`>0` 时保留并补强身份值精确匹配；不得降低其他校验标准 |
| 成功对照 `74FCT16244CTPVCTG4__cy74fct16244t.pdf` | 新探测 `readiness-74fct` 完整复现 `COMPLETED / PASS_WITH_WARNINGS`：8 页、14 表、426 candidates、426 evidence、28 隔离参数、0 正式参数；DuckDB 全部通过（28 行参数使 identity=1） | 回归基线，无变更 |

详细报告：`LOCAL_READINESS_A2_PDF_FAILURE_ANALYSIS.md`  
原始证据：`a2_pdf_probe/runs/`（三个完整 Parser Run 输出）、`a2_pdf_probe/pdf_structure_and_parser_summary.json`、`a2_pdf_probe/admin_plan_error_probe.json`、`logs/a2_pdf_structure.log`、各 `*.cli.log` 与 `runs/*/logs/execution.log`

## 2. 阶段 A 合规与边界核验

| 检查项 | 结果 |
|---|---|
| 源代码修改 | 无。`E:\workspace\.scratch\dsbit-production-pilot-local` 与 `E:\workspace\icpdf-extractor-stage-b1` 调查前后 `git status --short` 均为空，HEAD 分别保持 `f9bce6c...`、`55852f1...` |
| 数据库修改 | 无。仅 `SELECT` 只读查询；调查前后试点库行数保持 `parser_runs=10`、`artifact_reviews=0`、`document_artifacts=203`；基准通过依赖覆盖固定只读 Principal，未调用登录/未写 session/audit |
| 配置/解析数据修改 | 无。Parser 探测输出全部写入独立证据目录 `a2_pdf_probe`；未改试点存储/数据库 |
| 端口与服务 | 基准临时端口 `18092`、既有 8091/8092/8093 调查后均无监听 |
| 禁止范围 | 未连接/修改生产数据库，未改 Role/ACL/Schema/Migration，未触碰 OAuth/Keycloak、生产凭据、云服务器 SSH/部署，未启用 Morrishk Provider，未访问生产 PDF/业务数据，未 Push/PR/Merge 业务源码，未部署，未修改试点基线提交或重写历史 |
| Stage B 进入情况 | 未进入；未修改任何生产/业务代码，未执行修复或回归修复验证 |

## 3. 拟议阶段 B 最小实施范围（待 Owner 单独授权）

> 当前全部 `NOT_GRANTED`。建议 Owner 审阅后按以下分组决定是否授权；授权前不实施、不预改代码。

| 分组 | 变更文件/范围 | 内容 | 风险与约束 |
|---|---|---|---|
| B1 Results 性能优化 | Admin `service.py`（必要时无数据库改动） | 批量 `list_artifact_reviews` 建索引替换 190 次逐条查询；消除重复 `list_artifacts`、重复 `verify`+`read_bytes`、重复 `_artifact_verification_brief` | 保持 API 路径、权限 `doc.read`、全部响应字段、PENDING/latest_revision 语义；不删字段、不降完整性、不加 Schema/缓存/分页/异步 |
| B2a Parser 零参数 DuckDB 校验修复 | Parser `src/icpdf/stage_b1/lake.py` + 对应单元/集成测试 | `expected_parameters==0` 时空参数表 identity 校验通过；`>0` 时校验身份存在且值精确等于当前 Run；保持其他 DuckDB 校验和失败状态语义 | 不降低标准、不伪造空解析成功、不改变 PDF 规则/Artifact 语义；需用 `32F8104`、成功 PDF、0/1/多/错误身份测试覆盖 |
| B2b （可选，建议）Admin parse 失败错误保留 | Admin `parser_run_plan.py` + 对应测试 | 识别 `parse/*/source.pdf` 或 SHA 与 canonical `input/source.pdf` 相同的副本为重复 source 副本，不再误报 `PARSER_RUN_UNEXPECTED_PDF`，保留 manifest 的 `PARSE_EMPTY` 等真实错误码 | 不改变失败状态，不登记额外 Artifact，不伪造成功；只提升错误可定位性 |
| 不纳入 | Parser 对 BT PDF 的表格/文档类型强制兼容；BT PDF 强行成功 | 记录兼容性限制即可 | 遵守 B2“不为单个异常文件强行修改解析器” |

### 阶段 B 验证计划（授权后执行）
1. **Results 回归**：同 Run `ar-20261231T095042-fb9cf4ce`、同数据集，修复前后对比响应字段/内容/权限/数据完整性；响应 JSON 规范化后应与基线等价（目标响应体大小 259,321 bytes 且内容一致）；至少 5 次请求记录中位耗时（基线 12547.145 ms）、测试环境，按实测确定验收阈值（预计可从 12.5 s 降至约 0.7 s 量级，最终以实测为准）。
2. **PDF 回归**：原成功 PDF `74FCT...` 重解析回归要求状态/表/candidate/evidence/隔离参数/产物数量与哈希均不变；原失败 `32F8104` 重测要求 0 隔离参数真实保留、DuckDB 校验正确通过、Run/Artifact 状态与文件存在/大小/SHA-256 一致；如修复涉及通用校验逻辑，补充 0 参数、正确身份、错误身份、多身份代表样本。
3. **测试回归**：Admin/Business API/Parser 相关单元与集成测试，Parser Run/Artifact 状态一致性检查，不得破坏本地试点已通过的 178 项测试结果（10 skipped 维持说明）。
4. **交付**：最小代码变更 diff、修复前后测试记录、Results 性能对比、PDF 兼容性验证报告、SHA-256 清单、独立审核包；业务源码仓库 Push/Merge/部署仍需单独授权。

## 4. 阶段 A 交付物清单与路径

目录：`E:\workspace\.scratch\wo-dsbit-production-local-readiness-01`

- 报告：
  - `LOCAL_READINESS_A1_RESULTS_PERFORMANCE_REPORT.md`
  - `LOCAL_READINESS_A2_PDF_FAILURE_ANALYSIS.md`
  - `LOCAL_READINESS_STAGE_A_SUMMARY.md`（本文件）
- A1 原始基准与日志：
  - `a1_benchmark\bench_results.py`
  - `a1_benchmark\results_http_benchmark.json`
  - `a1_benchmark\results_breakdown.json`
  - `a1_benchmark\bench_batch_alt.py`
  - `a1_benchmark\batch_alt_measurement.json`
  - `logs\a1_benchmark_run.log`
- A2 原始探测与日志：
  - `a2_pdf_probe\inspect_pdf_structures.py`
  - `a2_pdf_probe\pdf_structure_and_parser_summary.json`
  - `a2_pdf_probe\check_admin_plan.py`
  - `a2_pdf_probe\admin_plan_error_probe.json`
  - `a2_pdf_probe\readiness-bt.cli.log`、`readiness-32f8104.cli.log`、`readiness-74fct.cli.log`
  - `a2_pdf_probe\runs\readiness-bt\`、`readiness-32f8104\`、`readiness-74fct\`（各含 `run_manifest.json`、`logs/execution.log`、parse/domain/evidence/eval/lake 产物）
  - `logs\a2_pdf_structure.log`
- 哈希清单：`LOCAL_READINESS_STAGE_A_SHA256SUMS.txt`（见同目录，覆盖上述报告、基准/日志、探测脚本与关键原始摘要；不包含临时工作目录 `a2_pdf_probe\work` 或可重建的大型中间文件）。

## 5. 阶段 A 验收自检

- [x] 两个问题均有明确调查结果：A1 定位 N+1 逐条审核查询为 94.8% 主瓶颈；A2 分别定位 BT 文件类型兼容性限制（parse 空候选）与 32F8104 DuckDB 空参数表 identity 校验缺陷，并发现 Admin 错误掩盖缺陷。
- [x] 失败原因能定位到阶段、代码位置与可复现步骤；无证据缺口（仅阶段 B 修复后结果待授权后验证，已明确记录）。
- [x] Results 瓶颈有实际 7 次 HTTP 基准和插桩分解依据；有批量查询替代成本实测与估算依据。
- [x] 未发生任何未授权修改：源码/数据库/配置/解析数据未改；两个 worktree clean；端口已关闭；试点库行数未变。
- [x] 未自行进入阶段 B；阶段 B 保持 `NOT_GRANTED`，等待 Owner 审阅阶段 A 报告并单独授权。

**待 Owner 决策**：确认阶段 A 调查结论，并决定是否授权阶段 B（B1 / B2a / B2b 分组）以及具体验收阈值。Owner 对本地试点的既往验收不自动授权本工单阶段 B。
