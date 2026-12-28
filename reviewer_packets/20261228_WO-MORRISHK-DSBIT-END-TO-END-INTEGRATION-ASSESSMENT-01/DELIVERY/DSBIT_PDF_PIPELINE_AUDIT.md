# DSBIT_PDF_PIPELINE_AUDIT — Ds Bit PDF 解析流水线、Evidence 与人工审核盘点

## 0. 评估基线与授权声明

- 工单：`WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01`；评估日期：2026-12-28（UTC+8）。
- 工单原文仍为 `PROPOSED_NOT_APPROVED`；本报告为 Owner 会话指示下的**只读盘点**，不改写工单状态，不构成后续实施、批量导入、解析、正式发布或部署授权。
- 未上传/导入 PDF、未启动 Parser Run、未修改数据库/代码/ACL，未将任何候选参数转为正式参数。

| 引用代号 | 仓库 / 目录 | 分支 | Commit | 说明 |
|---|---|---|---|---|
| `DSB-T3` | `E:\workspace\.scratch\dsbit-admin-03-dev` | `feat/wo-admin-parser-run-review-01` | `a97fda181a38a502976a3ec544e56c78bbaff1d2` | 当前 T3 基线；R1 为 `89259b...` |
| `PARSER` | `E:\workspace\icpdf-extractor-stage-b1` | `feat/wo-stage-b1-single-pdf-e2e-20261227` | `55852f126d50971c67c42f0c2613ae585217adfd` | Stage B-1 固定基线；工作区干净 |
| `REVIEW-HEAD` | `E:\workspace\独立站\morrishk-site-upgrade-review` | `review/20261127-f04-b5-v0-6` | `c3b6935e9cdc6008326e132580a7df536711217d` | 设计/审核文档；引用文件为 tracked |
| `T3-DELIVERY` | `E:\workspace\独立站\morrishk-site-upgrade-review\reviewer_packets\20261228_WO-DSB-ADMIN-PARSER-RUN-AND-REVIEW-01\DELIVERY` | 非 Git 交付包目录 | 由固定提交构建 | T3 真实单 PDF 审核包交付与 `real_run/` 证据 |
| `CHAT-PREV` | `C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\wo_admin_pg_startup_verify_20261228` | 非 Git 交付目录 | 不适用 | 上一工单已核验的 8091/DB 状态 |
| `CHAT-PDF10` | `C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\admin_pdf10_validation` | 非 Git 交付目录 | 不适用 | `WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01` 的 T1 与 Layer 1 报告 |

## 1. 结论先行

1. **Stage B-1 已实现的是“单 PDF、本地、实验/验证级”的固定流水线**：CLI 每次只接收一个 `--pdf`；依次产出 Raw、Parse、Domain、Evidence、Eval/QC、Parquet、DuckDB 七阶段；**不支持多 PDF 批量、不支持生产级任务队列、不实现独立正式参数审核层、不接 S3/PostgreSQL 作为 Parser 存储**。[PARSER: `src/icpdf/cli.py:77-105`；`src/icpdf/stage_b1/orchestrator.py:1-13,506-526,669-674`]
2. **T3 已实现“单 PDF Parser Run → 六类产物自动登记/校验 → Admin 内查看结果与 Evidence → R3 追加审核记录”的本地闭环**；真实 T3 单 PDF 运行得到 16 个候选参数、16 条 Evidence、3 条隔离参数、0 条正式参数、22 个产物登记（21 REGISTERED + 1 `DERIVED_PDF` 为 `NOT_PRODUCED_BY_STAGE_B1`）。[T3-DELIVERY: `real_run/summary.json`；DSB-T3: `admin/src/dsbit_admin/service.py:2331,2812`]
3. **Ds Bit 当前没有“正式参数模型/正式参数发布”实现**：
   - `formal_parameter_count` 只是 Parser Run 的元数据/只读字段，且 T3 适配器显式校验其必须为 0；Parser 自身的告警写明 `FormalParameterSet is empty by design: Stage B-1 does not implement the independent formal audit layer`。[DSB-T3: `admin/src/dsbit_admin/parser_run_plan.py:338-356`；T3-DELIVERY: `real_run/run_manifest.json:26-31`]
   - 人工审核 `create_artifact_review` 只追加 `ArtifactReviewRecord`，明确 `auto_published: false`、`formal_parameter_count_unchanged: true`，更新 reviewer 字段与审计事件，**不生成正式参数、不自动发布、不改变产品生命周期**。[DSB-T3: `admin/src/dsbit_admin/service.py:2930-3048`]
   - 产品发布动作 `publish` 只校验“身份已确认 + 至少一个 VALID 文档”，不校验人工审核/正式参数（因为正式参数不存在）；不能把“发布产品主档”误读为“正式参数已审批发布”。[DSB-T3: `admin/src/dsbit_admin/service.py:3169-3300`]
