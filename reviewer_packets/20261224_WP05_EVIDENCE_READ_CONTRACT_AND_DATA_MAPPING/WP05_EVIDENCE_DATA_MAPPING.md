# WP05 现有数据到 evidence.read API 字段映射

> 工单：`WO-WP-05-EVIDENCE-READ-CONTRACT-AND-DATA-MAPPING` v1
> 状态：`PROPOSED_NOT_APPROVED`
> 调查基线：`96ec641547880910ec3989c3f797d666291e0067`
> 目的：逐项说明 `WP05_EVIDENCE_READ_CONTRACT_DRAFT.md` 第 4 节字段在当前代码/schema/存储中的来源、可信度与缺口；不预设必须新增数据表。

## 0. 可信度图例

| 等级 | 含义 |
|---|---|
| `DIRECT` | 现有字段语义与 API 字段直接对应，可作为权威来源（仍需授权/租户校验） |
| `CONDITIONAL` | 只能通过已有的权威关联/校验有条件推导；无法唯一确认时必须返回 `null` 或 fail closed |
| `NOT_AVAILABLE` | 当前模型/存储没有对应字段或数据，API 必须返回 `null`；不得伪造或从不可靠字段推导 |
| `DO_NOT_USE` | 字段存在但语义不同、可能敏感或属于其他体系；禁止用于本 API 字段 |
| `UNKNOWN` | 当前可访问材料无法确认 |

## 1. API 字段逐项映射总表

