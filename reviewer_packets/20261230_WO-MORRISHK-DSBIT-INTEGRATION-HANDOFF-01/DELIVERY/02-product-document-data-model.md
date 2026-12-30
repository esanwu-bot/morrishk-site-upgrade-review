# 02 — Product → Document → Document Version → Parser Run → Artifacts 数据关联模型

| 字段 | 内容 |
|---|---|
| 报告日期 | 2026-12-30（Asia/Shanghai） |
| 核查基线 | Ds Bit Admin `E:\workspace\.scratch\dsbit-admin-03-dev` HEAD `a97fda1`；Parser `E:\workspace\icpdf-extractor-stage-b1` HEAD `55852f1`；Morrishk 主工作树 `058d4c3` 与 rev1 `0146cee` |
| 核查方式 | 只读读取迁移、模型、Postgres Store、Service、迁移 SQL 与样本 Run 文件；未连接数据库、未执行 DDL、未修改任何模型 |
| 主要结论 | Ds Bit Admin 已有 Product/Identity/Document/Version/Run/Artifact/Review 的**内部关联模型**；Business API `product.read` 使用的是另一套隔离的 `product_read` Schema，两者当前**没有数据桥接**；正式参数没有独立模型 |

## 0. 证据口径

- **已由代码证实**：直接读取 `admin/migrations/0002_pdf_pipeline_artifacts.sql`、`0003_parser_run_review.sql`、`admin/src/dsbit_admin/models.py`、`postgres_store.py`、`service.py`、`store.py`、`src/icpdf/api/models.py`、`postgres_repository.py`、`001_product_read_schema.sql`。
- **尚未验证**：本地/测试/生产数据库中当前实际行、索引、约束与数据状态；本轮未连接任何数据库。
- **Agent 推断或建议**：§5 的桥接建议与后续模型设计要求，均不代表已实现或已批准。

## 1. Ds Bit Admin 内部数据模型（`dsbit_admin` Schema）

### 1.1 实体与关系总览

```text
dsbit_admin.products (product_id)
  ├── current_identity_id ──> product_identities (identity_id, product_id)
  └── product_documents (link_id) ──> documents (document_id)
                                         └── document_versions (document_id, version_id, version_label)
                                                ├── parser_runs (parser_run_id, version_id) 1:N
                                                │     ├── document_artifacts (artifact_id, parser_run_id) 1:N
                                                │     ├── artifact_reviews (review_id, parser_run_id) 1:N
                                                │     └── evidence_manifests (evidence_manifest_id, parser_run_id) 0..1
                                                └── document_artifacts（SOURCE_PDF 等版本级产物，parser_run_id 为空）
```

`dsbit_admin.v_artifact_trace` 为数据库视图，用于把 artifact 与文档/版本/Run 追溯关联（迁移 0002，已由代码证实；当前实际视图状态未连库验证）。

### 1.2 主要表及关键字段

