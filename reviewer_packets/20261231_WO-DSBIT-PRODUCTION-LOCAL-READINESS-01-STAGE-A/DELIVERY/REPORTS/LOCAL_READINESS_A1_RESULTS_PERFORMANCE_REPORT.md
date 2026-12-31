# LOCAL_READINESS_A1_RESULTS_PERFORMANCE_REPORT

- 工单：`WO-DSBIT-PRODUCTION-LOCAL-READINESS-01` v1.0 阶段 A1
- 调查日期：2026-12-31
- 结论摘要：`/api/parser-runs/{id}/results` 约 12.5 秒耗时来自 **190 次逐条 `get_latest_artifact_review` 调用、每次新建 PostgreSQL 连接**（实测占总服务耗时约 94.8%）。259 KB 响应体和 JSON 序列化不是瓶颈（序列化约 6.3 ms）。

## 1. 只读边界与环境

| 项目 | 值 |
|---|---|
| 代码基线 | `E:\workspace\.scratch\dsbit-production-pilot-local`，分支 `feat/wo-dsbit-production-local-deployment-pilot-01`，HEAD `f9bce6c441eca15ff4f361c5c4df682691fe320b`（工作区干净） |
| 数据库 | 本地 `dsbit_production_pilot_local`（PostgreSQL 16，127.0.0.1:5432，Admin 连接角色 `dsbit_admin_app`，本地回环 trust 免密） |
| 测试 Run | `ar-20261231T095042-fb9cf4ce`（规范试点 Run，8 页 / 14 表 / 426 candidates / 426 evidence / 28 隔离参数 / 0 正式参数） |
| 测试身份 | 固定只读 Principal，角色 `R5`（具备 `doc.read`）；通过 FastAPI 依赖覆盖注入，**未调用登录接口，未写 session/audit** |
| 传输方式 | 本进程启动 uvicorn 于 `127.0.0.1:18092`，使用标准库 `urllib.request` 发起真实 HTTP GET，7 次请求 |
| Python | 3.13.15（MSC v.1944 64bit） |
| 原始记录 | `a1_benchmark/results_http_benchmark.json`、`a1_benchmark/results_breakdown.json`、`a1_benchmark/batch_alt_measurement.json`、`logs/a1_benchmark_run.log` |

全程只读：未修改源代码、数据库、配置或解析数据；基准结束后两个 worktree 均 `git status --short` 为空，8091/8092/8093/18092 无监听，试点库行数保持 `parser_runs=10`、`artifact_reviews=0`、`document_artifacts=203`。

## 2. HTTP 基准结果（7 次请求）

| 请求 | 状态 | 耗时 (ms) | 响应体 (bytes) | 返回参数数 | Evidence 条目数 |
|---:|---:|---:|---:|---:|---:|
| 1 | 200 | 12596.890 | 259321 | 28 | 162 |
| 2 | 200 | 12448.462 | 259321 | 28 | 162 |
| 3 | 200 | 13181.087 | 259321 | 28 | 162 |
| 4 | 200 | 12569.221 | 259321 | 28 | 162 |
| 5 | 200 | 12272.270 | 259321 | 28 | 162 |
| 6 | 200 | 12547.145 | 259321 | 28 | 162 |
| 7 | 200 | 12213.926 | 259321 | 28 | 162 |

- 中位耗时：**12547.145 ms**；最小 12213.926 ms；最大 13181.087 ms；平均 12547.000 ms。
- 响应体大小：**259,321 bytes**（7 次完全一致，SHA-256 `4993ab5ae25e03a251cd1f123e7ce5a5a5af3a72bfd6eab718d8bc63decf18e2`）。
- 复现结果与历史试点“约 259 KB / 约 12.5 秒”一致。

## 3. 耗时分解（插桩单次直接服务调用）

插桩仅包装运行时实例方法，不修改源代码；数字为单次调用测量值。