| API 字段 | 契约类型 | 当前可用状态 | 候选/条件来源 | 可信度 | 不得使用/推导的来源 | 依据 |
|---|---|---|---|---|---|---|
| `evidence_id` | string（必返） | `NOT_AVAILABLE`（运行时无权威证据记录） | 模型字段 `domain.Evidence.evidence_id` 仅为设计；规范称 one-run 唯一、无生产生成器 | `NOT_AVAILABLE`（模型层为 `DIRECT` 但无持久化数据） | `BoundaryCandidate.evidence_id`（整数候选序号）；`evidence_index`（数组序号）；`source_instance_id`（逻辑边界实例 ID，可空）；`candidate_id`；`parameter_id`；不得用数组下标临时拼接 | `src/icpdf/domain/evidence.py:30`、`docs/DATA_CONTRACT.md:75-84`、`logical_candidates.py:108-110`、`logical_boundary.py:96-109` |
| `evidence_type` | string \| null | `NOT_AVAILABLE`（无持久化 evidence 记录） | 模型枚举 `Evidence.evidence_type`（`cell_text`/`table_row`/`paragraph`/`page_image`/`manual`），仅模型/单测 | `NOT_AVAILABLE`（模型层为 `DIRECT`，无运行时映射） | 逻辑边界 `kind`（`printed_rule`/`structural` 等）；分类 `EvidenceSource`；`IdentityEvidence.kind`；不得跨类型体系自动转换 | `src/icpdf/domain/evidence.py:12-17,39`、`logical_boundary.py:37-39,134-239`、`classification/models.py:141`、`domain/product.py:31` |
| `source` | string \| null | `NOT_AVAILABLE` | 无 | `NOT_AVAILABLE` | `Document.source_uri`（可能是内部路径/URI）；`IdentityEvidence.kind`（身份观察类型，不是来源）；分类 `EvidenceSource`；文件路径/对象 key；`evidence_ref` 合成占位 | `src/icpdf/domain/document.py:37`、`domain/product.py:31`、`classification/models.py:141` |
| `document_id` | string \| null | `NOT_AVAILABLE` 直接字段；`CONDITIONAL` 通过文档身份解析 | `Evidence.document_sha256` ↔ `Document.sha256`；`Document.document_id` 默认 `doc-{sha[:12]}`；需先由 run 的 `document.json`/manifest 建立唯一映射并核对完整 SHA-256；入口 A 在确认关联后回显请求 `document_id` | `CONDITIONAL`（需权威文档映射；否则 `null`/fail closed） | 仅凭 `sha[:12]` 推导 `document_id` 不充分（48 bit 前缀碰撞风险）；`Document.filename`；`product_documents.document_id` 可能与解析器 `document_id` 不同；`run_id`；`table_context_id` 前缀不得当作权威映射 | `src/icpdf/domain/evidence.py:31`、`domain/document.py:33-35`、`pdf_loader.py:58-61`、`docs/DECISIONS.md:17-20`、`tests/wp04_product_read_fixtures.py:15-22` |
| `document_version` | string \| null | `NOT_AVAILABLE` 于证据模型；`CONDITIONAL` 从文档关联读取 | `product_read.product_documents.document_version`（nullable）仅在 `document_id` 唯一、权威匹配时读取；`null` 表示无可靠版本依据 | `CONDITIONAL`（无行/为空 -> `null`；冲突 -> fail closed） | `Evidence` 无版本字段；`Document` 无版本字段；`run_id` 时间戳/`parser_version` 不是文档版本；`normalizer_version` 不是文档版本；不得从文件名猜测 | `001_product_read_schema.sql:25-34`、`domain/document.py:33-42`、`domain/evidence.py:30-39`、`postgres_repository.py:27-54` |
| `product_uid` | string \| null | `NOT_AVAILABLE` 于证据模型；`CONDITIONAL` 从正式产品-文档关联读取 | `product_read.product_documents.product_uid` → `product_identities.product_uid`，仅当文档唯一关联正式记录；待确认记录无 `product_uid`，只能返回 `null`；同文档同时出现正式与待确认或关联多个产品 -> fail closed | `CONDITIONAL`（唯一正式关联时 `DIRECT`，否则 `null`/fail closed） | 解析器 `Product.product_id`（`prod-{document_id}`，单文档实例，不是 `product_uid`）；`pbk1`（不是 `product_uid`）；`pending_product_records.pending_id`；`evidence_ref` JSON；不得从未确认/冲突记录推导 | `src/icpdf/api/repository.py:10-19`、`pipeline.py:151-158`、`001_product_read_schema.sql:7-34,41-63`、`postgres_repository.py:27-54` |
| `evidence_status` | string \| null | `NOT_AVAILABLE` | 无证据生命周期状态字段 | `NOT_AVAILABLE` | `Parameter.verification_status`（参数级）；逻辑边界 `projection_status`/`identity_state`（身份投影状态）；`Product`/`product_read` 的 `brand_status`/`mpn_status`（产品身份状态）；分类 `review_status`；不得由参数状态/投影状态/产品状态下推 | `domain/parameter.py:22-38`、`logical_evidence.py:1036-1046`、`logical_decision.py:684-714`、`classification/models.py:433`、`001_product_read_schema.sql:13-14,48-49` |
| `created_at` | string \| null | `NOT_AVAILABLE` | 无证据创建时间字段 | `NOT_AVAILABLE` | `Document.created_at`（文档对象创建时间，不等于证据创建时间）；`product_documents.created_at`（关联记录创建时间）；`run_id` 字符串时间（运行时间，不是结构化证据字段）；文件系统 mtime（不可信）；`identity_created_at`（身份记录时间） | `domain/document.py:42`、`001_product_read_schema.sql:15,32,60`、`run_store.py:24-25`、`domain/evidence.py:30-39` |
| `content_reference` | string \| null | `NOT_AVAILABLE`；首版必须 `null` | 无安全受控逻辑引用 | `NOT_AVAILABLE` | `Evidence.screenshot_reference`（模型字段但无生产生成器；历史决策排除 Phase 2）；`Document.source_uri`（内部路径风险）；`source.pdf` / `pages/page-XXXX.png` 文件路径；manifest artifact 名称；对象存储 key/URL；`document_sha256`+`page_number`+`bbox` 直接拼接（属定位/正文边界，未经批准） | `domain/evidence.py:38,44-45`、`P0_2_OWNER_FINAL_DECISION_GUIDE.md:161-185`、`D-C_OWNER_IDENTITY_DECISION.md:181-196`、`pipeline.py:102,124-126,163-188` |

