# WP05-02 证据内容存储边界调查

> 工单：`WO-WP-05-EVIDENCE-READ-CONTRACT-AND-DATA-MAPPING` v1
> 状态：`PROPOSED_NOT_APPROVED`
> 调查基线：`96ec641547880910ec3989c3f797d666291e0067`
> 范围：只检查元数据、代码定义、schema 与文档；**未读取、下载、复制或展示任何真实证据文件正文**；未连接数据库或对象存储。

## 0. 结论摘要

1. `[CODE]` 当前不存在独立的“证据内容存储”。PostgreSQL `product_read` schema 没有 evidence 表；`pending_product_records.evidence_ref` 只是无生产读写的 nullable `jsonb` 占位字段，不能视为内容存储。
2. `[CODE]` 现有持久化内容是本地不可变 run 目录（`RunStore`）：`source.pdf`、`document.json`、`pages/geometry.json`、`text_blocks.json`、`tables.json`、`candidates.json`、`boundary_decisions.json`、`product.json`、`run_config.json`、`run_manifest.json`，以及仅有检测到表格的页面渲染 PNG `pages/page-XXXX.png`。没有 `evidence.json`，没有逐证据截图文件，也没有逐证据内容对象。
3. `[CODE]` `domain.Evidence` 模型包含 `raw_text`、`bbox`、`screenshot_reference` 等正文/位置字段，但生产代码未实例化、未写出该模型；`screenshot_reference` 只在模型定义与审核决策文档中出现，无生产构造器。
4. `[CODE]` 仓库 `src/` 下没有对象存储客户端、预签名 URL、独立文件服务或外部证据服务实现。`lake/` 是独立分析演示，不是 API 证据存储；其 S3/OSS 分支明确未在真实桶上验证，且没有凭据。
5. `[CODE]` 现有完整性机制是文件级 SHA-256 与 run manifest 记录；没有逐证据内容哈希、MIME 类型、大小字段，也没有签名/HMAC。`source.pdf` 的哈希在 manifest 中作为 `document_sha256` 保存，但 `source.pdf` 本身及 `pages/page-XXXX.png` 未列入 `run_manifest.json.artifacts` 清单。
6. `[CODE]` 当前没有证据级租户字段、访问控制或存储授权层；`RunStore` 依赖操作系统文件权限，没有 ACL/加密/逻辑隔离代码。D-C 决策要求证据查询具备 tenant scope，但当前 `VerifiedCaller` 仅含 `client_id`/`scopes`，JWT 验证器未解析租户声明，数据库表也无租户列，因此跨租户隔离能力为 `[UNKNOWN]`/未实现。
7. `[UNKNOWN]` 是否存在仓库外的真实证据存储、生产 bucket、外部服务或租户映射，本工单无权访问亦未访问，不能推定已具备安全读取条件。

## 1. 存储方式总览

| 存储位置 | 当前内容 | 访问方式 | 是否证据 API 可用 | 依据 |
|---|---|---|---|---|
| PostgreSQL `product_read` | 正式产品身份、文档关联、待确认记录；`pending_product_records.evidence_ref` 占位 jsonb | `PostgresProductReadRepository`，READ ONLY 事务，仅 loopback 测试库 | 否；无 evidence 表/索引/外键 | `src/icpdf/api/migrations/001_product_read_schema.sql:1-63`、`postgres_repository.py:27-54,111-129` |
| 本地 run 目录（`RunStore`） | PDF 副本、解析 JSON、表格页 PNG、manifest | 本地文件系统路径；无 HTTP 下载接口 | 否；当前仅内部解析产物，非查询 API | `src/icpdf/storage/run_store.py:13-61`、`src/icpdf/parser/pipeline.py:94-198` |
| 离线审核工具输出 | `render_region_evidence.py` / `export_review_evidence.py` 生成的 PNG/JSON | 命令行 `--out` 任意路径；不写回 run 目录 | 否；审核工具，不是服务 | `tools/render_region_evidence.py:1-4,69-71,113-115`、`tools/export_review_evidence.py:1-4,74-75` |
| `lake/` 演示层 | raw/parse/eval 本地目录、DuckDB、S3/OSS 连通性测试脚本 | 独立脚本；S3 需要环境凭据，实测只覆盖缺凭据拒绝 | 否；未接入 `src/icpdf/api` 或证据链 | `lake/README.md:1-21,39-46,87-103` |
| 仓库外对象存储/外部服务 | `[UNKNOWN]` | `[UNKNOWN]` | 未知 | 本工单未授权访问外部环境 |

## 2. PostgreSQL 存储调查