| 调用 | 次数 | 总耗时 (ms) | 平均 (ms) | 占比 / 说明 |
|---|---:|---:|---:|---|
| `store.get_latest_artifact_review` | 190 | **11218.528** | 59.045 | 占服务总耗时 11830.825 ms 的 **94.8%** |
| `_locate_document_version` | 1 | 164.506 | 164.506 | 含一次文档/版本读取 |
| `store.list_artifacts` | 3 | 182.353 | 60.784 | 同一 parser_run 查 2 次 + 按 version 查 1 次 |
| `_load_run_json_artifacts` | 1 | 99.745 | 99.745 | 读取/校验/解析 4 个 JSON 文件 |
| `_artifact_verification_brief` | 43 | 159.823 | 3.717 | 其中列表构造 21 次 + source 1 次 + 汇总重复计算 21 次 |
| `artifact_storage.verify` | 45 | 170.146 | 3.781 | 45 次读取并计算文件 SHA-256 |
| `artifact_storage.read_bytes` | 4 | 10.456 | 2.614 | 4 个 JSON 再次完整读取 |
| `store.get_parser_run` | 1 | 53.209 | 53.209 | 单次连接查询 |
| `_source_pdf_context` | 1 | 62.100 | 62.100 | 内含 1 次 artifact 校验 |
| `_build_evidence_entry` | 162 | 3.950 | 0.024 | 纯内存组装 |
| JSON 序列化 (`json.dumps` compact UTF-8) | 1 | **6.316** | — | 生成 259,321 bytes |
| **服务总耗时** | — | **11830.825** | — | HTTP 额外开销约 0.7–1.3 秒（uvicorn/连接等） |

## 4. 原因定位

### 4.1 主瓶颈：逐 Evidence / 逐参数 N+1 审核查询（约 94.8%）

- 入口：`app.py:507-509` 的 `GET /api/parser-runs/{parser_run_id}/results` 直接调用 `service.get_parser_run_results`。
- `service.py:2732` `get_parser_run_results` 遍历每个参数下的每个 Evidence 条目，逐条调用 `self.store.get_latest_artifact_review(parser_run_id, "EVIDENCE", eid)`（`service.py:2800-2802`），并对每个参数调用 `self.store.get_latest_artifact_review(parser_run_id, "CANDIDATE_PARAMETER", parameter_id)`（`service.py:2810-2812`）。
- 本 Run 中：28 个参数、162 个 Evidence 条目，合计 **190 次**调用。
- `postgres_store.py:1046-1055` 的 `get_latest_artifact_review` 使用 `with self._connection()`；该调用不在事务上下文中，`pilot_db.py:128-138` 的 `connection()` 每次执行 `psycopg.connect(...)` 建立新连接，再执行一条 `SELECT * FROM dsbit_admin.artifact_reviews ... ORDER BY revision DESC LIMIT 1`，随后关闭连接。
- 即使当前 `artifact_reviews` 表为 0 行（全部结果均为 PENDING / latest_review=null），190 次“新建连接 + 查询 + 关闭”仍耗费 11.2 秒，平均 59 ms/次（最大 166.8 ms）。这与该接口约 12.5 秒的总耗时量级一致，是唯一主瓶颈。

### 4.2 次要冗余：重复 artifact 查询、重复文件校验与汇总重复计算

1. `_results_context`（`service.py:2707`）先调用 `store.list_artifacts(parser_run_id=...)`，随后 `_load_run_json_artifacts`（`service.py:2597`）再次调用相同 `list_artifacts`；`_source_pdf_context` 又按 `version_id` 调用一次 `list_artifacts`。单次请求共 3 次 `list_artifacts`，实测合计 182 ms。
2. `_load_run_json_artifacts` 对 4 个 JSON（`domain/domain_result.json`、`evidence/evidence.json`、`eval/qc_report.json`、`run_manifest.json`）先调用 `artifact_storage.verify`（读取整个文件并算 SHA-256），再调用 `read_bytes` 重新读取并再次校验；属于重复完整读取/哈希。
3. 结果组装先为每个 artifact 调用 `_artifact_verification_brief` 生成列表（20 个 REGISTERED + 1 个 NOT_PRODUCED），随后 `artifact_verification_summary` 又对每个 artifact 重新调用 `_artifact_verification_brief` 计算 verified 数量；实测 `_artifact_verification_brief` 43 次中包含 21 次可复用的重复计算。
4. 以上三项合计约 350–400 ms，可通过复用内存对象/单次读取消除；相对主瓶颈属于次要优化。