4. **人工审核当前只进入“记录与审计日志”，没有进入正式参数审批链。** 审核目标只能是 `CANDIDATE_PARAMETER` 或 `EVIDENCE`，决定为 `CONFIRMED/REJECTED/DEFERRED`；没有 Approval/Aggregation/FormalParameterSet 数据表、没有正式参数版本、没有发布 API、没有发布投影。[DSB-T3: `admin/src/dsbit_admin/models.py:435-488`；`service.py:2930-3048`]
5. **十份 PDF 的批量导入尚不具备生产能力**：当前没有批量登记/上传、批量 Parser Run 队列、并发/限流、批次级 Manifest、部分失败恢复、批次对账接口；10 份 PDF 工单当前仅有 T1 盘点与 Layer 1 DB 基础设施证据，Layer 2 与 T2–T6 未在证据中完成，且后续 T3 的本地 PG 闭环只覆盖单 PDF。[CHAT-PDF10: `admin_pdf10_validation/T1_ADMIN_AUDIT_REPORT.md:138-161`；`layer1_db_infrastructure_20261228/LAYER1_IMPLEMENTATION_REPORT.md:3-21,97-108`；DSB-T3: `admin/src/dsbit_admin/service.py:1841-1935`]
6. **当前真实数据不能冒充正式业务数据**：`DOC-V101-STAGEB1` 保持 `TEST_FIXTURE_UNVERIFIED_PROVENANCE`；T3 真实单 PDF `DOC-PR-REAL-...` 的 `source_type=SYNTHETIC_TEST_DATA`（合成测试数据）；`PASS_WITH_WARNINGS` 需保留原值，`DERIVED_PDF` 必须保留 `NOT_PRODUCED_BY_STAGE_B1` 语义。[T3-DELIVERY: `real_run/run_manifest.json:26-31`；CHAT-PREV: `POSTGRESQL_READONLY_CHECK.md`；DSB-T3: `admin/src/dsbit_admin/enums.py:94-108`]

## 2. Parser（icpdf-extractor Stage B-1）现状

### 2.1 CLI、输入与阶段

| 项目 | 事实 | 证据 |
|---|---|---|
| CLI 入口 | `python -m icpdf.cli stage-b1 --pdf <path> --mpn <mpn> --out <dir> [--run-id ...]` | [PARSER: `src/icpdf/cli.py:77-105`；`src/icpdf/stage_b1/orchestrator.py:193-235`] |
| 输入约束 | 单 PDF 文件路径；函数签名只有一个 `pdf_path: Path`；只作为单 PDF 本地验证入口 | [PARSER: `src/icpdf/cli.py:77-105`；`src/icpdf/stage_b1/orchestrator.py:1-13,193-198`] |
| 七阶段 | `STAGE_NAMES = ("raw", "parse", "domain", "evidence", "eval", "parquet", "duckdb")` | [PARSER: `src/icpdf/stage_b1/artifacts.py:14`；`orchestrator.py:404-425,498-526`] |
| 运行状态 | 失败以异常/阶段 FAIL 记录；成功状态 `COMPLETED`；QC 可保留 `PASS_WITH_WARNINGS`（不强制降级、不改写） | [PARSER: `src/icpdf/stage_b1/orchestrator.py:404-425,498-526,673-677`；T3-DELIVERY: `real_run/run_manifest.json:27-31`] |
| 固定输出布局 | `input/source.pdf`、`input/raw_manifest.json`、`raw/raw_manifest.json`、`parse/parse_result.json`、`domain/domain_result.json`、`evidence/evidence.json`、`eval/qc_report.json`、`parquet/*.parquet`、`duckdb/icpdf_stage_b1.duckdb`、`eval/run_manifest.json` | [PARSER: `src/icpdf/stage_b1/orchestrator.py:27-53,506-599`] |
| 固定基线限制 | 仅单 PDF；不提供多 PDF/batch/production 接口；不接 S3/PostgreSQL；Parquet/DuckDB 为 local experimental；独立 formal audit layer 未实现 | [PARSER: `src/icpdf/stage_b1/orchestrator.py:669-674`；`src/icpdf/stage_b1/artifacts.py:14-16`] |
| 解析算法 | 复用现有 `icpdf.parser.pipeline.parse_pdf`；不在本工单修改解析算法/Stage B-1 基线 | [PARSER: `src/icpdf/stage_b1/orchestrator.py:28`；工单 §2 固定系统边界] |