- `[CODE]` 仅一个迁移文件 `src/icpdf/api/migrations/001_product_read_schema.sql`；注释说明这是 WP-02 的隔离合成测试库 schema，不是生产迁移。
- `[CODE]` 三张表：`product_identities`、`product_documents`、`pending_product_records`。没有任何 evidence 表、`evidence_id` 列、证据内容列、证据内容哈希列或证据 MIME/大小列。
- `[CODE]` `pending_product_records.evidence_ref jsonb NULL` 是唯一带 “evidence” 名称的列（schema:56）。它没有 CHECK、索引、注释；生产源码无写入/读取；只有合成测试夹具写入 `{"synthetic": true, ...}` 占位对象（`tests/wp04_product_read_fixtures.py:93,111,147`）。`product.read` 测试明确排除该内部字段（`docs/WP04_PRODUCT_READ_FUNCTIONAL_INTEGRATION.md:40`）。
- `[CODE]` `product_documents` 只保存 `document_id`、`product_uid`、可空 `document_version`、`normalizer_version`、`created_at`；`product_identities` 只保存规范化的品牌/MPN 等正式身份字段；`pending_product_records` 保存待确认候选、`pending_reasons` 与上述占位 `evidence_ref`。
- `[CODE]` `PostgresProductReadRepository` 在每次请求中执行 `SET TRANSACTION READ ONLY`，查询 `product_documents JOIN product_identities` 与 `pending_product_records` 的 `UNION ALL LIMIT 2`；0 行抛 `ProductNotFoundError`，多于 1 行抛 `ProductReadAmbiguityError`（`postgres_repository.py:27-54,111-129`）。
- `[UNKNOWN]` 不存在证据正文的数据库存储；是否存在仓库外的生产数据库/表结构无法从当前材料确认。

## 3. 本地文件与 run 目录存储调查

### 3.1 `RunStore` 行为

来源：`src/icpdf/storage/run_store.py:13-61`、`src/icpdf/storage/artifact_store.py:11-88`。

- 目录结构：`<root>/<run_id>/`；`run_id` 默认 `UTC 时间戳 + '-' + 6 位十六进制随机数`（`run_store.py:24-25`）。
- `RunStore.create`：`root.mkdir(parents=True, exist_ok=True)`；若 `run.dir.exists()` 则抛 `FileExistsError`，拒绝覆盖旧 run（`:21-30`）。这是应用层约定，不是文件系统强制不可变。
- `copy_source(pdf_path)`：复制到 `<run>/source.pdf`，返回该副本 SHA-256（`:32-36`）。该返回值由 `pipeline.parse_pdf` 放入 manifest 的 `document_sha256`；`source.pdf` 本身没有加入 `RunStore._artifacts`。
- `write_json(name, data)` / `write_bytes(name, data)`：通过 `artifact_store.write_json` / `write_bytes` 原子写文件（临时文件 + `fsync` + `os.replace`；非 Windows 平台额外 fsync 目录），并追加 `{"name", "sha256", "bytes"}` 到内存 `_artifacts`（`run_store.py:38-54`、`artifact_store.py:23-88`）。
- `write_manifest(payload)`：将 `payload` 加上 `"artifacts": self.artifact_entries()` 写入 `run_manifest.json`（`run_store.py:59-61`）。manifest 本身通过 `write_json` 直接写入，不追加到 `_artifacts`；其哈希只作为 `write_json` 返回值交给调用方（`pipeline.py:197` 返回 `manifest_sha256`），manifest 内部不包含自身哈希。

### 3.2 `pipeline.parse_pdf` 实际产物

来源：`src/icpdf/parser/pipeline.py:94-198`。

| 产物 | 写入方式 | 是否进入 manifest `artifacts` | 说明 |
|---|---|---|---|
| `source.pdf` | `run.copy_source` → `shutil.copyfile` | 否 | manifest 记录 `document_sha256`，但没有 source.pdf 的 artifact 条目 |
| `document.json` | `run.write_json` | 是 | `Document` 序列化，含 `document_id`、`sha256`、`created_at` |
| `pages/geometry.json` | `run.write_json` | 是 | 每页 `PageGeometry` |
| `text_blocks.json` | `run.write_json` | 是 | 文本块/行/span/word + bbox |
| `tables.json` | `run.write_json` | 是 | `Table` 序列化（含 cell text、bbox、header cells 等） |
| `candidates.json` | `run.write_json` | 是 | `CandidateSet` 序列化 |
| `boundary_decisions.json` | `run.write_bytes`（canonical bytes） | 是 | 逻辑边界证据摘要；无完整 evidence 对象 |
| `product.json` | `run.write_json` | 是 | `Product`（当前 `identity_evidence` 未填充） |
| `run_config.json` | `run.write_json` | 是 | 脱敏配置快照（无明文密钥） |
| `run_manifest.json` | `run.write_manifest` | 否（自身） | 含 `run_id`、`document_id`、`document_sha256`、解析器/配置/表格参数、`rendered_pages`、`artifacts` 等 |
| `pages/page-XXXX.png` | `render_page` 直接 `pix.save` | 否 | 仅对检测到表格的页生成；不经 `RunStore.write_*`，无 sha/bytes 条目 |

