# WP05-01 现有数据模型调查清单

> 工单：`WO-WP-05-EVIDENCE-READ-CONTRACT-AND-DATA-MAPPING` v1
> 状态：`PROPOSED_NOT_APPROVED`（本文件是调查结论，不是 Owner 已批准的 API 契约）
> 上游应用提交：`96ec641547880910ec3989c3f797d666291e0067`
> WP-03 基线：`27e7227ac61a5beb0c6adf73d9284690f4235766`
> 调查方式：从固定提交创建的 detached worktree `C:\Users\Administrator\AppData\Local\Temp\wp05-inspect-96ec641` 只读检查源码、schema、迁移脚本和文档；未连接数据库、未读取真实证据文件正文、未使用真实用户数据或生产凭据。

## 0. 结论等级说明

| 标记 | 含义 |
|---|---|
| `[CODE]` | 已由固定提交中的源码、schema 或迁移脚本证实 |
| `[DOC]` | 仅由文档、设计说明或历史决策记录描述，尚未由当前代码证明已实现 |
| `[UNKNOWN]` | 当前可访问材料无法证实，或当前模型/存储中不存在该能力 |
| `[NOT_AVAILABLE]` | 现有模型或存储没有对应字段/对象，不能伪造或从不可靠字段推导 |
| `[PROPOSAL]` | 本工单提出的候选设计或建议，未获 Owner 批准 |

## 1. 调查摘要

1. `[CODE]` 仓库中不存在统一的、可供 API 查询的 evidence 实体。至少存在五套彼此独立或部分重叠的“evidence”概念：`domain.evidence.Evidence`、`Product.identity_evidence`（`IdentityEvidence`）、`Parameter.evidence_ids` 引用、`parser.logical_boundary` 的逻辑边界 evidence、`classification.evidence.EvidenceBundle/Collector`。
2. `[CODE]` `domain.evidence.Evidence` 是 PDF 指针级证据模型，但生产代码没有实例化或持久化它；全仓仅在 `tests/unit/test_domain_contract.py` 中出现构造用例。当前 `pipeline.py` 不写出 `evidence.json` 或任何 `Evidence` 记录集合。
3. `[CODE]` PostgreSQL schema `product_read` 只有 `product_identities`、`product_documents`、`pending_product_records` 三张表，没有 evidence 表、证据索引或证据外键。`pending_product_records.evidence_ref` 是 nullable `jsonb`，没有生产代码写入或读取，只有合成测试夹具持有 `{"synthetic": true, ...}` 这类占位对象。
4. `[CODE]` `Evidence.evidence_id` 的唯一范围按 `docs/DATA_CONTRACT.md` 是 **one run**；模型字段只是 `NonEmptyStr`，仓库没有生产生成器，也没有跨 run 的稳定命名空间。`BoundaryCandidate.evidence_id` 是整数候选序号，`source_instance_id` 是逻辑边界身份，二者都不能直接当作 `domain.Evidence.evidence_id`。
5. `[CODE]` `Document` 身份由 `sha256` 锚定，`document_id` 默认是 `doc-{sha[:12]}`（SHA-256 前 12 个十六进制字符）；`Document.created_at` 是带时区的创建时间。`Product.product_id` 是单文档内的产品实例 ID，不是 `product_read.product_identities.product_uid`。
6. `[CODE]` 当前模型没有 evidence 级的 `source`、`evidence_status`、`created_at`、`document_id`、`document_version`、`product_uid`、`content_reference` 或全局唯一约束；`Parameter.verification_status` 是参数状态，不是证据状态。
7. `[UNKNOWN]` 证据与 `product_read` 正式身份之间的权威关联、租户归属、证据生命周期状态、读取授权边界均未在当前代码/schema 中建立。跨租户隔离无法从现有 `VerifiedCaller`（只有 `client_id` 与 `scopes`）或现有表结构直接落实。

## 2. “evidence”相关对象总览