| 表 | 关键字段（源码模型/迁移可见） | 业务含义 | 关联/约束事实 | 证据等级 |
|---|---|---|---|---|
| `products` | `product_id`、`lifecycle_stage`（L1～L9）、`product_label`、`description`、`current_identity_id`、`row_version`、`withdrawal_kind`、`allow_withdrawn_restore`、`last_publication_sync`、`scope`（占位字段，不是 tenant_id） | Ds Bit Admin 管理的产品主档 | 主键 `product_id`；`current_identity_id` 指向一个 Identity；支持乐观锁 `row_version`；产品生命周期发布与“正式参数发布”无关 | 已由代码证实；运行态尚未验证 |
| `product_identities` | `identity_id`、`product_id`、`mpn_raw`、`brand_raw`、`mpn_norm`、`brand_norm`、`normalizer_version`、`identity_state`、`active`、`product_business_key`、`source_document_id` | 产品身份与 MPN/品牌归一行 | 一个 Product 可保留多条 Identity 历史，`current_identity_id` 指当前身份；`identity_state` 为 RAW / PENDING_BRAND / PENDING_CONFLICT / INVALID / PENDING_REVIEW / CONFIRMED；`product_business_key` 当前默认为空、代码注释明确不本地生成 | 已由代码证实 |
| `product_documents` | `link_id`、`product_id`、`document_id`、`relation_role`（`PRIMARY` / `SUPPORTING`）、`linked_by`、`link_reason`、`linked_at` | 产品与文档的多对多关联 | Product N—M Document；同一产品可由一个主文档与多个支持文档关联；link/unlink 是 Ds Bit Admin 内部写操作；不会自动修改文档版本或解析产物 | 已由代码证实；实际数据尚未验证 |
| `documents` | `document_id`、`title`、`source_type`、`data_origin`（SYNTHETIC_TEST_DATA / REAL_BUSINESS_DATA / TEST_FIXTURE_UNVERIFIED_PROVENANCE）、`synthetic_notice`、`versions`、`current_version_id`、`created_by/at`、`updated_at` | 文档主档 | `document_id` 注释明确为源文档标识，不是公共路由或身份字段；`data_origin` 记录来源；`synthetic_notice` 记录合成数据披露 | 已由模型代码证实；DB 列名以迁移为准 |
| `document_versions` | `version_id`、`document_version`（版本标签）、`file_sha256`、`version_state`（REGISTERED / VALID / SUPERSEDED / INVALIDATED / WITHDRAWN / ARCHIVED）、`note`、`source_file`、`source_file_size_bytes`、`parse_status`（NOT_RUN / COMPLETED / FAILED）、`qc_status`、`evidence_count`、`current_parser_run_id`、`registered_at`、`changed_at/by` | 文档不可变版本及最新解析摘要 | 版本归属 Document；`current_parser_run_id` 指向最新有效运行；版本状态与解析/QC 状态是不同维度 | 已由模型/迁移证实 |
| `parser_runs` | `parser_run_id`、`version_id`、`input_source_sha256`、`run_status`（QUEUED / RUNNING / COMPLETED / FAILED）、`failed_stage`、`qc_status`、`parser_callable/version/implementation_commit/fingerprint`、`requested_mpn`、`page_count/table_count/candidate_count/evidence_count/quarantined_parameter_count/formal_parameter_count`、`run_dir`、`run_manifest_relpath/sha256`、`parse_result_relpath`、`qc_report_relpath`、`warnings`、`error_code/message`、`started_at/finished_at/created_at`、`run_metadata` | 一次单 PDF Parser Run 及结果摘要 | `run_dir`/`relpath` 为 Admin 内部存储定位；同一版本文档只允许一个 QUEUED/RUNNING 活跃运行；当前代码无取消接口，`cancellable=false` | 已由代码/迁移证实；当前运行态尚未验证 |
| `document_artifacts` | `artifact_id`、`file_id`（可空）、`artifact_type`（六类之一）、`artifact_status`（REGISTERED / NOT_PRODUCED_BY_STAGE_B1 / NOT_PRODUCED）、`document_id`、`version_id`、`parser_run_id`（可空）、`source_artifact_id`、`original_filename`、`source_relpath`、`source_origin_path`、`storage_relpath`、`file_sha256`、`file_size_bytes`、`media_type`、`schema_version`、`record_count`、`created_by/at` | 每次上传/运行登记的文件或 NOT_PRODUCED 占位记录 | `parser_run_id` 对 SOURCE_PDF 可为空（版本级登记）；新运行的其它产物绑定 `parser_run_id` 与 `source_artifact_id`；`storage_relpath/source_origin_path/run_dir` 为内部定位，不得向 Business API 暴露 | 已由代码/迁移证实；实际行尚未验证 |
| `artifact_reviews` | `review_id`、`document_id`、`version_id`、`parser_run_id`、`target_type`（CANDIDATE_PARAMETER / EVIDENCE）、`target_id`、`target_snapshot`、`decision`（CONFIRMED / REJECTED / DEFERRED）、`review_note`、`reviewed_by`、`reviewed_by_name`、`reviewed_at`、`revision`、`supersedes_review_id`、`created_at` | 对候选参数或 Evidence 的人工审核记录 | append-only；同一 `parser_run_id + target_type + target_id` 通过 `revision` 递增；审核不改变原始 artifact，也不生成正式参数；对外结果固定返回 `auto_published=false`，并返回 `formal_parameter_count_unchanged=run.formal_parameter_count`（当前样本为 0）；无 artifact 类型直接审核目标 | 已由模型/迁移及 Service 证实 |
| `evidence_manifests` | `evidence_manifest_id`、`parser_run_id`、`evidence_sha256`、`evidence_count`、`link_count`、`missing_evidence_ids` 等 | Evidence 文件级清单登记 | 每个 Parser Run 至多一条；**不是逐条 Evidence 表**；单条 Evidence 仍从 `evidence/evidence.json` 现场读取 | 已由代码证实 |
| 正式参数 | **无独立表/模型** | — | 没有 `formal_parameters` 表、无正式参数版本/批准/发布状态机、无发布 API；解析输出中的 `formal_parameter_set` 必须为空，`formal_parameter_count` 强制为 0 | 已由代码证实 |