## 2. 逐字段来源详解

### 2.1 `evidence_id`

- **模型层**：`Evidence.evidence_id: NonEmptyStr`（`src/icpdf/domain/evidence.py:30`）。`DATA_CONTRACT.md:73-84` 规定 Evidence 的唯一性范围是 **one run**，且“IDs are opaque strings. Formatting is a parser concern, not a semantic guarantee.”
- **生产层**：全仓无 `Evidence(` 的生产构造；`tests/unit/test_domain_contract.py:174-194` 是唯一构造测试。`tools/validate_evidence.py` 不解析 `evidence_id`/`evidence_ids`。
- **易混淆对象**：
  - `BoundaryCandidate.evidence_id: int` 是逻辑候选序号（`logical_candidates.py:108-110`、`logical_decision.py:79`），只在单表候选集合内有意义。
  - `evidence_index` 是 `boundary_decisions.json` 数组索引（`logical_evidence.py:1036-1046`），随数组重排变化。
  - `source_instance_id` 由 `SourceInstanceRegistry` 绑定，可为 `None`（`logical_boundary.py:96-109`、`logical_assembly.py:923-1027`）。
  - `candidate_id` 是 `{document_id}:{cell_id}`（`candidate_registry.py:71`），属于候选对象，不是证据对象。
- **结论**：`NOT_AVAILABLE`。契约要求 `evidence_id` 必须稳定定位单条记录；当前没有任何运行时记录满足该要求。WP-06 前必须确定权威证据标识方案（跨 run/文档/租户的作用域与生成规则），不得用现有数组下标或逻辑边界 ID 冒充。

### 2.2 `evidence_type`

- **模型层**：`EvidenceType` 枚举为 `cell_text`、`table_row`、`paragraph`、`page_image`、`manual`（`domain/evidence.py:12-17`）；`Evidence.evidence_type` 默认 `cell_text`（`:39`）。
- **其他“类型”体系**：
  - 逻辑边界 evidence `kind`：`printed_rule`、`subrule_promoted`、`subrule_partial`、`header_canopy`、`label_aligned`、`structural`、`table_bbox`、`region_extent`（`logical_boundary.py:134-239`）。这是表格边界判定类型，不是产品证据类型。
  - `IdentityEvidence.kind: NonEmptyStr`（`domain/product.py:31`）是自由字符串，无枚举。
  - 分类 `EvidenceSource`（`classification/models.py:141`）是文档分类规则来源。
- **结论**：`NOT_AVAILABLE` 于当前运行时数据。不得把逻辑边界 `kind` 或 `IdentityEvidence.kind` 直接映射为 `evidence_type`；如未来证据记录物化，使用 `EvidenceType` 必须有 Owner 批准的映射与持久化来源。

### 2.3 `source`

- **模型层**：`Evidence` 无 `source` 字段。
- **不可用候选**：
  - `Document.source_uri: str | None`（`domain/document.py:37`）可选且 `load_pdf` 未赋值；即使有值也可能是内部路径/URI，不能作为对外 `source`。
  - `IdentityEvidence.kind` 表示身份观察类型（如 title），不是来源分类。
  - `classification` 的 `EvidenceSource` / `rule_id` 属于文档分类证明。
  - `pending_product_records.evidence_ref` 是合成占位，无结构。
- **结论**：`NOT_AVAILABLE`，返回 `null`；不得用文件名、路径、存储位置或产品状态替代。

### 2.4 `document_id`