| 概念 | 代码位置 | 身份/定位 | 当前持久化 | 与 API evidence.read 的关系 |
|---|---|---|---|---|
| `domain.evidence.Evidence` | `src/icpdf/domain/evidence.py:12-51` | `evidence_id`（one run）；`document_sha256` + `page_number` + `bbox` + `raw_text` | `[CODE]` 生产代码未实例化、未写入 run artifacts；仅域单测使用 | 候选元数据模型，但没有持久化记录和查询层 |
| `Product.identity_evidence` / `IdentityEvidence` | `src/icpdf/domain/product.py:26-64` | 嵌套列表，无独立 ID | `[CODE]` 随 `product.json` 序列化；`pipeline.py` 构造 `Product` 时未填充 `identity_evidence` | 产品身份观察，不是独立 evidence 实体；无 `evidence_id`/状态/时间 |
| `Parameter.evidence_ids` / `FormalParameterSet` | `src/icpdf/domain/parameter.py:41-105` | 字符串引用列表；`parameter_id`；`FormalParameterSet` 含 `document_id`/`product_id` | `[CODE]` 生产代码未构造 `Parameter`/`FormalParameterSet` | 仅引用 evidence ID，不能反向解析出证据；审计层尚未实现 |
| 逻辑边界 evidence union | `src/icpdf/parser/logical_boundary.py:96-239`、`src/icpdf/parser/logical_evidence.py:1036-1077,1296-1326` | `table_context_id` + `evidence_index`；`source_instance_id`（可空） | `[CODE]` 仅摘要写入 `boundary_decisions.json` | 表格边界判定证据，不是 `domain.Evidence`，没有 `document_sha256`/`status`/`product_uid` |
| 文档分类 evidence | `src/icpdf/classification/evidence.py:43-61,94-122`、`src/icpdf/classification/models.py:407-414` | `source_sha256`、规则命中/否决/probe、`page_evidence` | `[CODE]` 分类器输出契约 | 文档分类证明，不是产品/参数证据存储 |
| `product_read.pending_product_records.evidence_ref` | `src/icpdf/api/migrations/001_product_read_schema.sql:41-63` | 无独立 ID；nullable `jsonb` | `[CODE]` 无生产读写代码；仅 `tests/wp04_product_read_fixtures.py:93,111,147` 等合成夹具 | 未定义结构的内部占位字段；`product.read` 明确排除，不应作为 evidence.read 存储 |

## 3. `domain.evidence.Evidence` 模型细节

来源：`src/icpdf/domain/evidence.py:12-51`；规范说明：`docs/DATA_CONTRACT.md:159-190`。

| 字段 | 类型/约束 | 说明 | 证据等级 |
|---|---|---|---|
| `evidence_id` | `NonEmptyStr` | 证据唯一标识；`DATA_CONTRACT.md:75-84` 规定唯一范围为 **one run**，格式由 parser 决定，不是语义保证 | `[CODE]` + `[DOC]` |
| `document_sha256` | `Sha256Hex`（小写 64 位 hex） | 绑定源 PDF 内容身份；不是文件名，也不是 `document_id` | `[CODE]` |
| `page_number` | `int >= 1` | 1-based 页码 | `[CODE]` |
| `table_id` | `NonEmptyStr \| None` | `cell_text` / `table_row` 必须非空；表身份在文档内 | `[CODE]` |
| `row_id` | `NonEmptyStr \| None` | 同上；行身份在表内 | `[CODE]` |
| `cell_id` | `NonEmptyStr \| None` | 同上；单元格身份在表内 | `[CODE]` |
| `bbox` | `BBox`（`x0, y0, x1, y1`，有序） | PDF page 空间区域；可重新渲染定位 | `[CODE]` |
| `raw_text` | `NonEmptyStr` | 证据原文；`finish_non_empty` 拒绝空白串 | `[CODE]` |
| `screenshot_reference` | `str \| None` | 非空校验；当前无生产生成器；历史 Owner 决策将截图通道列为 Phase 2 排除项 | `[CODE]` + `[DOC]` |
| `evidence_type` | `EvidenceType`，默认 `cell_text` | 枚举：`cell_text`、`table_row`、`paragraph`、`page_image`、`manual` | `[CODE]` |

模型级约束：`model_config = ConfigDict(extra="forbid", frozen=True)`；`cell_text` 与 `table_row` 要求 `table_id`、`row_id`、`cell_id` 同时存在（`src/icpdf/domain/evidence.py:28-50`）；`DATA_CONTRACT.md:161-171` 规定 `paragraph`/`page_image`/`manual` 可无表/行/单元格 ID，并规定 reviewer 应能从 `(document_sha256, page_number, bbox)` 重新渲染同一页区域。

**已证实的事实**：当前只有模型与单元测试，没有生产证据记录文件；`tools/validate_evidence.py` 校验的是 `tables.json`、`candidates.json` 等候选链和表格/页框一致性，没有读取或构造 `domain.Evidence`，也没有解析 `Parameter.evidence_ids`（对 `evidence_id|evidence_ids|Evidence(` 的搜索无命中）。