### 3.3 证据正文/引用在 run artifacts 中的实际形态

- `[CODE]` 没有 `evidence.json`，也没有按 `Evidence.evidence_id` 存储的文件。
- `[CODE]` `tables.json` 的 cell `text` 保存原始抽取文本（`docs/DATA_CONTRACT.md:138` 规定 raw，不做清洗替代）；`candidates.json` 保存候选 `raw_text`；这些是解析产物，不是 `domain.Evidence` 记录。
- `[CODE]` `boundary_decisions.json` 只序列化逻辑边界 evidence 的摘要字段：`evidence_index`、`kind`、`projection_status`、`owner`、`source_instance_id`、`reason`（`logical_evidence.py:1036-1046`），以及顶层 `document_id`、`tables`、`disclosure`、`totals`（`:1296-1326`）；没有 `document_sha256`、`product_uid`、evidence 生命周期状态、`created_at` 或内容引用。
- `[CODE]` `pages/geometry.json` 保存页码、mediabox/cropbox/rect、rotation、dpi、zoom、像素宽高，用于 bbox↔像素换算（`docs/DATA_CONTRACT.md:57-69`）；它不保存证据内容。
- `[CODE]` run 目录中不存在逐证据截图；`render_page` 只按页生成 PNG，且仅当该页检测到表格时（`pipeline.py:122-126`）。

## 4. 引用机制与内容引用评估

| 现有引用/字段 | 定义位置 | 实际生成/使用 | 是否可作为 Level A `content_reference` |
|---|---|---|---|
| `Evidence.screenshot_reference` | `src/icpdf/domain/evidence.py:38,44-45` | `[CODE]` 无生产构造器/写入/读取；`[DOC]` `P0_2_OWNER_FINAL_DECISION_GUIDE.md:170` 将截图通道标为“排除（Phase 2）”，`D-C_OWNER_IDENTITY_DECISION.md:181-196` 首期不暴露原始 evidence | 否；模型字段不是受控内容引用，且未生成、未批准 |
| `Document.source_uri` | `src/icpdf/domain/document.py:37` | `[CODE]` 可选字符串，`load_pdf` 未赋值；可能承载内部路径/URI | 否；不得作为对外引用，可能泄露内部路径 |
| `run_manifest.json.artifacts[].name` | `src/icpdf/storage/run_store.py:38-61`、`pipeline.py:163-188` | `[CODE]` 记录相对产物名与 SHA-256/bytes；仅内部 manifest | 否；是内部产物名，不是受控 API 引用；`source.pdf`/页 PNG 还未列入 |
| `pages/page-XXXX.png` | `src/icpdf/parser/pipeline.py:122-126`、`page_renderer.py:13-28` | `[CODE]` 本地文件路径约定；无哈希、无权限控制、无 API 路由 | 否；内部文件路径，不得返回 |
| `document_sha256` + `page_number` + `bbox` | `src/icpdf/domain/evidence.py:31-36`；`docs/DATA_CONTRACT.md:161-171` | `[CODE]` 模型字段；`[DOC]` 要求 reviewer 能从这三项重新渲染页区域；离线工具可读取 run `source.pdf` 渲染 | 不能直接作为 API 引用；`bbox`/页码定位可能暴露版面且属于原始证据定位，Level A 需单独审批 |
| `table_context_id` / `evidence_index` / `source_instance_id` | `logical_evidence.py:1036-1046,1058-1077,1242-1244` | `[CODE]` 边界证据摘要内的定位；`source_instance_id` 可空 | 否；仅逻辑边界内部定位，不是产品 evidence 内容引用 |
| `pending_product_records.evidence_ref` | `001_product_read_schema.sql:56` | `[CODE]` 无生产读写；仅合成夹具 `{"synthetic": true, ...}` | 否；未定义结构/所有权/校验 |