### 2.2 Manifest 与关键语义

真实 T3 `run_manifest.json` 事实（来自交付包，非新运行）：

| 字段 | 值 | 语义 |
|---|---|---|
| `schema` / `contract_version` | `stage-b1/run-manifest/v1` / `data-contract/v0.2` | 固定契约版本 |
| `run_id` / `document_sha256` | `ar-20261228T065201-18149555` / `e0a682d1...` | 批次/单次运行标识与输入 PDF 哈希 |
| `run_status` / `qc_status` | `COMPLETED` / `PASS_WITH_WARNINGS` | 运行成功、QC 有告警；必须保留原始状态 |
| `candidate_count` / `evidence_count` | 16 / 16 | 候选参数与 Evidence 数量 |
| `quarantined_parameter_count` / `formal_parameter_count` | 3 / 0 | 隔离参数 3，正式参数 0 |
| `stages` | raw/parse/domain/evidence/eval/parquet/duckdb 全 `PASS` | 七阶段全部通过 |
| 告警 | `unparseable_records`（boundary skipped_groups=2）；`formal_parameters`（FormalParameterSet 设计为空） | 不得把警告删掉或把空正式参数解释为已 Formal 发布 |

证据：`[T3-DELIVERY: real_run/summary.json；real_run/run_manifest.json:1-44]`。

- `derived_pdf` 语义：Stage B-1 不产出 `DERIVED_PDF`；Admin 登记时保留占位产物 `DERIVED_PDF`，状态 `NOT_PRODUCED_BY_STAGE_B1`（不是“已生成但未读取”，也不是“缺失错误”）。[DSB-T3: `admin/src/dsbit_admin/enums.py:219-224`；T3-DELIVERY: `real_run/summary.json` 的 `artifact_inventory_total=22` 及交付报告]
- 数据性质：V101 固定输入保持 `TEST_FIXTURE_UNVERIFIED_PROVENANCE`；T3 真实单 PDF Run 使用合成测试 PDF，Document `DOC-PR-REAL-20261228065200` 的 `source_type=SYNTHETIC_TEST_DATA`，不能被写成真实业务资料或生产产品数据。[T3-DELIVERY: `real_run/summary.json`；CHAT-PREV: `POSTGRESQL_READONLY_CHECK.md`]

## 3. Ds Bit Admin 流水线实现（T2/T3）

### 3.1 数据模型与 Schema 边界

- 迁移 0002 建立 PDF 文档/版本/六类产物/审核记录模型；迁移 0003 建立 Parser Run 与 review/版本状态扩展。核心表：`products`、`product_identities`、`product_documents`、`documents`、`document_versions`、`document_artifacts`、`artifact_reviews`、`parser_runs`、`publications`、`product_document_links`、`reconciliation_tasks`、`audit_events`；**没有 `formal_parameters` 表**。[DSB-T3: `admin/migrations/0002_pdf_pipeline_artifacts.sql` 表清单；`0003_parser_run_review.sql` 变更清单]
- 六类产物枚举：`SOURCE_PDF`、`DERIVED_PDF`、`PARSE_JSON`、`PARSE_PARQUET`、`QC_REPORT`、`RUN_MANIFEST`；产物状态枚举含 `REGISTERED`、`VERIFIED`、`NOT_PRODUCED_BY_STAGE_B1` 等。[DSB-T3: `admin/src/dsbit_admin/enums.py:94-108`]
- `ParserRunRecord` 字段包含 `parser_run_id、version_id、input_source_sha256、run_status、qc_status、requested_mpn、run_dir、manifest_path、manifest_sha256、candidate_count、evidence_count、quarantined_parameter_count、formal_parameter_count、...`，持久化一次单 PDF 运行的元数据，不保存正式参数内容。[DSB-T3: `admin/src/dsbit_admin/models.py:392-427`；`service.py:1841-1935`]
- `ArtifactReviewRecord` 字段：`review_id、parser_run_id、target_type(CANDIDATE_PARAMETER|EVIDENCE)、target_id、decision(CONFIRMED|REJECTED|DEFERRED)、reason、reviewer_user_id、reviewer_role、auto_published、formal_parameter_count_unchanged、created_at`；没有任何 Formal Parameter 值写入。[DSB-T3: `admin/src/dsbit_admin/models.py:435-488`]