### 4.3 非瓶颈：响应体组成、全量 JSON 加载与序列化

响应体 259,321 bytes 的顶层字段组成（紧凑 UTF-8 序列化字节数）：

| 顶层字段 | 字节数 | 占比/说明 |
|---|---:|---|
| `parameters` | 232,048 | 89.5%（其中 `evidence` 字段 206,936 bytes） |
| `artifacts` | 18,519 | 7.1%（21 条 artifact 记录） |
| `parser_run` | 4,362 | 1.7% |
| `qc` | 1,198 | 0.5% |
| 其余顶层字段合计 | 约 3.2 KB | `source_pdf`、`document`、`version`、`summary`、`limitations` 等 |

`parameters` 内部：28 个参数的逐字段序列化中，`evidence` 206,936 bytes，`evidence_ids` 6,346 bytes，`unresolved_reason` 4,060 bytes，其余字段合计约 14 KB。162 个 Evidence 字段中，`links` 60,846 bytes、`document_sha256` 10,692 bytes、`bbox` 10,668 bytes、`screenshot_reference` 9,882 bytes、三个 `source_pdf_*_url` 合计 23,976 bytes、`latest_review` 当前全为 null 等。

- 262 KB 的 JSON 内存序列化仅 **6.3 ms**；本地 HTTP 传输和序列化不是 12.5 秒的原因。
- `_load_run_json_artifacts` 单次请求读取并解析 4 个 JSON（evidence.json 525,742 bytes、domain_result.json 38,389 bytes、qc_report.json 3,524 bytes、run_manifest.json 9,788 bytes）约 100 ms；不是主瓶颈。
- 当前返回的 28 个参数和 162 个 Evidence 条目均来自规范 Run 的隔离参数引用；未把完整 `evidence.json` 的 426 条 raw evidence 全量返回，仅返回结果引用的 162 条及对应 candidate links。

### 4.4 响应字段与 Admin UI 展示需求核对

对照 `admin/src/dsbit_admin/static/app.js`（`renderParserRuns`，约 1200–1365 行）：

- **直接使用**：`summary.*`、`qc.status/warnings`、`results_available.*`、`limitations`、`note`、`artifact_verification_summary.*`、`parameters` 的 `parameter_id/name/category/applicable_mpn/package/value/unit/min/typ/max/verification_status/source_page_number/table_id/evidence_ids/unresolved_reason/review_status/review_revision/latest_review/evidence`；`evidence` 的 `evidence_id/available/page_number/table_id/row_id/cell_id/bbox/raw_text/confidence_available/confidence/quality/links/location_note/source_pdf_artifact_id/review_status/review_revision/latest_review`；`links` 的 `candidate_id/raw_text/normalized_value/unit/column_role/candidate_type/reconstruction_status`。
- **当前 `app.js` 未直接渲染但与既有 API 合同/Evidence 追溯相关**：`screenshot_reference`、`document_sha256`、`source_pdf_url`/`source_pdf_inline_url`/`source_pdf_page_url`、`evidence_type`、`source_page_numbers`、`conditions`、`location_available`、参数级 `confidence`/`quality`/`confidence_available`、`formal_parameters`（UI 在非空时整体 JSON 展示）。这些字段合计约 40 KB，占响应体比例有限。
- **结论**：当前接口没有明显“整表或超大冗余字段”导致 259 KB；按阶段 B “保持现有响应字段和业务语义、不得删除 Admin UI 仍需要字段”的要求，A1 不建议通过删字段或减数据来换取性能。最小修复应集中在消除 N+1 数据库查询与重复读取/校验，保持全部响应字段、权限验证、数据完整性语义不变。