**结论**：`[NOT_AVAILABLE]` 当前没有任何“安全、稳定、受控”的 Level A `content_reference`。若未来需要返回逻辑引用，必须由新区块设计并获授权：引用必须是不透明逻辑令牌，不包含文件系统路径、对象 key、URL 或凭据，且服务端能按调用方租户/权限重新校验。当前契约草案的 `content_reference` 只能返回 `null`。

## 5. 完整性与版本/元数据能力

| 能力 | 当前状态 | 依据 |
|---|---|---|
| 源 PDF 内容哈希 | `[CODE]` 有：`Document.sha256` / manifest `document_sha256`，SHA-256；D03 规定为身份锚 | `pdf_loader.py:33-38,47,61`、`pipeline.py:166`、`docs/DECISIONS.md:17-20` |
| 解析产物哈希 | `[CODE]` 有：每个 `write_json`/`write_bytes` artifact 记录 `sha256`、`bytes` 并进入 manifest `artifacts` | `run_store.py:38-61`、`artifact_store.py:11-42,61-88` |
| source.pdf / 页 PNG 的 manifest 条目 | `[CODE]` 无：manifest 有 `document_sha256` 与 `rendered_pages`，但 `artifacts` 不包含 `source.pdf` 或 `pages/page-XXXX.png` | `pipeline.py:102,124-126,163-188`、`run_store.py:32-36` |
| 逐证据内容哈希 | `[NOT_AVAILABLE]` `Evidence` 无 `content_hash`；无 evidence 存储记录 | `src/icpdf/domain/evidence.py:20-51` |
| 文件版本 | `[NOT_AVAILABLE]` `Evidence`/`Document` 无 `document_version`；仅 `product_documents.document_version` 可空 | `domain/document.py`、`001_product_read_schema.sql:29-30` |
| MIME 类型 | `[NOT_AVAILABLE]` 证据模型无 MIME；`Document` 无 MIME 字段；页 PNG 固定由 renderer 产出但未记录字段 | `domain/evidence.py`、`domain/document.py`、`page_renderer.py` |
| 大小字段 | `[NOT_AVAILABLE]` `Evidence` 无 `size_bytes`；manifest artifact 有 `bytes`，但它不是证据对象字段 | `domain/evidence.py`、`run_store.py:40-41` |
| 签名/防篡改信任根 | `[UNKNOWN]` 无签名/HMAC；仅本地 SHA-256 记录；manifest 自身无外部签名 | `artifact_store.py:11-42`、`run_store.py:59-61` |
| 逐证据完整性强校验 | `[CODE]` 无；`tools/validate_evidence.py` 只校验 table/candidate/header/role 链，不解析 `Evidence`/`Parameter.evidence_ids` | `tools/validate_evidence.py:1-8`（全文件无 `evidence_id` 命中） |

## 6. 存储访问权限、隔离与租户边界

- `[CODE]` `RunStore` 没有 `chmod`、ACL、租户目录分隔、加密或访问记录；安全边界依赖操作系统对本地目录的权限（仓库内无相应配置/实现）。任何能读该目录的本地进程均可读取 `source.pdf` 与解析产物。
- `[CODE]` `product_read` 仓储使用 loopback 校验 + 隔离测试库名 + `READ ONLY` 事务（`postgres_repository.py:57-100,111-119`），但**没有租户列、tenant_id 过滤或行级安全策略**。`server.py` 只绑定 `127.0.0.1`，不是生产部署（`src/icpdf/api/server.py:1-11,45-51`）。
- `[CODE]` `VerifiedCaller` 只有 `client_id` 和 `scopes`（`src/icpdf/api/auth.py:94-105`）；`JwtTokenVerifier._validate_claims` 仅校验 issuer/audience/time/`azp`/`scope`，返回 `VerifiedCaller(client_id, scopes)`，没有解析租户声明（`jwt_verifier.py:376-425`）。
- `[DOC]` D-C 决定：产品、文档、解析结果、证据与查询均需 tenant scope；默认禁止跨租户读取/搜索/关联/共享；同 `pbk` 不构成跨租户授权（`reviewer/p0_2_dc_decision_20261125/D-C_OWNER_IDENTITY_DECISION.md:163-177`）。
- `[UNKNOWN]` 当前没有可证实的方式把调用方绑定到租户，也没有可证实的证据-租户归属。**这是 evidence.read 的实现阻塞项，不应假设租户隔离已经成立。**
- `[CODE]` 无独立存储访问授权层：没有对象存储 IAM/预签名/短期下载令牌；API 层也没有 evidence 路由。产品读取的 `product.read` scope 检查（`handlers.py:528-541`）只保护现有 product 路由，不能用于证据存储授权。