- **直接事实**：`Evidence` 无 `document_id`，只有 `document_sha256`（`domain/evidence.py:31`）；`Document` 有 `document_id` 与 `sha256`（`domain/document.py:33-35`）；`load_pdf` 默认 `document_id = f"doc-{sha[:12]}"`（`pdf_loader.py:58-61`）。
- **条件映射链**：
  1. 通过 run 的 `document.json`/manifest（`pipeline.py:104,163-188`）取得 `Document.document_id` 与完整 `sha256`；
  2. 校验 `sha256` 与证据记录 `document_sha256` 完全一致（64 位 hex 全量比较，不仅前 12 位）；
  3. 若存在唯一匹配的文档记录，则可返回该 `document_id`；若同一 `document_sha256` 对应多个不同 `document_id`，或 `product_documents` 的 `document_id` 与解析器映射存在冲突，fail closed。
- **禁止**：仅凭 `sha[:12]` 生成 `document_id`（前缀碰撞风险）；读取 `Document.filename`（非身份，D03 明确否定）；把 `table_context_id` 中 `document_id|...` 前缀当权威源；把 `product_read` 合成夹具的 `doc-wp04-...` 当作必然与 parser `doc-{sha[:12]}` 相等。
- **结论**：`CONDITIONAL`；没有可证实的统一映射时返回 `null`/fail closed。入口 A 的 `document_id` 是查询键，只有在关联明确时才能在 item 中回显；关联不一致必须 fail closed。

### 2.5 `document_version`

- **现有字段**：`product_read.product_documents.document_version text NULL`（`001_product_read_schema.sql:29-30`）；`Document` 无版本；`Evidence` 无版本。
- **条件映射**：仅当 `document_id` 已由权威文档身份解析且 `product_documents` 中存在唯一记录时读取该列；列为 `NULL` 时 API 返回 `null`；若存在冲突版本（多来源/多记录不同值），fail closed。
- **禁止**：从 `normalizer_version`、`parser_version`、`run_id`、文件名或 `document_id` 猜测版本；不得因字段存在而强制返回非空值（契约允许 `null`）。
- **结论**：`CONDITIONAL`，可信度取决于 document 关联是否权威；当前没有证据记录直接绑定版本。

### 2.6 `product_uid`

- **正式来源**：`product_read.product_documents.product_uid` 外键到 `product_identities.product_uid`（`001_product_read_schema.sql:7-34`）。
- **条件映射**：
  1. 先解析 `document_id`；
  2. 在 `product_documents` 中按 `document_id` 查唯一记录 → `product_uid`；
  3. 若只有 `pending_product_records` 记录（无 `product_uid`）→ `null`；
  4. 若同一 `document_id` 同时命中 `product_documents` 与 `pending_product_records`，或一个证据关联多个产品/多个正式记录 → fail closed（与 product.read 的跨表歧义处理方向一致，见 `repository.py:39-49`、`postgres_repository.py:121-129`）。
- **禁止**：`Product.product_id`（`prod-{document_id}`，单文档实例）不是 `product_uid`；`product.read` 的 `uid`/`pbk1` 只在正式且双 CONFIRMED 时存在；`pending_id` 不是 `product_uid`；不得跨租户共享同一 `pbk` 的 UID。
- **结论**：`CONDITIONAL`；在唯一正式文档关联下可 `DIRECT` 取 `product_uid`，否则 `null` 或 fail closed。

### 2.7 `evidence_status`

- **没有证据级状态**：`domain.Evidence` 无 `status` 字段；`IdentityEvidence` 无状态；逻辑边界 evidence 的 `projection_status`/`identity_state` 是边界证据身份投影状态，不是生命周期；`Parameter.verification_status` 是参数级（`verified/audited/unverified/unresolved/quarantined/rejected`）；`product_read` 的 `brand_status`/`mpn_status` 是产品身份状态；分类 `review_status` 是文档分类审核状态。
- **禁止下推**：不得用参数 `verification_status` 推断证据状态，也不得用产品 CONFIRMED 推断证据有效；一个参数可引用多条 evidence，参数状态不等于每条证据状态。
- **结论**：`NOT_AVAILABLE`。未来必须由 Owner 批准权威证据生命周期状态体系后才能映射；WP-05 不定义新枚举。