## 4. 标识符与生成方式

| 标识符 | 生成位置/规则 | 唯一范围 | 证据等级与风险 |
|---|---|---|---|
| `Document.document_id` | `src/icpdf/parser/pdf_loader.py:58-59`：`document_id or f"doc-{sha[:12]}"` | 文档内/调用方传入；数据库 `product_documents.document_id` 是主键 | `[CODE]` 仅截取 SHA-256 前 48 bit，不是密码学完整身份；不同 PDF 存在前缀碰撞可能，不能单独作为内容身份 |
| `Document.sha256` | `src/icpdf/parser/pdf_loader.py:33-38,47,61` | 一个 PDF 内容 | `[CODE]` 权威内容身份锚；D03 规定文档身份是 SHA-256 而非文件名（`docs/DECISIONS.md:17-20`） |
| `run_id` | `src/icpdf/storage/run_store.py:21-30`：UTC 时间戳 + 随机 6 位十六进制；目录已存在则拒绝覆盖 | 每次 run | `[CODE]` 旧 run 不覆盖；时间信息只编码在字符串中，不是结构化 `created_at` |
| `Table.table_id` | `src/icpdf/parser/table_rebuilder.py:16-17`：`p{page_number:03d}-t{table_index:02d}` | 单文档内（`Table.document_id` 另行保存） | `[CODE]` 不含 `document_id`，跨文档可重复 |
| `row_id` / `cell_id` | `src/icpdf/parser/table_rebuilder.py:21,31`：`{table_id}-r{row:02d}` / `{row_id}-c{column:02d}` | 单表内 | `[CODE]` 表级作用域 |
| `candidate_id` | `src/icpdf/parser/candidate_registry.py:71`：`{document_id}:{cell.cell_id}` | 单 run（`CandidateSet` 校验唯一且同一 document） | `[CODE]` 依赖 `document_id`；不是 evidence_id |
| `Evidence.evidence_id` | 无生产生成器；`src/icpdf/domain/evidence.py:30` 仅是 `NonEmptyStr` | `DATA_CONTRACT.md:83`：one run | `[CODE]` 仅模型；`[DOC]` 规范；`[NOT_AVAILABLE]` 运行时 |
| `BoundaryCandidate.evidence_id` | `src/icpdf/parser/logical_candidates.py:108-110` 等：整数候选序号 | 单表候选集合 | `[CODE]` 是候选索引，不是证据 ID，不可混用 |
| `source_instance_id` | `src/icpdf/parser/logical_assembly.py:923-1027`、`logical_boundary.py:96-105`；由 `SourceInstanceRegistry` 绑定，可为 `None` | 逻辑边界证据实例作用域 | `[CODE]` 属于逻辑边界体系，不是 `domain.Evidence.evidence_id` |
| `Product.product_id` | `src/icpdf/parser/pipeline.py:151-158`：`prod-{document.document_id}` | 单文档内产品实例 | `[CODE]` 不是 `product_read.product_identities.product_uid`（`src/icpdf/api/repository.py:10-19` 明确警告不得混用） |
| `product_read.product_identities.product_uid` | `src/icpdf/api/migrations/001_product_read_schema.sql:7-21` 主键 | 正式身份表内 | `[CODE]` 与 parser `Product` 没有直接外键/映射代码 |
| `product_read.product_documents.document_id` | 同上 schema:25-34，主键 | 正式产品-文档关联表 | `[CODE]` 只关联 `product_uid` 与 `document_version`；无 evidence 外键 |

## 5. 与 document、product、identity、parameter 的关联关系