### 1.3 六类产物与关联的边界

- `SOURCE_PDF` 作为版本文档级产物登记，`parser_run_id` 为空；每次 Parser Run 创建新的 `DERIVED_PDF NOT_PRODUCED` 占位行，它绑定该 `parser_run_id` 并指向源产物 `source_artifact_id`，但没有 `file_id`、`storage_relpath`、哈希、大小或媒体类型。
- 其余四类（`PARSE_JSON`、`PARSE_PARQUET`、`QC_REPORT`、`RUN_MANIFEST`）在 Parser Run 完成后按根 manifest 分类并登记到该 Run；`QC_REPORT` 与 run manifest 类型专门分类，不混入 `PARSE_JSON`。
- “数据库存在 `document_artifacts` 行”与“物理文件存在且完整”不是同一命题：代码提供 `artifact verify`/`trace` 与 integrity-verified 读取路径；本轮未连接数据库，不能把模型存在等同于当前库中实际登记，也不能把登记行等同于文件一定存在。实际读取/校验实现与测试见 03 报告。

## 2. Parser 输出内的身份与 Product 关系（不能与 Admin/Morrishk 产品混同）

当前样本 `ar-20261228T065201-18149555` 的原始输出显示三套不同的 Product/Document 标识：

| 标识 | 来源 | 当前值（样本） | 语义 |
|---|---|---|---|
| 根 Run ID | Admin / 根 manifest | `ar-20261228T065201-18149555` | Admin Parser Run 调度标识 |
| Parser 内部 Run ID | `parse/.../run_manifest.json` | `ar-20261228T065201-18149555-parse` | Parser 子进程 Run ID，和根 Run 是 1:1 派生关系 |
| Parser 输出 `document_id` | `domain/domain_result.json`、`parse/.../document.json`、`parse_result.json` | `doc-e0a682d1d883`（文档 SHA-256 前缀） | Parser 对输入 PDF 的内容哈希派生标识；**不等于 Admin 通过 `POST /api/documents` 创建的 `document_id`**，除非 Admin 明确建立映射；本轮样本未验证该映射 |
| Parser 输出 `product_id` | `domain/domain_result.json` 等 | `prod-doc-e0a682d1d883`（文档派生） | 按单文档派生的解析产品实体；**不是** `dsbit_admin.products.product_id`，也不是 Morrishk 本地产品 `id` |
| 请求 MPN | 根 manifest / 解析输入 | `SYN-ABC-123` | 合成/测试用 MPN，不能作为真实产品身份发布依据 |
| Admin `requested_mpn` / Admin Product | Admin 表单/数据库 | 运行态未查 | Admin Product/Identity 是管理主档；当前代码没有自动把 Parser 输出 `product_id` 绑定到 Admin Product 的逻辑 |
| Morrishk 产品 | Morrishk 本地管理库 / 合成 Mock 数据 | 运行态未查 | Morrishk `id` 为本地产品主键；与 Ds Bit Product/Identity 无共享主键或映射表 |