### 3.2 入口与服务行为

| 步骤 | 实际实现 | 关键限制/门禁 | 证据 |
|---|---|---|---|
| 1. 登记文档/版本 | `register_document`、`add_document_version`；`doc.manage` 权限（R2）；SHA 必填；`make_valid` 可置 `VALID/REGISTERED` | 不检查/解析 PDF；单条登记；`add_document_version` 可 supersede 旧 VALID 版本并重评产品关联 | [DSB-T3: `admin/src/dsbit_admin/service.py:925-1002`] |
| 2. 上传原始 PDF | `POST /api/documents/{id}/versions/{vid}/source-pdf` → `upload_source_pdf`；`doc.manage`；检查 PDF 头尾 `%PDF-`/`%%EOF`、大小上限；SHA-256 必须等于版本声明；已登记则拒绝覆盖；存到 `public/pdf` 根下 | 单文件；不是批量；不触发解析 | [DSB-T3: `admin/src/dsbit_admin/service.py:1296-1350`；`admin/src/dsbit_admin/app.py:428-440`] |
| 3. 启动 Parser Run | `POST /api/documents/{id}/versions/{vid}/parser-runs` → `start_parser_run`；R1/R2；要求版本存在且 `VALID`、声明 SHA 与 `SOURCE_PDF` 登记 SHA 匹配、`verify_artifact` 通过、同版本无 active run | 单次只跑一个已有 SOURCE_PDF；要求 `requested_mpn`；没有批量参数；202 返回后后台单子进程运行 | [DSB-T3: `admin/src/dsbit_admin/service.py:1841-1935`；`parser_runner.py:63-111`；`app.py:485-501`] |
| 4. 执行 Parser | `run_stage_b1_parser` 拼装命令：`python -m icpdf.cli stage-b1 --pdf <source> --mpn <mpn> --out <run_dir> --run-id <id>`；仅一个 `--pdf` | 无任务队列/并发调度/重试/超时取消；同步子进程由后台线程驱动 | [DSB-T3: `admin/src/dsbit_admin/parser_runner.py:1-17,75-111`] |
| 5. 产物登记与校验 | `register_artifact` 校验声明 SHA/大小/存在；解析 Manifests/阶段状态/计数；把六类产物登记到 DB；`DERIVED_PDF` 以 `NOT_PRODUCED_BY_STAGE_B1` 占位；失败按失败路径记录 | 只登记 Stage B-1 布局；无对象存储；单 run 原子登记 | [DSB-T3: `admin/src/dsbit_admin/service.py:1472,1562,2331`；`parser_run_plan.py:117-220`；T3-DELIVERY: `IMPLEMENTATION_REPORT.md`] |
| 6. 结果与 Evidence 查看 | `GET /api/parser-runs/{id}/results`；`GET /api/parser-runs/{id}/evidence/{evidence_id}` 从已登记 Evidence JSON 读取；不提供外部 API | 仅后台内部接口；不是对外 `evidence.read`；不暴露给 Morrishk | [DSB-T3: `admin/src/dsbit_admin/app.py:509-529`；`service.py` 对应 results/evidence 方法] |
| 7. 人工审核 | `POST /api/parser-runs/{id}/reviews` → `create_artifact_review`；R3 `review.act`；目标必须是该 run 的 Candidate/Evidence；追加决定；`auto_published=false`；`formal_parameter_count unchanged`；审核前后数量写审计 | 不写 Formal Parameter；不自动发布；不改变 Product lifecycle；一个 reviewer 可多条记录，无多人会签/驳回后重审状态机 | [DSB-T3: `admin/src/dsbit_admin/service.py:2930-3048`；`models.py:435-488`；`permissions.py:53-72`] |
| 8. 产品关联/发布（与 Parser 分离） | `POST /api/products/{id}/links` 关联文档；`publish` 需 `CONFIRMED` identity + 至少一个 VALID 文档；调用外部 `publish_product`（默认 `_UnconfiguredTransport` fail-closed），本地仅内存投影/对账 | 不校验 artifact_reviews/formal_parameters；无正式参数发布字段；无真实外部发布 | [DSB-T3: `admin/src/dsbit_admin/service.py:280-300,3169-3300`；`business_api.py:346-404`；`app.py:138-145`] |