| 起点 | 目标 | 字段/机制 | 证据等级 | 缺口 |
|---|---|---|---|---|
| `domain.Evidence` | `Document` | 仅 `document_sha256` ↔ `Document.sha256` | `[CODE]` | 证据没有 `document_id`；必须通过 run 的 `document.json`/manifest 才能关联；无外键 |
| `domain.Evidence` | `product_read` 产品身份 | 无直接字段 | `[CODE]` `[NOT_AVAILABLE]` | 只能先关联 document，再查 `product_documents`；`pending_product_records.evidence_ref` 未定义且非权威 |
| `Product` | `IdentityEvidence` | `Product.identity_evidence: list[IdentityEvidence]`（嵌套） | `[CODE]` | `IdentityEvidence` 无 `evidence_id`、无类型枚举、无状态/时间/来源；不是可独立查询实体 |
| `Product` | `Document` | `Product.document_id`、`Product.product_id=prod-{document.document_id}` | `[CODE]` | 仅单文档解析上下文；无跨文档身份归一 |
| `Parameter` | evidence | `Parameter.evidence_ids: list[str]`；formal 状态必须非空 | `[CODE]` `[DOC]` | 字符串引用，无解析器/外键；生产未构造；审计层为占位（`src/icpdf/audit/__init__.py:1-6`） |
| `FormalParameterSet` | document/product | `document_id`、`product_id`、`parameters` | `[CODE]` | 仅正式容器校验；生产未构造 |
| 逻辑边界 evidence | document/table | `table_context_id = f"{document_id}|p{page_number:03d}-t{table_index:02d}"`（`logical_evidence.py:1242-1244`）；artifact 顶层 `document_id` | `[CODE]` | 使用 `document_id` 而非 `document_sha256`；不绑定 `product_uid`；仅摘要持久化 |
| 分类 evidence | document | `EvidenceBundle.source_sha256`、规则命中页码/文本（`classification/evidence.py:44-53`） | `[CODE]` | 与产品证据无关，不能用于 evidence.read |

## 6. 多条、重复、失效、孤立与生命周期

| 问题 | 当前证实情况 | 依据 |
|---|---|---|
| 同一 document 多条 evidence | `[CODE]`/`[DOC]` 模型与 `Parameter.evidence_ids` 设计允许多条；`Entry A` 必须按集合返回而不是假设唯一 | `src/icpdf/domain/parameter.py:65`、`docs/DATA_CONTRACT.md:187` |
| 同一 product 多条 evidence | `[CODE]` 无产品级 evidence 表；`Product.identity_evidence` 是列表，但为空初始化；逻辑边界证据按表生成多条 | `src/icpdf/domain/product.py:54`、`src/icpdf/parser/pipeline.py:151-158` |
| 重复/冲突 `evidence_id` | `[CODE]` 数据库无唯一约束（无 evidence 表）；`[DOC]` 要求每个 `evidence_id` 恰好解析一次（`DATA_CONTRACT.md:187`）；`[UNKNOWN]` 运行时无校验器 | `src/icpdf/api/migrations/001_product_read_schema.sql`、`src/icpdf/audit/__init__.py` |
| 孤立 evidence / 悬空引用 | `[CODE]` `Parameter.evidence_ids` 只是字符串列表，没有解析检查；`[DOC]` 未来 Audit 层应检查；当前 audit 为 placeholder | `src/icpdf/domain/parameter.py:65-80`、`docs/DATA_CONTRACT.md:173-190` |
| 失效 / 替换 / 待审核状态 | `[NOT_AVAILABLE]` 证据模型无状态字段；`Parameter.verification_status`（`verified/audited/unverified/unresolved/quarantined/rejected`）是参数级状态，不能下推为证据状态；逻辑边界 `projection_status` 是身份投影状态，也不是生命周期状态 | `src/icpdf/domain/parameter.py:22-38`、`logical_evidence.py:1036-1046` |
| 证据版本/文档版本 | `[NOT_AVAILABLE]` `Evidence` 无 `document_version`；`Document` 无版本字段；只有 `product_read.product_documents.document_version` nullable | `src/icpdf/domain/evidence.py`、`src/icpdf/domain/document.py:33-42`、`001_product_read_schema.sql:29-30` |
| evidence 创建时间 | `[NOT_AVAILABLE]` `Evidence` 无 `created_at`；`Document.created_at` 是文档解析对象创建时间，不等同于证据创建时间；`run_id` 字符串包含时间但非结构化证据时间；文件 mtime 不可信 | `src/icpdf/domain/document.py:42`、`src/icpdf/domain/evidence.py:30-39` |
| 来源字段 | `[NOT_AVAILABLE]` `Evidence` 无 `source`；`Document.source_uri` 可为内部路径；`IdentityEvidence.kind` 是身份观察类型；分类 `EvidenceSource` 是分类器来源 | `src/icpdf/domain/document.py:37`、`src/icpdf/domain/product.py:31`、`src/icpdf/classification/models.py:141` |
| 逻辑边界未生产类型 | `[CODE]` `boundary_decisions.json` 的 disclosure 声明 `logical_mapping_status="deferred_to_a4"`、`label_aligned=false`，并列出 `header_canopy`、`label_aligned`、`subrule_promoted`、`subrule_partial`、`region_extent` 为未生产类型 | `src/icpdf/parser/logical_evidence.py:1302-1315` |
| 旧 run 不可变 | `[CODE]` `RunStore.create` 拒绝覆盖同名 run 目录；`[DOC]` 约束要求 rerun 生成新 run | `src/icpdf/storage/run_store.py:27-29`、`docs/DECISIONS.md:11-15` |