**结论**：当前数据模型中，`Product → Document → Version → Parser Run → Artifacts` 的 Admin 关联是“管理主档 + 显式 link 表 + 版本/运行/产物登记”的关系；Parser 内部 `product_id` 是文档派生的解析实体，不代表已进入 Ds Bit 产品主档，更不等于 Morrishk 产品。后续任何映射必须显式设计并记录数据来源与身份冲突规则，禁止以 MPN 或显示名称自动合并（建议）。

## 3. `product.read` v4 的独立数据模型（与 Admin 数据源断开）

| 项目 | 实现事实 | 证据等级 |
|---|---|---|
| 独立 Schema | `src/icpdf/api/migrations/001_product_read_schema.sql` 定义 `product_read` Schema，主要表为 `product_read.product_documents`、`product_read.product_identities`、`product_read.pending_product_records` | 已由代码/迁移证实 |
| Repository 数据源 | 仅接受 `postgresql://`/`postgres://`，host 只允许回环，`dbname` 必须为 `icpdf_wp02_test`；每次请求 `SET TRANSACTION READ ONLY`；以 `UNION ALL ... LIMIT 2` 查 `product_documents + product_identities` 与 `pending_product_records` | 已由代码证实 |
| 与 Admin 关系 | 不读取、不连接、不投影 `dsbit_admin.*`；没有同步作业、外键、视图或视图桥接；Admin 的 `business_api.py` 只是本地预览适配器，不是 `product.read` 数据源 | 已由代码证实 |
| 查询键 | 仅 `document_id`；没有按 MPN、品牌、产品主键、产品业务键的查询实现 | 已由代码证实 |
| 200 响应字段 | 固定 8 字段：`uid`、`pbk1`、`brand`、`mpn`、`identity_status.brand_status/mpn_status`、`document_id`、`document_version`、`normalizer_version`；`login/pending` 分支 `uid/pbk1` 必须为 null；`document_version` 必须出现可为 null | 已由代码证实 |
| 身份状态 | `brand_status`: `CONFIRMED` / `PENDING_BRAND`；`mpn_status`: `CONFIRMED` / `PENDING`；两维度独立；`uid=CONFIRMED 且 mpn=CONFIRMED` 时才允许非 null，否则必须 null | 已由代码证实 |
| `uid/pbk1` 语义 | 可空字符串；只在两维度均 CONFIRMED 时由查询给出；不能当作 Morrishk 产品主键或 Ds Bit Admin 产品 ID | 已由代码证实 |
| `document_version` | 字符串或 null；null 表示没有可靠版本依据，必须显式保留字段，不能用省略字段或编造版本替代 | 已由代码证实 |
| 不含字段 | 无 `lifecycle_status`、无 Admin `product_id`、无 Document Version 表主键、无 Parser Run、无 Artifacts、无 Candidate/Evidence/QC、无 Formal Parameter、无路径/内部文件名 | 已由代码证实 |
| 数据来源状态 | `product_read` 表中的具体行/是否已有真实数据：**未连接，无法确认**；代码只允许 `icpdf_wp02_test` 且为只读测试约束 | 尚未验证 |

**结论**：即使未来 Morrishk 接入 `product.read` v4，也只能按已知 `document_id` 读取一个文档维度的最小产品身份快照；它不能回答“按 MPN/品牌搜索产品”“某个产品有哪些文档与版本”“解析进度/产物/证据/正式参数是什么”。这些必须通过新合同、新端点与新数据桥接解决。

