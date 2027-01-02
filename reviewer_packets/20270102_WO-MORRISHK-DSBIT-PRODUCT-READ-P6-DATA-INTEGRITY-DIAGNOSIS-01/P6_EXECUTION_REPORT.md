# P6 执行报告 — product.read 数据完整性与重复记录诊断

| 项 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-PRODUCT-READ-P6-DATA-INTEGRITY-DIAGNOSIS-01` |
| 执行依据 | Owner 确认边界并指示继续执行 P6 诊断（2027-01-02） |
| 执行日期 | 2027-01-02（Asia/Shanghai），数据快照时间约 15:05 |
| 范围 | 本地非生产环境、只读诊断（源码 + Schema + 文档 + 本地隔离测试库只读查询） |
| 证据目录 | `E:\workspace\.scratch\dsbit-product-read-p6-data-integrity-diagnosis-01\` |

## 1. 结论摘要

| 核对项 | 结论 | 说明 |
|---|---|---|
| 真实业务/生产数据是否存在重复记录 | **NOT_VERIFIED** | 未授权且未访问生产/真实数据；唯一授权访问的本地非生产库是合成隔离测试库 `icpdf_wp02_test` |
| 隔离测试库内跨表冲突（同一 `document_id` 同时在 confirmed 与 pending） | **存在 1 条，但为 WP04 合成夹具刻意构造** | `overlap_count=1`，其 `document_id` SHA-256 前缀与 `WP04_DOC_AMBIGUOUS`（`doc-wp04-conflict-001`）一致；`pending_reasons=["SYNTHETIC_AMBIGUITY_FIXTURE"]`；confirmed 与 pending 的 brand/mpn/version 均不一致 |
| 同表内重复 | **0** | `product_documents.document_id` 主键；`pending_product_records.source_document_id` 唯一约束；当前数据 `pbk1` 重复组 0、`brand_norm+mpn_norm+variant_key` 重复组 0 |
| 触发条件（已证实） | **同一 `document_id` 同时存在于 `product_documents` 与 `pending_product_records`** | `_READ_QUERY` 为 `UNION ALL ... LIMIT 2`；confirmed 分支按 `document_id` 主键至多 1 行，pending 分支按 `source_document_id` 唯一至多 1 行，因此结果 >1 行当且仅当两表同时命中；`fetchall()` 后 `len(rows)>1` 抛 `ProductReadAmbiguityError` |
| 根因分类 | **模型/规则缺失 + 查询无状态区分；是否真实历史遗留：NOT_VERIFIED** | Stage A 存储设计明确把 lifecycle 状态与业务自然键唯一约束排除在范围外；pending 表无“已转正/已取代/有效”状态字段，也无跨表唯一约束/触发器；查询未按状态过滤。仓库内未发现写入/提升 `product_read` 表的生产实现（仅测试夹具 INSERT），真实系统中旧 pending 行是否保留无法验证 |
| 影响路径 | **仅 `GET /product/read/{document_id}` 仓储读取路径** | 命中冲突 → `handlers.py` 通用 `except Exception` → 空 body HTTP 500（P5 已披露、非契约响应）；Morrishk BFF 按 P4 行为将空 5xx 映射为 502 `BFF_UPSTREAM_INTERNAL_ERROR`；其他未重叠文档的 200 / 403(b) 不受影响 |
| 推荐治理方向 | **短期维持现状（与 P5 Option A 一致）+ 监控/治理流程；真实数据核查与任何变更另行授权** | 详见 `P6_REMEDIATION_OPTIONS.md`：当前无真实重复证据，不建议立即清理数据、改读取逻辑或加约束/改契约 |

## 2. 执行内容与证据

1. 源码核对：`src/icpdf/api/postgres_repository.py`（`_READ_QUERY` L27-L54、`get_by_document_id` L111-L129）、`repository.py` L39-L49、`handlers.py` L300-L316 / L756-L772。
2. 业务定义核对：Stage A 最小存储模型设计 v3（审核仓 commit `120349c`，`reviewer_packets/20261203_STAGE_A_MIN_STORAGE_MODEL_DESIGN/STAGE_A_MIN_STORAGE_MODEL_DESIGN_v3_20261203.md`）、`docs/WP02_PRODUCT_READ_LOCAL_IMPLEMENTATION.md`、`docs/WP03_PRODUCT_READ_LOCAL_E2E.md`、`docs/WP04_PRODUCT_READ_FUNCTIONAL_INTEGRATION.md`、`tests/wp04_product_read_fixtures.py`。
3. Schema/约束核对：`src/icpdf/api/migrations/001_product_read_schema.sql` + 数据库 `pg_constraint` / `pg_indexes` / `information_schema` 只读查询。
4. 数据只读核查（本地隔离测试库 `icpdf_wp02_test`，`127.0.0.1:5432`）：16 组只读查询，详见 `P6_QUERY_EVIDENCE_REDACTED.md` 与原始日志 `P6_QUERY_RAW_REDACTED.txt`。
5. 分析与治理方案：`P6_DATA_INTEGRITY_FINDINGS.md`、`P6_REMEDIATION_OPTIONS.md`。

## 3. 边界遵守

- 数据库：仅连接 `127.0.0.1:5432/icpdf_wp02_test`；连接内 `conn.read_only = True`，事务内 `SHOW transaction_read_only = on`；仅执行 `SELECT` / `SHOW`；未执行 INSERT/UPDATE/DELETE/DDL/迁移/TRUNCATE/seed/reset；未运行 `reset_and_migrate`、`reset_and_seed_wp04` 及依赖 DB 写入的测试。
- 服务：PID `78144` 仅只读确认仍运行（未停止/未重启/未替换）；未启动临时 API 实例；未向运行中服务发起 HTTP 请求。
- 代码/契约：未修改 Ds Bit、Morrishk 业务代码，未修改 `product.read v4` 契约，未修改 Schema。
- Git：未执行任何 Git 写操作；业务仓库 `icpdf-extractor` HEAD 保持 `96ec641547880910ec3989c3f797d666291e0067`，工作树状态与 P5 结束时一致。
- 环境：未访问生产环境或 xgPmSys。
- 凭据：`ICPDF_WP02_TEST_DATABASE_URL` / `ICPDF_PRODUCT_READ_DATABASE_URL` 均未设置；使用本地默认回环 trust 连接串（无密码）；未读取/输出/复制任何 Secret、Token 或口令；查询输出不含 `uid`/`pbk1`/原始 `document_id`。

## 4. 未验证事项与披露

1. **真实业务数据重复情况：NOT_VERIFIED**。未授权访问生产/预发/真实数据副本，无法判断真实系统中是否存在跨表重复。
2. **真实写入/转正流程：NOT_VERIFIED**。当前仓库内未发现向 `product_read` 三表写入的生产实现（仅 `tests/wp04_product_read_fixtures.py` 等测试夹具 INSERT）；真实系统中 pending 记录转正后旧行是删除、保留还是打标，无法从代码或数据证明。
3. **隔离测试库数据性质**：快照时 `product_identities=3`、`product_documents=4`、`pending_product_records=4`，与 WP04 合成夹具数据集一致；该数据可能被后续测试运行重置/重种，本报告仅代表 2027-01-02 15:05 快照。
4. **角色权限披露**：`icpdf_wp02_test_role` 非 superuser，但为测试库/三表 owner，具备 INSERT/UPDATE/DELETE/TRUNCATE 权限；本次只读由会话只读设置保证，而非角色最小权限（与 WP03/WP04 既有披露一致）。
5. **未做真实 HTTP 验证**：影响路径结论来自源码与 P4/P5 既有测试证据，未对运行中服务发请求。

## 5. 完成标准对照

| 完成标准 | 结果 |
|---|---|
| 说明冲突是否真实存在 | 隔离测试库存在 1 条跨表冲突，为 WP04 合成夹具构造，**不是真实业务重复**；真实业务数据是否存在重复 **NOT_VERIFIED** |
| 说明触发条件 | 同一 `document_id` 同时命中 `product_documents`（confirmed 路径）与 `pending_product_records`（pending 路径）；已由查询逻辑、表约束与只读数据三方面证实 |
| 说明影响读取路径 | 仅 `GET /product/read/{document_id}` 仓储读取路径 → 空 body 500 → Morrishk BFF 502；其余文档 200/403(b) 不受影响 |
| 给出后续治理方案 | 见 `P6_REMEDIATION_OPTIONS.md`：短期建议维持现状（Option A 延续）+ 监控/数据治理；A/B/C 变更均需 Owner 另行授权与规则决策 |
| 无法证明内容标记 NOT_VERIFIED | 已标记：真实数据重复、真实写入/转正流程、历史遗留判断、pending 保留策略 |

## 6. 证据包清单（本目录）

| 文件 | 说明 |
|---|---|
| `P6_EXECUTION_REPORT.md` | 本报告 |
| `P6_DATA_INTEGRITY_FINDINGS.md` | 数据完整性发现（查询逻辑、Schema/约束、业务定义、数据结果、分类判定） |
| `P6_QUERY_EVIDENCE_REDACTED.md` | 脱敏只读查询证据（连接与只读控制、脱敏规则、SQL 与结果摘要） |
| `P6_QUERY_RAW_REDACTED.txt` | 只读查询原始输出（已脱敏，130 行，`EXIT_CODE=0`） |
| `P6_REMEDIATION_OPTIONS.md` | 治理方案选项、影响、风险与所需授权 |
| `SHA256SUMS.txt` | 上述证据文件 SHA-256 清单（不含自身） |