## 7. 约束、索引、外键与 schema 现状

### 7.1 领域模型约束（已证实）

| 模型 | 约束 | 位置 |
|---|---|---|
| `Evidence` | frozen、extra forbidden；`evidence_id`/`raw_text`/`screenshot_reference` 非空；`document_sha256` 必须 64 位小写 hex；`page_number >= 1`；`bbox` 有序；`cell_text`/`table_row` 需要三 IDs | `src/icpdf/domain/evidence.py:28-51`、`common.py:9-27` |
| `IdentityEvidence` | frozen、extra forbidden；`kind`/`raw_text` 非空；`page_number >= 1`；`bbox` 可空 | `src/icpdf/domain/product.py:26-34` |
| `Product` | `normalized_mpn` 与 `requested_mpn` 不同（忽略大小写）时 `identity_evidence` 必填 | `src/icpdf/domain/product.py:56-64` |
| `Parameter` | formal 状态（verified/audited）必须至少一个 `evidence_ids`；`unresolved/quarantined/rejected` 必须有 `unresolved_reason`；不允许空白 ID；至少一个 value/min/typ/max | `src/icpdf/domain/parameter.py:69-81` |
| `FormalParameterSet` | 仅允许 formal 状态；`parameter_id` 不得重复 | `src/icpdf/domain/parameter.py:93-105` |
| `Document` | `created_at` 必须带时区；page sizes/rotations 若提供必须覆盖全部页；旋转为 90 的倍数 | `src/icpdf/domain/document.py:47-61` |
| `Table` | `row_id` 在表内唯一；`cell_id` 在表内唯一；cell 页必须在表页范围；header cell ID 唯一 | `src/icpdf/domain/table.py:164-189` |
| `CandidateSet` | `candidate_id` 唯一；所有 candidate 必须属于同一 `document_id` | `src/icpdf/domain/candidate.py:82-95` |

### 7.2 PostgreSQL `product_read` schema（已证实）

迁移文件：`src/icpdf/api/migrations/001_product_read_schema.sql:1-63`。注释明确这是隔离的、仅合成数据的本地测试库 schema，不是生产存储迁移。

| 表/对象 | 主键/唯一/约束 | 外键/索引 | 证据相关字段 |
|---|---|---|---|
| `product_read.product_identities` | PK `product_uid`；`pbk1 LIKE 'pbk1_%'`；`brand_norm`/`mpn_norm`/`variant_key` 非空；`brand_status`/`mpn_status` 只能是 `CONFIRMED`；`identity_updated_at >= identity_created_at` | 无 | 无 evidence 字段 |
| `product_read.product_documents` | PK `document_id`；`document_version` 允许 NULL 但非空串；`normalizer_version` 非空；`created_at` 默认 `now()` | FK `product_uid` → `product_identities(product_uid)` `ON DELETE RESTRICT`；索引 `product_documents_product_uid_idx` | 无 evidence 字段 |
| `product_read.pending_product_records` | PK `pending_id`；`source_document_id` UNIQUE；`source_run_id`/`brand`/`mpn` 非空；状态只能是允许值；`pending_reasons` 为数组 jsonb；`document_version` 可空；`updated_at >= created_at` | 无 evidence 外键/索引 | `evidence_ref jsonb NULL`（无 CHECK、无注释、无读写代码） |

**evidence 相关 schema 缺失项**：没有 evidence 表、没有 `evidence_id` 主键/唯一约束、没有 `evidence.document_id` 外键、没有 `evidence.product_uid` 外键、没有 `evidence_status`/`evidence_type`/`source`/`created_at`/`content_reference` 列、没有租户列。现有三张表不能直接充当证据存储。

### 7.3 `pending_product_records.evidence_ref` 的实际使用

