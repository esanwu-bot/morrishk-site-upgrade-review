# 02 — 产品、文档与解析运行数据模型

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-INTEGRATION-CONTRACT-SECURITY-01` |
| 文件 | `02-product-document-parser-data-model.md` |
| 日期 | 2026-12-30 |
| 性质 | 数据模型设计；**不修改任何 schema/数据，不冻结合同** |

## 0. 固定基线与证据等级

沿用 `01-data-ownership-and-authority.md` 第 0 节基线：

- Ds Bit `E:\workspace\.scratch\dsbit-admin-03-dev` @ `a97fda181a38a502976a3ec544e56c78bbaff1d2`（`feat/wo-admin-parser-run-review-01`）
- Morrishk foundation `058d4c3111a7a7820ddec56d02197d5f1cdfab78`；rev1 `0146cee49adb88cf6cff203b5e8629358ea079a5`
- Parser Stage B-1 `55852f126d50971c67c42f0c2613ae585217adfd`
- Handoff-01 审核包 `2cda0c6f7b4307488c0cc4e486e29b5881f19694`

证据等级的标注意义同 01：`VERIFIED_FACT` / `DOCUMENTED_FACT` / `DESIGN_PROPOSAL` / `OWNER_DECISION_REQUIRED` / `NOT_VERIFIED` / `BLOCKED`。本报告涉及的新字段、新基数和新生命周期均为 `DESIGN_PROPOSAL` 或 `OWNER_DECISION_REQUIRED`，不得理解为当前已实现。

## 1. 当前模型事实（已核验）

| 事实 | 证据等级 | 证据 |
|---|---|---|
| Ds Bit Admin 已存在表：`products`、`product_identities`、`product_documents`、`documents`、`document_versions`、`parser_runs`、`document_artifacts`、`artifact_reviews`、`evidence_manifests` | `VERIFIED_FACT` | `admin/migrations/0002_pdf_pipeline_artifacts.sql`、`0003_parser_run_review.sql`；`admin/src/dsbit_admin/models.py` @ `a97fda1` |
| `product_documents` 直接连接 `product_id` 与 `document_id`，含 `relation_role=PRIMARY/SUPPORTING`、`linked_by`、`reason`、`linked_at`；当前 `document_id` 由文档注册请求体提供（string，1–128） | `VERIFIED_FACT` | `models.py:ProductDocumentLink`、`DocumentRegisterRequest.document_id`；`0002...sql` |
| `products.product_id` 格式为 `PRD-<12位大写hex>`；`document_versions.version_id` 为 `VER-<12位大写hex>`；`document_artifacts.artifact_id` 为 `ART-<12位大写hex>`；均由 `_uid(prefix)` 生成 | `VERIFIED_FACT` | `service.py` @ `a97fda1`（`_uid`：`f"{prefix}-{uuid.uuid4().hex[:12].upper()}"`） |
| `parser_runs.parser_run_id` 格式为 `ar-<YYYYMMDDTHHMMSS>-<uuid4[:8]>`；内部 `<root parser_run_id>-parse` 为解析器内部运行标识 | `VERIFIED_FACT` | `service.py` 约 1905 行；样本根/内部 manifest @ `a97fda1`；Parser Stage B-1 @ `55852f1` |
| `product_business_key` 当前保持 `NULL`，编码状态 `UNFROZEN_NOT_GENERATED`；代码多处禁止本地伪造 `pbk1` | `VERIFIED_FACT` | `service.py` @ `a97fda1` |
| Business API v4 `product_read` Schema 只有 `product_identities`（`product_uid`、`pbk1`、`brand_norm`、`mpn_norm`、`variant_key`、身份状态、normalizer 版本）、`product_documents`（`document_id`、`product_uid`、`document_version`、`normalizer_version`）和 `pending_product_records`；与 `dsbit_admin` 无桥接 | `VERIFIED_FACT` | `src/icpdf/api/migrations/001_product_read_schema.sql`、`postgres_repository.py` @ `a97fda1` |
| Morrishk 本地产品表 `{{%product}}` 无 Document Version / Parser Run / Artifact / Candidate / Evidence / QC / Review / Formal Parameter 字段；`PdfId`/`Pdf` 是本地媒体字段 | `VERIFIED_FACT` | `models/SnsiiProduct.php` @ `058d4c3`；`admin/src/api/products.ts` @ `058d4c3` |
| 样本 Run `ar-20261228T065201-18149555`：1 个 SOURCE_PDF、15 个 PARSE_JSON、2 个 PARSE_PARQUET、1 个 QC_REPORT、根+内部 2 个 RUN_MANIFEST；`DERIVED_PDF=NOT_PRODUCED`；16 原始 candidates、16 evidence、3 quarantined、0 formal | `VERIFIED_FACT` | Handoff-01 03 报告；样本 manifest/domain_result @ `a97fda1` |

## 2. 建议概念模型（ER 图）

> 以下为**目标概念模型**（`DESIGN_PROPOSAL`）；实线关系已有内部实现基础，虚线/新实体为未来建议，不代表已建表。

```mermaid
erDiagram
    PRODUCT ||--o{ PRODUCT_IDENTITY : "current identity"
    PRODUCT ||--o{ PRODUCT_DOCUMENT_LINK : "has links"
    DOCUMENT ||--o{ PRODUCT_DOCUMENT_LINK : "linked to"
    DOCUMENT ||--o{ DOCUMENT_VERSION : "versions"
    DOCUMENT_VERSION ||--o{ PARSER_RUN : "parsed by"
    PARSER_RUN ||--o{ ARTIFACT : "produces/metadata"
    PARSER_RUN ||--o| EVIDENCE_MANIFEST : "has"
    PARSER_RUN ||--o{ CANDIDATE_PARAMETER : "projected"
    CANDIDATE_PARAMETER ||--o{ EVIDENCE_LINK : "evidenced by"
    PARSER_RUN ||--o{ ARTIFACT_REVIEW : "reviewed"
    PRODUCT_IDENTITY ||--o| FORMAL_PARAMETER : "future published source (not implemented)"
    CANDIDATE_PARAMETER ||--o| FORMAL_PARAMETER : "future release candidate (not implemented)"

    PRODUCT {
      string product_id PK "internal, e.g. PRD-..."
      string product_business_key UK "PROPOSED; currently NULL/unfrozen"
      string product_label
      string lifecycle_stage
      int row_version
    }
    PRODUCT_IDENTITY {
      string identity_id PK
      string product_id FK
      string mpn_raw
      string mpn_norm
      string brand_raw
      string brand_norm
      string normalizer_version
      string identity_state
      bool active
      string source_document_id
    }
    PRODUCT_DOCUMENT_LINK {
      string link_id PK
      string product_id FK
      string document_id FK
      string relation_role "PRIMARY|SUPPORTING"
      string linked_by
      string reason
      timestamp linked_at
    }
    DOCUMENT {
      string document_id PK "external; currently caller-supplied"
      string title
      string source_type
      string data_origin "synthetic|real"
      string current_version_id FK
    }
    DOCUMENT_VERSION {
      string version_id PK "VER-..."
      string document_id FK
      string document_version "display label"
      string file_sha256
      string version_state
      string parse_status
      string qc_status
      string current_parser_run_id FK
    }
    PARSER_RUN {
      string parser_run_id PK "ar-YYYYMMDDTHHMMSS-8hex"
      string version_id FK
      string run_status
      string qc_status
      int candidate_count
      int evidence_count
      int quarantined_parameter_count
      int formal_parameter_count "currently must remain 0"
    }
    ARTIFACT {
      string artifact_id PK "ART-..."
      string parser_run_id FK
      string artifact_type "6 types"
      string artifact_status "REGISTERED|NOT_PRODUCED"
      string mime_type
      int size_bytes
      string sha256
      string manifest_scope "root|internal (RUN_MANIFEST)"
      timestamp created_at
    }
```

## 3. 标识符（ID）设计规则

### 3.1 现有 ID 能力（事实）

| 实体 | 当前生成主体 / 格式 | 当前约束 | 备注 |
|---|---|---|---|
| Product 内部主键 | Ds Bit Admin `PRD-` + 12 hex | 内部 ID | 不对外承诺语义（`VERIFIED_FACT`） |
| `product_business_key` | **未生成/未冻结** | 当前 `NULL`，`UNFROZEN_NOT_GENERATED` | v4 `uid/pbk1` 是 `product_read` 冻结字段，不等同于新外部键（`OWNER_DECISION_REQUIRED` D-02） |
| Document ID | 当前调用方提供（字符串） | 1–128 字符；Admin 不生成 | 设计建议改由 Ds Bit Admin 生成/验证（D-04） |
| Document Version ID | Ds Bit Admin `VER-` + 12 hex | 全局唯一、不可变（设计约束） | `document_version` 是可读标签，不等于版本主键（`VERIFIED_FACT` + `DESIGN_PROPOSAL`） |
| Parser Run ID | Ds Bit Admin `ar-YYYYMMDDTHHMMSS-8hex` | 每次执行新建 | 内部 `<parser_run_id>-parse` 只作 Parser 内部标识（`VERIFIED_FACT`） |
| Artifact ID | Ds Bit Admin `ART-` + 12 hex | 每次登记新建 | `NOT_PRODUCED` 占位亦有 `artifact_id`，但无文件哈希/大小（`VERIFIED_FACT`） |

### 3.2 设计提案（`DESIGN_PROPOSAL`，涉及决策见 09）

1. **Product 外部稳定键 `product_business_key`（D-02）**
   - 推荐格式：`prd_` + 26 位 Crockford Base32（例如 `prd_01J...` 风格的 128-bit opaque key），由 Ds Bit Admin 在创建/确认产品时生成**一次**，此后不可变。
   - 不由 MPN/brand/hash/内部 `product_id` 派生；不暴露 `PRD-...` 内部主键；不直接复用 v4 `pbk1`/`uid`（二者语义由冻结 v4 定义）。`pbk1` 是否继续保留旧字段以兼容 v4，属于 D-02 的选项比较，不在本设计自行冻结。
   - 生命周期：创建时生成 → 身份变更/新文档版本不改变 → 产品合并/撤销需显式迁移规则（另行决策），不得原位重写。
   - 约束：历史产品若无外部键，不得在查询时临时编造；由受控 backfill/映射工单处理。
2. **Document ID（D-04）**
   - 推荐由 Ds Bit Admin 生成不可变外部文档 ID（如 `doc_` + 26 位 Crockford Base32；具体字符集由 Owner 确认）；全局唯一，不复用，不因重新上传或版本替换而变化。
   - 迁移现有文档：保持既有 `document_id` 原值作为不可变外部 ID（校验唯一/格式），不重新分配，不把 Parser 内部 `doc-<hash>` 当作外部 ID；旧值与新格式并存需在合同层声明 `document_id` 为 opaque string，不做格式硬校验。
   - `document_id` 与 `product_id` 是对象 ID；`product_document_link` 是唯一关联事实来源，禁止把 `document_id` 当作产品 ID 使用。
3. **Document Version ID（D-04 附带）**
   - 保持 Ds Bit Admin 生成的不可变 `version_id`（当前 `VER-...`）；`document_version` 是业务显示标签，允许业务命名但不作为主键。
   - 同一 `document_id` 下可存在多个版本；`current_version_id` 为指针，不是版本本身。历史版本不可变；更新文件必须新建版本，禁止原地覆写旧版本文件/哈希。
4. **Parser Run ID**
   - 保持 Ds Bit Admin 每次解析运行生成新 ID（`ar-YYYYMMDDTHHMMSS-8hex` 或未来经 Owner 同意的命名）；同一版本重复解析产生**新 Run**，旧 Run/Artifact/Review 保留。
   - 运行 ID 不可变；`current_parser_run_id` 仅在成功完成并完成校验后更新（建议规则）；失败 Run 保留并可追溯，不作为当前结果。
5. **Artifact ID**
   - 保持每次登记生成不可变 `ART-...`；类型由枚举约束；外部 API 将 `artifact_id` 作为 opaque string。`NOT_PRODUCED`（当前 `DERIVED_PDF`）仍有 `artifact_id` 与 `artifact_status`，但 `mime_type/size_bytes/sha256` 为 `null`，不生成假文件/假哈希。

## 4. 实体关系、基数和关键约束

| 关系 | 建议基数 | 语义/约束（`DESIGN_PROPOSAL`，除非注明事实） | 当前事实/差异 |
|---|---|---|---|
| Product → ProductIdentity | 1:N（时间上），1 个 current/active | 身份可有多条历史（如 identity 修正/重新确认）；`products.current_identity_id` 指向当前；不得覆盖历史审计记录 | 当前表存在 `product_identities` / `products.current_identity_id`（`VERIFIED_FACT`） |
| Product → Document | N:M（经 `product_documents`） | 一个产品可关联多个 PDF；一个文档可关联多个产品（共享/重复场景必须可审计）；每条 link 有 `relation_role`、`reason`、`linked_by`、`linked_at` | 当前 `product_documents` 已有该结构（`VERIFIED_FACT`） |
| Product → PRIMARY 文档 | 0..N（建议约束：同一产品最多 1 个 active PRIMARY，可按 Owner D-05 改为 0..1） | 明确主文档用于展示/默认解析结果；重复 PRIMARY 应拒绝或要求解除旧 PRIMARY（409） | 当前模型支持多条 link 但**未确认**业务层唯一约束；建议补业务规则（`DESIGN_PROPOSAL`） |
| Product → SUPPORTING 文档 | 0..N | 辅助资料；不自动替代 PRIMARY 展示 | 当前允许 `SUPPORTING`（`VERIFIED_FACT`） |
| Document → DocumentVersion | 1:N | 初始版本；新文件=新版本；`current_version_id` 指针；历史保留 | `document_versions` / `documents.current_version_id` 已存在（`VERIFIED_FACT`） |
| DocumentVersion → ParserRun | 1:N | 同版本可重新解析多次；至少记录每次 Run；建议最多 1 个处于 `QUEUED/RUNNING` 的活跃 Run（防并发，需未来迁移/约束） | 当前可查询每版本 runs；并发约束 `NOT_VERIFIED`/待实现 |
| ParserRun → Artifact | 1:N（每类至少语义记录，`DERIVED_PDF` 允许 `NOT_PRODUCED`） | 根与内部 `RUN_MANIFEST` 可同时存在，`manifest_scope` 区分；所有 Artifact 归属于单个 Run；`SOURCE_PDF` 概念上版本级但经 Run 暴露副本/引用 | 当前 6 类型枚举和 `document_artifacts` 已实现；根+内部 manifest 为 2 条（`VERIFIED_FACT`） |
| ParserRun → Candidate | 1:N（逻辑投影） | 原始 `candidates.json` 字段候选与 `quarantined_parameters` 是不同层；建议拆分为 CANDIDATE_RAW / QUARANTINED_PARAMETER 逻辑对象，禁止把两者数量/ID 混为一谈 | 当前均来自 JSON 文件、非独立表（`VERIFIED_FACT`） |
| ParserRun → Evidence | 1:N（逻辑），且有 0..1 EvidenceManifest | Evidence 逐条取证 +清单校验；清单存在不代表每条证据语义正确 | 当前 `evidence_manifests` + `evidence.json` 现场读取（`VERIFIED_FACT`） |
| ParserRun → ArtifactReview | 1:N（append-only，按目标 revision） | 审核记录指向 `CANDIDATE_PARAMETER` 或 `EVIDENCE`；`revision` 乐观锁；R3 写入；不得与 R4 发布混用 | 当前已实现（`VERIFIED_FACT`） |
| Candidate/Review → FormalParameter | 0..1/未来独立发布记录 | 当前无正式参数模型；FormalParameter 必须独立于 Candidate/Review 对象，包含版本和来源哈希、发布审计、独立 R4 授权 | `NOT_IMPLEMENTED` / `OWNER_DECISION_REQUIRED` |

## 5. 多文档、多版本与重新解析规则

1. **同一产品多个 PDF**：通过 `product_documents` 多条 link 表示；`PRIMARY` 文档用于默认展示/解析摘要，`SUPPORTING` 文档独立列出；`GET /products/{key}/documents` 返回全部 active link（受可见性过滤）。
2. **同一 PDF 多个版本**：同一个 `document_id` 下新增 `DocumentVersion`（新 `version_id`、新文件 SHA-256、`document_version` 标签）；旧版本和旧 ParserRun/Artifact/Review 不删除；`current_version_id` 指向当前有效版本。此时旧版本是否仍可被 Business API 读取（历史可见性）需 Owner D-13 决定，建议：前台只默认当前有效版本，历史摘要可按需只读并明确标注 `is_current=false`/状态。
3. **同一版本多次解析**：每次新建 ParserRun；建议 `current_parser_run_id` 仅在该次 Run 完整成功（含 QC 非 FAIL、Artifact 登记/校验按现有规则）后更新；失败的 Run 保留为历史/诊断，不覆盖当前成功结果；重新解析不会自动产生或覆盖正式参数。
4. **旧版本保留与 `PASS_WITH_WARNINGS`**：历史 Run 的 QC 状态和 warnings 原样保留；后续版本 PASS 不得改写旧记录；任何跨版本比较需附各自 `version_id/parser_run_id`。
5. **文档替换/撤销/失效**：建议区分 `DocumentVersion` 状态（如 `REGISTERED/VALID/SUPERSEDED/INVALIDATED/WITHDRAWN/ARCHIVED`）与 Product lifecycle；具体枚举和可见性由 Owner D-13 确认。撤销/失效不得物理删除既有 Artifact/Review/审核证据；需保留可追溯历史并阻止新解析/正式发布引用（`DESIGN_PROPOSAL`）。
6. **禁止映射**：不得将 Morrishk `PdfId` 映射成 Ds Bit `document_id`，不得把 `hasPdf=true` 推导为解析成功/有效文档，不得把 `PartNumber` 直接当 `mpn_norm` 或 `product_business_key`（Hard constraint，Handoff-01 05/08）。

## 6. 字段映射表（Morrishk ↔ Ds Bit，设计建议）

| Morrishk 字段（本地表/API） | Ds Bit 字段（内部/API） | 映射建议 | 证据等级/备注 |
|---|---|---|---|
| `id`（本地整型） | `products.product_id`（`PRD-...`） | 不直接映射；建立 `product_link_map(local_product_id, product_business_key, linked_by, linked_at, status)` 显式映射 | `DESIGN_PROPOSAL`；`id` 仅本地 |
| `PartNumber` | `product_identities.mpn_raw/mpn_norm`；v4 `mpn` | 不作为权威等价；仅可做候选比对并在映射确认时人工核对；不一致不得自动同步 | `VERIFIED_FACT` 字段 + `OWNER_DECISION_REQUIRED` D-01/D-02 |
| `PartUrl`、`Description`、`BigCat/SmallCat/Mid`、`Quantity`、`InStock`、`UnitPrice`、`PriceNew`、`IsPut`、`Lifecycle`、`RoHS`、`ImgId/Image` | 无对应字段（Ds Bit 当前 Product/PB 不管理商业字段） | 留 Morrishk 权威；不进入 Ds Bit API；若未来前台需组合，由 Morrishk BFF 合并并标明来源 | `VERIFIED_FACT` 两端结构；`DESIGN_PROPOSAL` |
| `PdfId`、`Pdf`、`hasPdf` | Document / DocumentVersion / Artifact | **禁止**直接映射；页面“文档”区域改读 Business API 文档资源；本地媒体仅保留旧入口/迁移标记 | Handoff-01 05/08 硬约束 |
| `DataAttr`、`PriceNew`、`Md5` | `product_label/description`/identity 字段 | 无自动映射；如产品描述需同步，须单独字段级决策（D-01） | `DESIGN_PROPOSAL` |
| 无 | `product_identities.brand_raw/brand_norm`；v4 `brand` | 只由 Ds Bit 读取到 Morrishk 展示；不得从 Morrishk 本地分类推导 | `VERIFIED_FACT` Admin 有品牌；`DESIGN_PROPOSAL` |
| 无 | `product_documents (product_id, document_id, relation_role)` | 只通过 Business API 读产品关联文档；Morrishk 不写 link | `VERIFIED_FACT` 表 + `DESIGN_PROPOSAL` |
| 无 | `documents.document_id/title/source_type/data_origin/current_version_id` | API 返回外部 opaque `document_id`、标题、来源类型、数据来源、当前版本摘要 | `VERIFIED_FACT` 内部字段；`DESIGN_PROPOSAL` API 白名单 |
| 无 | `document_versions.version_id/document_version/file_sha256/version_state/parse_status/qc_status/current_parser_run_id` | API 版本列表字段白名单；不暴露 `file_sha256` 给无必要调用方？建议作为完整性元数据可返回（非路径），具体见 05/D-09 | `VERIFIED_FACT` 字段；`DESIGN_PROPOSAL` |
| 无 | `parser_runs.parser_run_id/run_status/started_at/completed_at/input_version_id/qc_status/counts` | API 仅返回摘要字段；不暴露内部路径/命令/子进程错误栈 | `VERIFIED_FACT` 内部字段；`DESIGN_PROPOSAL` |
| 无 | `document_artifacts.artifact_id/artifact_type/artifact_status/mime_type/size_bytes/sha256/created_at/storage_relpath/source_origin_path` | API 只返回前 6 类白名单字段；**禁止** `storage_relpath`/`source_origin_path`/`run_dir` 等路径字段 | `VERIFIED_FACT` 字段；`DESIGN_PROPOSAL` |
| 无 | `artifact_reviews.review_id/review_target/revision/decision/reviewed_by/reviewed_at/auto_published/...` | 首期不开放；未来只读摘要另授权（D-11） | `VERIFIED_FACT` 内部模型；`DESIGN_PROPOSAL` |
| 无 | `evidence_manifests.manifest_id/manifest_sha256/evidence_count/verified_at` | 首期不开放；未来 `evidence.read` 独立决策（D-10） | `VERIFIED_FACT`；`DESIGN_PROPOSAL` |
| 无 | Formal Parameter（不存在） | 首期不开放；模型/发布主体另立工单（D-12） | `NOT_IMPLEMENTED` / `OWNER_DECISION_REQUIRED` |

## 7. 数据一致性与边界说明

- **不建立跨库外键**：Morrishk 本地产品表不新增指向 Ds Bit PostgreSQL 的外键/连接；两边通过 Business API/显式映射维护引用（禁止直连，工单 3.3）。
- **映射表归属**：建议映射关系存放在 Morrishk 侧（本地业务引用），或由 Ds Bit 输出 `product_business_key` 后由 Morrishk 保存映射；Ds Bit 不需要知道 Morrishk 本地 `id`（避免耦合）。映射的新增/解除须审计，且不得由解析流程自动写入。
- **v4 不改动**：`product_read.product_identities.product_uid/pbk1` 与 `product_documents.product_uid/document_version` 是 v4 冻结数据域；新模型不能假设 v4 有 `product_business_key`、document 表、版本表或解析状态。`pending_product_records` 仅用于 v4 数据域（与 Admin 数据桥接仍待 WO-03）。
- **内部路径保护**：模型层已有 `storage_relpath/source_origin_path/parse_result_relpath/qc_report_relpath/run_dir` 等字段；对外合同必须以白名单投影，不直接序列化内部 dataclass/Pydantic 模型（`DESIGN_PROPOSAL`）。
- **未验证项**：真实 Admin PostgreSQL 与 `product_read` 测试库的运行态关系、`product_business_key` 是否已有历史值、旧文档 ID 是否存在重复/非法值，均 `NOT_VERIFIED`；后续 WO-03 实施前须只读核查。

## 8. 参考证据索引

- `admin/migrations/0002_pdf_pipeline_artifacts.sql`、`0003_parser_run_review.sql`；`admin/src/dsbit_admin/models.py`、`service.py`、`postgres_store.py` @ `a97fda1`
- `src/icpdf/api/migrations/001_product_read_schema.sql`、`models.py`、`handlers.py`、`postgres_repository.py` @ `a97fda1`
- Parser Stage B-1 输出：`ar-20261228T065201-18149555`（22 个 artifacts 项、根 manifest 23/23、`DERIVED_PDF` 占位、16 candidates / 16 evidence / 3 quarantined）@ `55852f1` / `a97fda1` 样本
- `models/SnsiiProduct.php`、`admin/src/api/products.ts` @ `058d4c3`
- Handoff-01 `02-product-document-data-model.md`、`05-artifact-and-evidence-trace.md` @ `2cda0c6`

> 本报告未执行任何 schema 变更、数据写入或关联迁移；所有新增字段/约束均需在独立实施工单与 Owner 授权后处理。