## 7. 过期、失效与跨租户风险

| 风险 | 当前事实 | 风险判断 |
|---|---|---|
| 引用可能过期/悬空 | `[CODE]` run 目录是普通文件系统目录；无保留期/GC/删除策略代码；文件可被外部删除或移动；manifest 记录哈希但无自动可用性校验 | 高；Level A 不得返回路径引用，不能假设文件永久存在 |
| 文件引用指向其他租户数据 | `[CODE]` 无租户列/租户目录/租户校验；`document_id` 仅 `doc-{sha[:12]}`；`product_documents` 无 tenant 列 | 高；若未来直接按路径/ID 拼接，可能跨租户；必须服务端以权威映射+tenant scope 校验 |
| 同一证据/文档多 run | `[CODE]` 同一 PDF 重跑会生成新 `run_id`，旧 run 保留且不可覆盖；没有跨 run 唯一 evidence_id | 中；重复运行会产生多份字节/摘要，不能任意选一个 |
| 页 PNG 未记录哈希/未列入 manifest | `[CODE]` `render_page` 直接写文件，不经 `RunStore.write_bytes`；manifest 无 PNG artifact 条目 | 中；截图/页面图像内容完整性缺乏 manifest 绑定 |
| 源 PDF 未列入 artifacts | `[CODE]` `copy_source` 返回 SHA 放入 manifest 的 `document_sha256`，但 `source.pdf` 不在 artifacts 列表 | 中；主体哈希有记录，但清单覆盖不完全 |
| 文件系统不可变仅约定 | `[CODE]` `RunStore.create` 拒绝同名目录，但外部进程仍可修改/删除 run 目录；无只读权限设置 | 中；不能把本地文件当作不可篡改权威存储 |
| 真实内容存储未知 | `[UNKNOWN]` 仓库外生产 bucket/DB/外部服务未访问 | 高；不得推定存在安全读取能力 |

## 8. Level A / Level B 边界

| 层级 | 内容 | 当前可证实能力 | 本工单结论 |
|---|---|---|---|
| 元数据（Level A 核心） | `evidence_id`、`evidence_type`、`source`、`document_id`、`document_version`、`product_uid`、`evidence_status`、`created_at`、`content_reference` 等字段 | `[CODE]` 多数无权威持久化字段；只能从文档/逻辑结构有条件映射；见 `WP05_EVIDENCE_DATA_MAPPING.md` | 设计候选；不能假设现有存储已支持 |
| 受控内容引用（Level A 可选） | 不透明逻辑引用，不含路径/key/URL/凭据 | `[NOT_AVAILABLE]`；`screenshot_reference` 未生产且被排除；`source.pdf`/页 PNG 是内部文件路径 | 首版 `content_reference` 必须为 `null`，除非 Owner 另行批准引用方案 |
| 证据正文（Level B） | `raw_text`、`bbox`、页图像、截图、原始 PDF 区域、内容字节 | `[CODE]` 无证据读取 API；仅有本地文件与离线渲染工具；D-C 首期禁止原始 evidence 暴露，D-5 将原始 evidence/summary/截图列入 Phase 2 或排除 | **不纳入本工单交付**；不得与 Level A 混同；需独立评估与授权 |

## 9. 尚未知/无法确认事项（UNKNOWN）

1. `[UNKNOWN]` 仓库外是否存在生产证据数据库、对象存储、外部服务或租户元数据。
2. `[UNKNOWN]` `source.pdf`、页 PNG、run 目录在生产环境中的实际权限、加密、保留期与删除策略。
3. `[UNKNOWN]` 是否存在未提交的 evidence 内容存储/索引实现；本调查仅基于固定提交 `96ec641...`。
4. `[UNKNOWN]` `document_id` 在不同系统间是否保证与 `doc-{sha[:12]}` 一致；`product_read` 合成夹具使用 `doc-wp04-...` 形式，无法证明与解析器 `document_id` 的关系。
5. `[UNKNOWN]` 是否已有外部租户/TPA 目录服务可用于证据归属；当前代码未见接入。
6. `[UNKNOWN]` 证据生命周期（失效/替换/待审核）的权威来源；当前模型无此字段。

## 10. A02 验收对应

- A02 存储边界：本文件明确区分元数据（模型/表/run artifacts）、内容引用（`screenshot_reference`、路径、manifest 名称、逻辑边界定位均不可直接作为 API 引用）与正文读取（Level B 排除）；对无独立证据存储、无对象存储、无租户隔离、无逐证据完整性机制均有代码/schema 依据；无法确认项统一标为 `UNKNOWN`，未推定安全读取条件。