### 3.3 当前真实运行与主档库状态（引用上一工单已验证结果）

- 本地 8091 PG 版 Admin 在上一工单中已验证运行：监听 PID `105536`（包装 PID `102232`），HEAD `a97fda18...`，工作区干净；`GET /api/health`、`/api/meta` 正常，`/api/products` 返回 `total=0, items=[]`，页面显示空态/共 0 条；根因是 `products` 表为空（不是 API 断开、不是权限过滤）。[CHAT-PREV: `WORK_ORDER_EXECUTION_REPORT.md:8-36,60-97`；`PRODUCT_MASTER_API_CHECK.md`；`PRODUCT_MASTER_UI_EVIDENCE/02_product_master_empty_state_prod_mgr.png`]
- DB 状态：`schema_migrations` 有 `0002/0003`；`products=0`、`product_identities=0`、`product_documents=0`、`publications=0`；`documents=2`、`document_versions=2`、`parser_runs=2`、`audit_events≈693`。文档记录为 `DOC-PR-REAL-20261228065200`（`SYNTHETIC_TEST_DATA`）与 `DOC-V101-STAGEB1`（`TEST_FIXTURE_UNVERIFIED_PROVENANCE`）。[CHAT-PREV: `POSTGRESQL_READONLY_CHECK.md`；`WORK_ORDER_EXECUTION_REPORT.md:26-36`]
- 当前 8091 进程在上一工单后保持运行；本评估未重新启动/停止任何进程。该运行实例不是生产部署，用户不可据此认为产品主档已有数据。

## 4. 人工审核 → 正式参数审批：现状与断点

### 4.1 流程图（现状，文字）

```
PDF → Document/Version（R2）
    → SOURCE_PDF 上传/校验（R2）
    → Parser Run 单 PDF（R1/R2）
    → Stage B-1 产出 candidate/evidence/3 quarantined/0 formal
    → Admin 登记 6 类产物（含 DERIVED_PDF NOT_PRODUCED）
    → R2 查看 results / R3 查看 Evidence
    → R3 追加 ArtifactReviewRecord（CONFIRMED/REJECTED/DEFERRED，auto_published=false）
    → [断点] 没有 FormalParameter 表 / 聚合 / 版本 / 审批流 / 发布投影
    → Product lifecycle publish 仅校验 identity CONFIRMED + VALID 文档（与审核记录无关）
```

### 4.2 审核为什么没有进入正式参数审批

| 断点 | 事实 | 证据 |
|---|---|---|
| 无正式参数实体 | Schema 无 `formal_parameters` 表；Product 模型无参数集合；Parser 仅产出候选/隔离参数 | [DSB-T3: `admin/migrations/0002*.sql`、`0003*.sql`；`admin/src/dsbit_admin/models.py:296-356,435-488`] |
| 审核是追加记录 | `create_artifact_review` 仅追加记录，不更新 Candidate 状态、不生成 Formal 值；`auto_published` 固定 False | [DSB-T3: `admin/src/dsbit_admin/service.py:2930-3048`] |
| 无审批工作流 | 无 Approval Request/会签/驳回后重审/发布单；R3 审核与 R4 发布角色分离有权限矩阵，但没有连接到正式参数对象 | [DSB-T3: `admin/src/dsbit_admin/permissions.py:53-72`；`service.py:2930-3048`] |
| 无正式参数发布 | `publish` 只处理产品生命周期/投影；不读取 review/formal；无 formal publish API | [DSB-T3: `admin/src/dsbit_admin/service.py:3169-3300`] |
| Parser 侧不提供正式审计层 | Stage B-1 告警写明 FormalParameterSet 为空是 by design；`formal_parameter_count` 只能是 0 | [T3-DELIVERY: `real_run/run_manifest.json:26-31`；PARSER: `orchestrator.py:669-674`；DSB-T3: `parser_run_plan.py:338-356`] |
| 外部产品读取无参数/Evidence | `ProductReadResponse` 只有 8 字段，无参数/Evidence/版本列表；不能通过当前 product.read 暴露正式参数 | [DSB-T3: `src/icpdf/api/models.py:57-95`；`repository.py:66-70`] |