- `[CODE]` 生产源码中未发现写入或读取该字段的代码。
- `[CODE]` 只有测试夹具写入合成占位对象：`{"synthetic": True, "page": 1}`（`tests/wp04_product_read_fixtures.py:93`）、`{"synthetic": True, "confidence": 0.42, "manual_review": True}`（`:111`）、`{"synthetic": True}`（`:147`）。
- `[CODE]` `product.read` 映射测试明确把 `evidence_ref` 列为不得输出字段；WP-04 文档说明不泄露 `pending_reasons`/`evidence_ref`（`docs/WP04_PRODUCT_READ_FUNCTIONAL_INTEGRATION.md:40`）。
- `[PROPOSAL]` `evidence_ref` 不是可复用的证据存储接口；其结构、所有权、校验和写入路径都未定义，WP-05 不将其纳入映射。

## 8. 事实、文档设计与未知事项的分层汇总

| 类别 | 内容 |
|---|---|
| 已由代码/schema 证实 | `domain.Evidence` 字段/枚举/校验；`IdentityEvidence` 嵌套结构；`Parameter.evidence_ids`；逻辑边界 evidence union 与 `boundary_decisions.json` 摘要；`Document.document_id = doc-{sha[:12]}`；`RunStore` 本地文件布局；`product_read` 三张表及约束；无 evidence 表；API 只有 `product.read`；D-15 审计白名单仅 `document_id`；`pipeline.py` 不写 evidence 文件；生产未构造 `Evidence`/`Parameter` |
| 仅由文档描述的设计 | `evidence_id` 唯一范围 one run；证据存在不等于验证；Audit 层应检查 document_sha/table/row/cell/raw_text/unit/MPN/恰好解析一次；`FormalParameterSet` 只允许正式参数；D-03/D-12/D-14；Phase 1.3 证据链 slice 已完成但存在跨页/角色/gold 等已知缺口（`docs/PHASE1_3_EVIDENCE.md:54-68`） |
| 当前无法证实/不存在 | 生产 evidence 记录集合；`Evidence` 的运行时生成器；全局唯一 evidence_id；证据生命周期/状态；证据版本；租户归属和跨租户隔离实现；与 `product_uid` 的权威关联；安全受控内容引用；对象存储/独立文件存储权限；针对 `Parameter.evidence_ids` 的运行时解析校验 |

## 9. 关键代码与文档定位索引

| 主题 | 位置 |
|---|---|
| Evidence 模型与枚举 | `src/icpdf/domain/evidence.py:12-51` |
| 数据契约 ID 与 Evidence 规则 | `docs/DATA_CONTRACT.md:73-93,159-205,231-249` |
| 身份观察模型 | `src/icpdf/domain/product.py:26-64` |
| 参数与正式容器 | `src/icpdf/domain/parameter.py:22-105` |
| Document 模型 | `src/icpdf/domain/document.py:21-61` |
| document_id 默认生成 | `src/icpdf/parser/pdf_loader.py:41-76` |
| 表/行/单元格 ID | `src/icpdf/parser/table_rebuilder.py:16-58` |
| Candidate ID | `src/icpdf/parser/candidate_registry.py:42-90` |
| 逻辑边界 evidence | `src/icpdf/parser/logical_boundary.py:96-239`、`src/icpdf/parser/logical_evidence.py:979-1088,1296-1326` |
| 分类 evidence | `src/icpdf/classification/evidence.py:43-61,94-122`、`src/icpdf/classification/models.py:407-414` |
| 产品解析 pipeline | `src/icpdf/parser/pipeline.py:94-198` |
| RunStore/artifact 写入 | `src/icpdf/storage/run_store.py:13-61`、`src/icpdf/storage/artifact_store.py:11-88` |
| product_read schema | `src/icpdf/api/migrations/001_product_read_schema.sql:1-63` |
| product_read 仓储 | `src/icpdf/api/repository.py:10-19,52-74`、`src/icpdf/api/postgres_repository.py:27-54,111-129` |
| product.read 路由/范围/审计 | `src/icpdf/api/handlers.py:1-5,148-150,528-541,560-681`、`src/icpdf/api/auth.py:40,65-69`、`src/icpdf/api/audit.py:26-51` |
| 审计层占位 | `src/icpdf/audit/__init__.py:1-6` |
| 证据链校验工具 | `tools/validate_evidence.py:1-8`（及全文件无 `evidence_ids` 解析） |

## 10. A01 验收对应

- A01 数据模型完整性：本文件第 2–7 节列出五类 evidence 概念、字段、标识、关联、约束、schema 缺失项；第 8 节区分已证实事实、仅文档设计、未知/不存在项；第 9 节提供可复核定位。