## 5. 最小修复方案（阶段 B 建议，尚未实施）

> 以下仅为阶段 A 方案，阶段 B 尚未授权；未对源代码、数据库、配置或解析数据做任何修改。

### 方案 M1（主修复，优先）
在 `get_parser_run_results` 开始逐参数循环前，单次批量读取该 Parser Run 的全部审核记录：
- 调用现有 `self.store.list_artifact_reviews(parser_run_id=parser_run_id)` 一次（该接口已在 `store.py` / `postgres_store.py` 实现），按 `(target_type, target_id)` 取 `revision` 最大的一条建立内存索引 `latest_by_target`；
- Evidence 循环改为 `latest_by_target.get(("EVIDENCE", eid))`，参数循环改为 `latest_by_target.get(("CANDIDATE_PARAMETER", parameter_id))`；
- 当索引无记录时保持 `latest_review=None`、`review_status="PENDING"`、`review_revision=0`，与现有行为完全一致；
- `list_artifact_reviews` 已有排序/过滤逻辑，复用现有公开 API，不新增查询语义、不改表结构、不加缓存、不分页、不同步化、不跳过权限验证。

只读实测依据：5 次 `store.list_artifact_reviews(parser_run_id=RUN)` 中位耗时 **68.733 ms**（当前返回 0 行），而 190 次逐条查询为 **11218.528 ms**。仅修复该 N+1，按本次插桩数据估算服务耗时约 **0.68–0.75 秒**（其他已测服务开销约 612 ms + 单次批量查询约 69 ms；尚未包含修复实现后的实测回归），较 12.5 秒降低约 90% 以上。最终验收阈值以阶段 B 同数据集 5 次以上实测中位数为准，不在阶段 A 承诺未验证数字。

### 方案 M2（次要冗余，最小改动）
- `_results_context` 已获取的 `artifacts` 列表传入 `_load_run_json_artifacts`，避免对同一 `parser_run_id` 重复 `list_artifacts`（保留按 version 取 source PDF 的查询或从版本上下文复用）。
- `_load_run_json_artifacts` 合并 `verify` 与 `read_bytes`：使用一次读取的字节内容同时完成 SHA-256/大小校验与 JSON 解析，或保留 `verify` 后直接使用其已读取内容，避免同一文件两次完整读取；仍保持哈希/大小不匹配即失败的错误语义。
- 列表构造时保存每个 artifact 的校验简述，`artifact_verification_summary` 直接复用，避免 21 次重复 `_artifact_verification_brief` / 文件校验。
- 不改变响应结构、字段、错误码、状态语义；不修改数据库 Schema/Role/ACL/Migration。

### 不建议纳入本次最小修复
分页、缓存、异步任务化、数据库结构/索引变更、删除字段、跳过权限校验、降低完整性校验：A1 无证据表明需要这些变更，且可能改变现有 API 语义。

## 6. 阶段 B 验证要求（建议）

1. 使用同一 Parser Run `ar-20261231T095042-fb9cf4ce` 和相同数据，对比修复前后响应 JSON 语义与字段（期望与本次基准完全等价，可对比规范化 JSON 哈希；若时间戳/排序无变化，响应 SHA-256 应保持一致）。
2. 至少 5 次请求记录中位耗时、响应体大小和测试环境；以本次基线中位 12547.145 ms、259,321 bytes 为对照。
3. 验证普通角色/只读角色的权限语义不变，无审核记录与有审核记录（最新 revision、并列/历史记录）两种场景结果一致。
4. 运行 Admin 现有单元/集成测试及 Business API/Parser Artifact 相关回归测试，不得破坏本地试点已通过的 178 项测试结果。