**结论**：当前人工审核只能作为“证据/候选参数的审核留痕”，不能称为“正式参数审批”；正式产品参数发布链条从数据模型到 API 都尚未建立。

## 5. 十份 PDF 批量导入的缺失能力

> 工作单背景：`WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01`。T1 报告定义 10 份 PDF 默认各自独立文档（如需把某份作为另一文档新版本须 Owner 明确指定；T1 默认 PDF-010 为独立文档，不伪造历史版本）；截至证据记录，10 份 PDF 尚未生成/解析，Layer 1（本地 PG 基础设施）完成并已复核，Layer 2 与 T2–T6 未获授权/未执行；后续 T3 只验证了单 PDF 本地闭环，不应外推为十份批量已完成。[CHAT-PDF10: `admin_pdf10_validation/T1_ADMIN_AUDIT_REPORT.md:138-161`；`layer1_db_infrastructure_20261228/LAYER1_IMPLEMENTATION_REPORT.md:3-21,97-108`]

| 编号 | 缺失能力 | 现状事实 | 对 10 份 PDF 的影响 | 证据 |
|---|---|---|---|---|
| B-01 | 批量文档登记/批量版本登记 API | 仅 `POST /api/documents`（单个文档）与 `POST /api/documents/{id}/versions`（单版本）；无 batch/数组入参、无幂等批次号 | 需逐个调用 10 次，无批次状态/失败恢复 | [DSB-T3: `admin/src/dsbit_admin/app.py:390-415`；`service.py:925-1020`] |
| B-02 | 批量 PDF 上传/文件夹/ZIP 导入 | 仅单个 `POST .../source-pdf`，要求该版本已登记 SHA 且逐文件上传；无批量上传、无对象存储、无断点续传 | 10 份需逐文件登记+上传；无批次进度/重复/部分成功语义 | [DSB-T3: `admin/src/dsbit_admin/app.py:428-440`；`service.py:1296-1372`] |
| B-03 | 批量 Parser Run 调度/队列/并发 | 每版本只能启动单个 Parser Run；只在请求内生成一个后台子进程；无任务表、队列、worker 池、并发上限、优先级、取消失败重试策略 | 10 份不能一次提交；并发/资源/失败处理未定义；无批次级重跑 | [DSB-T3: `admin/src/dsbit_admin/service.py:1841-1935`；`parser_runner.py:63-111`；`cli.py` 单 `--pdf`] |
| B-04 | 批次级 Manifest/SHA/汇总报告 | Parser manifest 只针对单个 run；Admin 无 batch 表/批次汇总 manifest；六类产物按 run 登记 | 10 份缺少批次级输入清单、逐文件 SHA、成功/失败汇总、可复现实验报告 | [PARSER: `orchestrator.py:27-53,506-599`；DSB-T3: `admin/migrations/0002*.sql` 无 batch 表] |
| B-05 | 部分失败/隔离/重试/对账语义 | 单 run 有 failed 路径记录；Admin reconciliation 面向产品发布同步，不是批量导入；无 per-batch partial failure/recovery API | 10 份中某份失败时无统一批次状态、补偿、重跑与审计口径 | [DSB-T3: `admin/src/dsbit_admin/service.py:1841-1935`；`app.py:548-557`（reconciliation 属于产品发布）；T1 报告 §5] |
| B-06 | 10 份 PDF 实际来源/授权/数据性质 | T1 明确 10 份 PDF 未生成/未解析；V101 固定输入是 fixture；T3 单 PDF 是 `SYNTHETIC_TEST_DATA` | 不能在未确认来源/许可/真实性的情况下把 10 份当作正式业务数据；不能把合成数据混入真实主档 | [CHAT-PDF10: `T1_ADMIN_AUDIT_REPORT.md:77-102`；T3-DELIVERY: `real_run/summary.json`] |
| B-07 | 产品/身份关联与正式参数发布 | Parser Run 完成后不会自动创建 Product/ProductIdentity（当前 products=0、identities=0）；无 Formal Parameter；products 发布只校验 identity+VALID doc | 即便解析 10 份，也不会自动形成 10 个正式产品主档/参数；需要人工身份确认与后续模型设计 | [CHAT-PREV: `POSTGRESQL_READONLY_CHECK.md`；DSB-T3: `service.py:1841-1935,3169-3300`] |
| B-08 | 批量后台 UI/批次监控 | Admin SPA 未有批量上传/批次看板/失败重试入口；后端也无 batch API | 操作员无法通过 UI 一次管理 10 份任务 | [DSB-T3: `admin/src/dsbit_admin/static/app.js` 无 batch 路由调用；`app.py:201-596`] |
| B-09 | 生产存储/部署/安全边界 | Parser 输出本地目录；Admin 本地 PDF 根 `E:\workspace\.scratch\dsbit-admin-03-dev\public\pdf`；无 S3/生产 PG；Admin 是模拟 OIDC | 10 份生产批量还缺对象存储、生产认证、限流、备份、审计和部署授权 | [DSB-T3: `admin/src/dsbit_admin/parser_runner.py:1-17`；PARSER: `orchestrator.py:669-674`；CHAT-PREV: `POSTGRESQL_READONLY_CHECK.md`] |
| B-10 | 容量/性能/幂等/重复输入保护 | 无批量并发测试、单 run 性能基线、重复文件指纹批次级告警；`register_document` 只有重复指纹提示 | 10 份规模虽小，但缺少重复/重跑/版本冲突的批次级控制与验收标准 | [DSB-T3: `admin/src/dsbit_admin/service.py:925-965`] |