### 2.8 `created_at`

- **可用时间字段及误用风险**：
  - `Document.created_at`（`domain/document.py:42`）是文档对象创建时间（`load_pdf` 用 `datetime.now(timezone.utc)` 生成，`pdf_loader.py:67`），不是证据记录创建时间。
  - `product_read.product_documents.created_at` 是产品-文档关联记录创建时间（schema:32），不是证据时间。
  - `product_identities.identity_created_at` 是产品身份创建时间（schema:15）。
  - `pending_product_records.created_at`/`updated_at` 是待确认记录时间（schema:60-61）。
  - `run_id` 内含 UTC 时间戳（`run_store.py:24-25`），是执行身份字符串的一部分，不是证据级时间字段。
  - 文件系统 mtime 可被修改，不可信。
- **结论**：`NOT_AVAILABLE`，返回 `null`；不得用上述任一字段冒充证据创建时间。

### 2.9 `content_reference`

- **模型字段**：`Evidence.screenshot_reference: str | None`（`domain/evidence.py:38,44-45`）存在非空校验，但无生产生成器/读取器；`P0_2_OWNER_FINAL_DECISION_GUIDE.md:170` 将截图通道列为“排除（Phase 2）”；`D-C_OWNER_IDENTITY_DECISION.md:181-196` 首期禁止原始 evidence/截图暴露。
- **内部存储引用**：`RunStore` 产物名、`pages/page-XXXX.png`、`source.pdf` 路径、manifest artifact 名称都是内部文件布局，不是受控 API 引用；`Document.source_uri` 可为内部路径；`table_context_id`/`evidence_index` 是内部定位。
- **结论**：`NOT_AVAILABLE`；Level A 首版 `content_reference` 必须为 `null`。未来若启用，只允许不透明、服务端可重新鉴权的逻辑令牌，不得含路径/key/URL/凭据。

## 3. 现有对象到 API 的映射判断

| 现有对象 | 可否映射为 evidence.read 记录 | 可安全复用部分 | 不可映射/禁止复用部分 | 结论 |
|---|---|---|---|---|
| `domain.Evidence` | 仅概念模型，运行时无记录 | `evidence_id`/`evidence_type`/`document_sha256` 作为未来记录字段基础；`document_sha256` 可关联文档 | `raw_text`、`bbox`、`screenshot_reference` 属正文/敏感定位，不进入 Level A；其余 API 字段模型中没有 | 模型可作字段语义参考，不能单独支撑 API |
| `Product.identity_evidence` / `IdentityEvidence` | 否 | 仅在需要产品身份说明时作为 Product 内部数据 | 无 `evidence_id`、无状态、无时间、无来源；`kind` 不是 `evidence_type`；不可当作独立 evidence 实体 | 不得映射为 evidence.read 顶层记录 |
| `Parameter.evidence_ids` | 否（只有引用，无记录） | 可说明参数到证据的引用关系（内部） | 参数 `verification_status` 不是证据状态；字符串 ID 无解析目标；不能反向构造证据 | 只作为引用线索，不能作为 API 数据源 |
| 逻辑边界 evidence union / `boundary_decisions.json` | 否 | 可复用 `document_id`/`table_context_id` 作为内部定位线索（不对外） | `kind` 是边界判定类型；`evidence_index` 是数组序号；`source_instance_id` 可空；摘要无文档 SHA/产品/状态/时间/版本 | 独立体系，不映射为 `domain.Evidence` 或 API 字段 |
| 分类 `EvidenceBundle` / `PageEvidence` | 否 | 无 | 仅文档分类规则命中/否决，不是产品证据；`EvidenceSource` 与 `evidence_type` 无关 | 不纳入 evidence.read |
| `product_read.product_documents` | 仅文档-产品/版本关联来源 | 条件提供 `document_id`、`document_version`、`product_uid` | 无 evidence 记录、无 `evidence_id`、无状态/时间；当前无租户列 | 可复用为关联解析来源，但不是证据存储 |
| `product_read.pending_product_records.evidence_ref` | 否 | 无 | nullable jsonb 无结构/无约束/无生产读写；仅合成夹具 `{"synthetic":true,...}`；`product.read` 明确不输出 | `DO_NOT_USE`；不得用于 evidence.read |
| `RunStore` 文件 | 否（文件级归档） | 保留原始 PDF/解析产物哈希作为溯源；`document_sha256` 可作为文档身份线索 | 无逐证据记录、无索引、无租户 ACL、无内容引用 API；页 PNG/source.pdf 未进入 manifest artifacts；路径不能对外 | 可作为未来只读物化的输入源，但不能直接作为 API 查询层；需要单独授权设计 |