## 4. 数据状态与语义边界

1. **`CONFIRMED` 不等于 `FORMAL`**：`product_identities.identity_state=CONFIRMED` 只表示产品身份归并结论；正式参数/正式产品数据是另一套独立语义，当前无对应存储/发布模型。
2. **`PASS_WITH_WARNINGS` 不等于无警告 PASS**：`qc_status` 与 QC 文件中的 warnings 必须原样保留；不能因解析完成或 QC 通过自动晋升为正式产品参数。
3. **候选参数不等于正式参数**：`domain_result.json` 的 `quarantined_parameters` 被 Admin UI 展示为候选参数，但它们不是独立数据库表；审核 CONFIRMED 也不改变该集合，不生成正式参数。
4. **产品生命周期发布不等于正式参数发布**：Admin 的 R4 `lifecycle.publish_act` 只发布产品主档公开投影；与 `formal_parameters` 无关，代码明确禁止将二者合并推断。
5. **`data_origin` 与来源披露必须贯穿**：文档的 `data_origin`/`synthetic_notice` 属于 Admin 文档元数据，Parser 输出另有 `requested_mpn=SYN-ABC-123` 等测试特征；任何样本/测试数据，在进入 Morrishk 展示或验收前必须保留来源披露，不得伪装为真实业务产品。

## 5. 建议的目标关联模型（未实现、未批准）

> 以下均为 **Agent 推断或建议**，仅用于后续设计输入；不构成本工单代码/数据库修改。

建议在后续独立工单中明确以下最小关系，并避免跨系统直接读库：

```text
Morrishk Product (local id) 
   ──(显式外部引用，需唯一约束与审计)──> DsBit product_business_key / identity
DsBit Product (product_id)
   ── product_documents (PRIMARY/SUPPORTING) ──> Document
Document ── DocumentVersion (version_label/version_id)
DocumentVersion ── ParserRun (latest/current_parser_run_id 仅摘要；历史列表显式查询)
ParserRun ── Artifact (六类，DERIVED_PDF 可 NOT_PRODUCED)
ParserRun ── Candidate/Evidence/QC/Review（对外仅在独立授权后按最小字段投影）
FormalParameter（独立模型/状态机/发布审计，当前不存在）
```

设计约束建议：

- 为 Morrishk 与 Ds Bit 的关联建立显式映射键与来源字段，禁止用 MPN 文本自动拼接或把本地 `id` 当全局 ID；
- Business API 只返回对调用方最小必要的业务标识和不透明引用；内部路径、存储定位、`source_origin_path`、`run_dir`、`manifest_relpath` 必须留在 Admin/Ds Bit 内部；
- `product.read` v4 保持单文档最小响应，不趁机扩张 `lifecycle_status` 或 Evidence 字段；列表/搜索/文档摘要/解析摘要属于新合同决策，先在 WO-02 冻结；
- 正式参数必须独立建模与发布，不能从 Review CONFIRMED 自动生成；`formal_parameter_count=0` 应作为当前系统的真实上限，而不是 UI 文案；
- 在未确认 Admin `document_id` 与 Parser `doc-e0a...` 之间映射策略前，不得把当前样本的 `document_id/product_id` 写入真实产品主档。

## 6. WP-02 结论

- 内部模型已具备从产品到文档版本、Parser Run、六类 Artifact、审核与 Evidence 清单的完整**登记骨架**；但缺少正式参数实体、缺少候选/逐条 Evidence 的一等表，且解析输出 `product_id` 与 Admin/Morrishk Product 的映射未建立。
- 对外 `product.read` v4 与本内部模型完全隔离，数据桥接为 **`NOT_IMPLEMENTED`**；任何“Morrishk 可读取 Ds Bit 产品/文档/解析结果”的说法目前都不成立。