## 6. 对验收问题的直接回答（PDF/审核部分）

1. **PDF 解析产物如何进入产品主数据关联链路？**
   - 现状：`Document/Version` 由 R2 登记；`SOURCE_PDF` 上传绑定版本 SHA；Parser Run 登记六类产物/候选/Evidence；R2 可通过 `/api/products/{id}/links` 把已有 Document 链接到已有 Product；但 Parser Run 不会自动创建 Product/Identity；R3 审核只记录；Formal Parameter 不存在。因此“解析产物 → 产品主档正式参数”的链路在 Formal/审核发布处断开。
2. **人工审核如何进入正式参数审批？**
   - 现状不能进入；只有 `ArtifactReviewRecord` 追加记录、`auto_published=false`、`formal_parameter_count_unchanged=true`。要建立正式审批，必须先有 Formal Parameter 数据模型、审批流/会签/版本/发布投影与 API，均未实现且未获授权。
3. **十份 PDF 批量导入缺什么？**
   - 见 §5 的 B-01 至 B-10：批量登记/上传、批量调度队列、批次 Manifest、部分失败/重试/对账、批次 UI、10 份来源与数据性质确认、正式参数/产品关联、生产存储/认证/部署、容量幂等等。
4. **候选/正式/证据/警告语义必须保留什么？**
   - 候选与正式严格区分；`FormalParameterSet` 为空、`formal_parameter_count=0` 不得伪造成已发布；`PASS_WITH_WARNINGS` 不得改成 PASS；`DERIVED_PDF` 保持 `NOT_PRODUCED_BY_STAGE_B1`；V101 保持 `TEST_FIXTURE_UNVERIFIED_PROVENANCE`；T3 单 PDF 是合成测试数据 `SYNTHETIC_TEST_DATA`；不得自动确认/自动发布。

## 7. 未验证事项与披露

- 本次未运行 Parser、未上传 PDF、未写入数据库、未重新核对 `dsbit_admin_local` 当前计数；当前状态引用上一工单已验证交付与 T3 审核包。
- 本次未执行十份 PDF 的 T2–T6，也未验证 10 份 PDF 是否存在/可解析；只盘点已有 T1/Layer1 证据与代码能力。
- Admin 的 `/api/business-api/*` 是本地内部适配/预览，不是外部 Business API；Parser Run/结果/Evidence/审核接口仅后台内部可用，未授权开放给 Morrishk。
- 任何后续实现（Formal Parameter Schema、批量调度、自动发布、生产存储、OAuth/ACL 变更）均不在本工单授权范围，需独立 Owner 批准与独立 Reviewer 复核。