## 4. 复用判断（A03）

- **可复用（无需预设新表）**：
  - `Document.sha256` 与 `document.json`/`run_manifest.json` 作为文档内容身份与解析溯源；
  - `product_read.product_documents` 作为文档→正式产品/版本的可选关联来源（仅在唯一、无冲突、已授权时）；
  - `domain.Evidence` 的字段语义作为未来证据记录的最小概念约束（其中 Level A 仅取安全子集）；
  - `RunStore` 的不可变 run 约定与 SHA-256 artifact 记录作为溯源基础。
- **不可复用**：
  - `pending_product_records.evidence_ref`（无定义、无生产读写、仅合成占位）；
  - 逻辑边界 `boundary_decisions.json` 摘要作为证据存储（体系不同、字段不足、仅摘要）；
  - 分类 evidence 作为产品证据；
  - 解析器 `Product.product_id` 作为 `product_uid`；
  - `Parameter.verification_status` / 逻辑边界 `projection_status` 作为 `evidence_status`；
  - `Document.source_uri`/文件路径/`screenshot_reference` 作为对外引用。
- **结论**：`[PROPOSAL]` 现有模型**不足以直接支撑** `evidence.read` Level A；需要 WP-06 在 Owner 决策后确定“权威证据来源/只读索引或派生读模型”。WP-05 **不预设必须新增数据表**，也不声称已证明无需扩展；在权威 evidence 实体/标识/状态/租户绑定明确前，不应实施 API。若后续选择复用现有表，必须先证明字段/关联/隔离/完整性满足本映射；否则再评估扩展方案并单独授权。

## 5. 映射执行守卫（避免无依据推导）

在 WP-06 实现前，所有字段映射必须遵守：

1. 只有 `DIRECT` 或经过权威关联验证的 `CONDITIONAL` 字段可返回非空值；其余返回 `null`（字段保留）。
2. 任何 `DO_NOT_USE` 字段不得出现在响应中，也不得用于推导 API 字段。
3. 多来源冲突、多条记录、多个产品、多个版本、无法确认租户/文档关联 -> fail closed（`409` 或不可见 `403`），不得取第一条或随机值。
4. 不把 `raw_text`、`bbox`、页图像、截图、文件路径、对象 key、Token、`evidence_ref` JSON 暴露到 Level A。
5. 任何新增映射（例如未来把 `EvidenceType` 或新状态体系接入 `evidence_type`/`evidence_status`）需单独 Owner 批准，并更新本映射表与测试向量。

## 6. 验收对应

- A03 复用判断：第 3、4 节说明哪些现有对象可复用、哪些禁止复用，并明确不预设新增表；结论是当前无证据存储，WP-06 需先决定权威来源/读模型。
- A08 证据可追溯：第 1–3 节每个字段均给出代码/schema/文档位置与可信度；无法定位的标 `NOT_AVAILABLE`/`UNKNOWN`；没有无依据推导。