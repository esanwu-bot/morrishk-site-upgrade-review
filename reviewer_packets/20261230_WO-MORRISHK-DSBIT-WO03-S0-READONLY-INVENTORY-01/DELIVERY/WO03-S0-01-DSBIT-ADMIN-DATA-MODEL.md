# WO03-S0-01 — Ds Bit Admin 数据模型盘点

| 字段 | 内容 |
|---|---|
| 文档编号 | `WO03-S0-01-DSBIT-ADMIN-DATA-MODEL.md` |
| 执行工单 | `WO-MORRISHK-DSBIT-WO03-S0`（只读技术盘点） |
| 授权状态 | `OWNER_AUTHORIZED_LIMITED_SCOPE`（仅 S0；WO-03 整体仍 `PROPOSED_NOT_APPROVED`） |
| 冻结合同基线 | Business API v1 R03 @ `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39`（`OWNER_FROZEN`，审核 `PASS`） |
| 检查日期 | 2026-12-30（Asia/Shanghai，检查时段 18:32–18:40） |
| 检查环境 | Windows 本地 PC；Ds Bit 源码 `E:\workspace\.scratch\dsbit-admin-03-dev` @ `a97fda181a38a502976a3ec544e56c78bbaff1d2`（分支 `feat/wo-admin-parser-run-review-01`，`git status --porcelain` 无输出）；本地 PostgreSQL `dsbit_admin_local`（只读角色 `dsbit_admin_ro`，`BEGIN READ ONLY`） |
| 结论性质 | 事实盘点与差距清单；不构成合同修改、实施授权或 Owner 决策 |

## 1. 检查方式与证据边界

- 源码只读：`admin/src/dsbit_admin/{models.py,enums.py,service.py,postgres_store.py}`；`admin/migrations/*.sql`。
- 数据库只读：`psql -h 127.0.0.1 -p 5432 -U dsbit_admin_ro -d dsbit_admin_local`，所有查询置于 `BEGIN READ ONLY` 事务；仅执行 `SELECT`，未执行任何 DDL/DML/迁移/回填。
- 权限核验：`dsbit_admin_ro` 对 `dsbit_admin` schema 有 `USAGE`，对 `products`/`documents` 有 `SELECT`，对 `products`/`documents` 的 `INSERT`/`UPDATE` 均为 `false`。
- 未验证项：仓库内未找到 `dsbit_admin` 基础建表脚本（仅有 `0002_pdf_pipeline_artifacts.sql`、`0003_parser_run_review.sql`）；基础表约束以本地实库只读目录为准，生产/预发数据库未连接核验（`NOT_VERIFIED`）。未读取真实业务数据；当前实库 `products=0`、`product_identities=0`、`product_documents=0`，仅含 2 份合成/固定测试文档。

## 2. 现有数据模型现状

### 2.1 核心表与实测规模

| 表 | 实测行数 | 说明 |
|---|---:|---|
| `dsbit_admin.products` | 0 | 产品主档，无 `product_business_key` 列 |
| `dsbit_admin.product_identities` | 0 | 产品身份，`product_business_key` 位于此表且可空 |
| `dsbit_admin.documents` | 2 | 文档主记录，`current_version_id` 可空 |
| `dsbit_admin.document_versions` | 2 | 文档版本，状态为 6 值枚举 |
| `dsbit_admin.product_documents` | 0 | 产品—文档关联，`PRIMARY`/`SUPPORTING` |
| `dsbit_admin.audit_events` | 693 | 审计事件（含既有测试与历史操作） |

`dsbit_admin` schema 共 20 个表/视图对象（17 表 + 3 视图：`v_artifact_trace`、`v_document_version_trace`、`v_parser_run_evidence`）。`schema_migrations` 仅有 `0002_pdf_pipeline_artifacts`、`0003_parser_run_review` 两条记录。

### 2.2 `products`

实库列：`product_id`(text, NOT NULL, PK)、`lifecycle_stage`、`product_label`、`description`、`current_identity_id`、`row_version`、`withdrawal_kind`、`allow_withdrawn_restore`、`last_publication_sync`、`scope`、`created_by`、`created_at`、`updated_at`。

- `lifecycle_stage` 为 L1–L9（草稿、待身份确认、待资料完善、待审核、审核通过、已发布、暂停公开、已撤回、已归档），CHECK 约束覆盖九值。
- `current_identity_id` 自引用 `product_identities(identity_id)`，可空，延迟外键。
- 产品表**没有** `product_business_key`、`data_version`、`document_count`、`current_primary_document_id` 列；这些需通过读取投影计算或新增实现。
- `description` 存在但 R03 C-01 明确不对外返回（保留为内部字段或另行治理）。

### 2.3 `product_identities` 与 `product_business_key`

实库列：`identity_id`、`product_id`、`mpn_raw`、`brand_raw`、`mpn_norm`、`brand_norm`、`normalizer_version`、`identity_state`、`active`、`product_business_key`、`confirmed_by`、`confirmed_at`、`change_reason`、`conflict_note`、`source_document_id`、`created_at`、`updated_at`。

- `identity_state` 六值：`RAW`、`PENDING_BRAND`、`PENDING_CONFLICT`、`INVALID`、`PENDING_REVIEW`、`CONFIRMED`。
- `product_business_key` 类型 text、可空；**实库已存在部分唯一索引** `product_identities_business_key_uq (product_business_key) WHERE product_business_key IS NOT NULL`。
- 另有 `product_identities_confirmed_brand_mpn_uq` 唯一索引：`(COALESCE(brand_norm,''), mpn_norm) WHERE identity_state='CONFIRMED' AND active=true`。
- **实现缺口**：源码 `models.py:322-323` 注释仍写“encoding spec is not frozen”，`service.py` 在创建/补录/确认身份路径显式 `product_business_key = None`（约 338、809、851、908 行）；`service.py:3315` 返回 `product_business_key_status="UNFROZEN"`。全仓未发现 `prd_` Crockford Base32 生成器、校验器或历史回填逻辑。
- **建模风险**：`product_business_key` 挂在 `product_identities` 而非产品主表；D-02 要求“产品级、永久不变、不随 MPN/品牌变更重新生成”。若未来重新确认身份产生新 identity，需要额外规则保证同一产品始终复用同一 key，禁止在 identity 层独立重新生成。
- 实测 `identities_total=0, pbk_nonnull=0, pbk_distinct=0`，无可验证的已分配/重复值。

### 2.4 `documents` 与 `document_versions`

`documents` 列：`document_id`(PK)、`title`、`source_type`、`data_origin`、`synthetic_notice`、`current_version_id`、`created_by`、`created_at`、`updated_at`。

`document_versions` 列：`version_id`(PK)、`document_id`、`document_version`、`file_sha256`、`version_state`、`note`、`source_file`、`source_file_size_bytes`、`parse_status`、`qc_status`、`evidence_count`、`current_parser_run_id`、`registered_at`、`changed_at`、`changed_by`。

- 实库 CHECK：`version_state IN ('REGISTERED','VALID','SUPERSEDED','INVALIDATED','WITHDRAWN','ARCHIVED')`；`parse_status IN ('NOT_RUN','COMPLETED','FAILED')`；`qc_status` 三值或 NULL；`file_sha256` 为 64 位小写 hex。
- 唯一约束/索引：`(document_id, version_id)` 唯一、`(document_id, document_version)` 唯一、`(version_id, file_sha256)` 唯一；`documents.current_version_id` 复合外键指向 `document_versions(document_id, version_id)`，`ON DELETE RESTRICT`。
- **无 `is_archived` 布尔列**；归档以 `version_state='ARCHIVED'` 表达。这与 R03 D-13 要求的五值 `version_state` + 独立 `is_archived` 属性不一致。
- `updated_at` 在版本表不存在，对应字段是 `changed_at`；投影需显式改名和时区规范化（RFC 3339 UTC `Z`）。
- `file_sha256`、`source_file`、`parse_status`、`qc_status`、`current_parser_run_id` 均在实表存在，但 R03 API-03/04 明确禁止对外返回（F-01/F-02 及路径排除）。

### 2.5 版本当前值与状态转换

- `register_document` 将 `current_version_id` 指向新版本；`add_document_version` 追加新版本并把 `current_version_id` 指向新版本，若 `make_valid=true` 且 `supersede_previous=true`，会把旧 `VALID` 版本改为 `SUPERSEDED`（`service.py:966-1001`）。
- `DOC_VERSION_TRANSITIONS`（`service.py:90-99`）：`REGISTERED→VALID/INVALIDATED`；`VALID→SUPERSEDED/INVALIDATED/WITHDRAWN`；`SUPERSEDED→WITHDRAWN`；`WITHDRAWN→ARCHIVED`；`INVALIDATED→ARCHIVED`；`ARCHIVED` 终止。
- `change_document_version_state`（`service.py:3043-3080`）：只更新 `version_state`/`changed_at`/`changed_by` 并审计，对 `WITHDRAWN`/`INVALIDATED`/`SUPERSEDED` 触发产品可见性重评，但**不修改 `documents.current_version_id`，不会清空，也不自动提升旧版本**。
- **实测数据不一致**：`DOC-V101-STAGEB1` 的 `current_version_id=VER-618082A0719B`，该版本 `version_state='REGISTERED'`；`DOC-PR-REAL-20261228065200` 的当前版本为 `VALID`。按 R03 §4.2(5)，投影/API 读取到当前指针指向非 `VALID` 版本时不得作为当前版本返回，应 `503 DEPENDENCY_UNAVAILABLE` 失败关闭并记录内部审计。

### 2.6 `product_documents` 关联模型

实库列：`link_id`(PK)、`product_id`、`document_id`、`relation_role`、`linked_by`、`reason`、`linked_at`。

- CHECK：`relation_role IN ('PRIMARY','SUPPORTING')`；`PRIMARY` 必须 `trim(coalesce(reason,'')) <> ''`。
- 唯一约束：`(product_id, document_id, relation_role)`；外键指向 `products`、`documents`，`ON DELETE RESTRICT`。
- 索引：`product_documents_product_idx(product_id)`、`product_documents_document_idx(document_id)`。
- **没有“每产品最多一个有效 PRIMARY”的数据库约束**；`service.py:3113-3139` 的 `link_document` 也未预先检查已有 PRIMARY，仅依赖插入时捕获 `UniqueViolation` 并转 `DUPLICATE_LINK`（`postgres_store.py:590-606`）。当前实库 `product_documents=0`，未发现历史多 PRIMARY，但由于无产品数据，无法证明未来不会产生。
- `unlink_document` 执行物理 `DELETE FROM product_documents`（`postgres_store.py:608-616`），同时写 `audit_events`；关联历史只能从审计事件追溯，关联表中不保留软删除行。
- 无 `active`/`unlinked_at` 列；R03 “最多一个有效 PRIMARY”需通过唯一部分索引、事务校验或投影侧显式失败关闭实现。

### 2.7 审计与历史保留

- `audit_events` 列：`audit_id`、`event_code`、`occurred_at`、`actor_id`、`actor_name`、`object_type`、`object_id`、`outcome`、`reason`、`request_id`、`before_values`(jsonb)、`after_values`(jsonb)、`source_ip`、`scope`。
- 索引：`audit_events_pkey(audit_id)`、`audit_events_object_idx(object_type, object_id, occurred_at DESC)`、`audit_events_occurred_idx(occurred_at DESC)`；CHECK `before_values`/`after_values` 必须为 jsonb object。
- 关联/解除、版本新增、版本状态变更、产品变更均写审计事件；`unlink` 写 `before` 关联信息与 `after={"unlinked":true}`；`change_document_version_state` 写前后状态。实测审计 693 行。
- 历史版本、审计记录无物理删除业务接口被本次盘点发现；本地只读角色仅能 `SELECT`。生产环境的保留期限、备份、归档策略未验证（`NOT_VERIFIED`）。

## 3. R03 字段到现有数据源映射（Admin 域）

| R03 字段/逻辑 | 现有来源 | 现状 | 缺口/注意 |
|---|---|---|---|
| `product_business_key` | `product_identities.product_business_key` | 列与部分唯一索引存在，值全空、无生成逻辑 | 需 D-02 生成器、产品级不可变绑定、历史回填；与 v4 `uid/pbk1` 隔离 |
| `product_label` | `products.product_label` | 存在，NOT NULL + 非空 CHECK | 无缺口 |
| `brand` / `mpn` | `product_identities.brand_raw` / `mpn_raw`（或 `brand_norm`/`mpn_norm`） | 存在 | R03 API 用规范身份 MPN/brand 精确匹配，应明确取 raw 还是 norm；需与 `normalizer_version` 一致 |
| `normalizer_version` | `product_identities.normalizer_version` | 存在，可空 | R03 需要非空响应；待确认身份/空版本数据需处理 |
| `identity_status` | `product_identities.identity_state` | 六值工作流枚举 | R03 需要 `brand_status/mpn_status` 两独立维度（v4 为 `CONFIRMED/PENDING_BRAND` 与 `CONFIRMED/PENDING`）；现有单枚举无法直接映射全部组合，需投影规则与无身份 `null` |
| `document_count` | `COUNT(product_documents)` | 可计算 | 需定义可见文档、按角色/可见性过滤 |
| `current_primary_document_id` | `product_documents` where `relation_role='PRIMARY'` | 可查询 | 无唯一约束；存在多 PRIMARY 时必须失败关闭/迁移治理，不能任意选一个 |
| `updated_at` | `products.updated_at` / 身份/关联变更 | 存在 | 关联或版本状态变化是否同步更新产品 `updated_at` 需定义 `data_version` 计算 |
| `data_version` | 无直接列 | 缺失 | 需从 `products.row_version` 或派生版本规则实现；R03 示例 `pv:3` 非现有字段 |
| `document_id` | `documents.document_id` | 存在 | 旧 ID（如 `DOC-V101-STAGEB1`）原值保留；不得用 Parser ID 冒充 |
| `title` | `documents.title` | 存在 | 无缺口 |
| `source_type` | `documents.source_type` | 存在 | R03 原样返回 |
| `data_origin` | `documents.data_origin` | 三值 CHECK | 不得改写来源语义 |
| `synthetic_notice` | `documents.synthetic_notice` | 可空 | 无缺口 |
| `relation_role` | `product_documents.relation_role` | 两值 CHECK | 无缺口 |
| `linked_at` | `product_documents.linked_at` | 存在 | 无缺口 |
| `version_id` | `document_versions.version_id` | 存在 | 不可变，沿用 Admin ID |
| `document_version` | `document_versions.document_version` | 存在 | 仅显示标签 |
| `is_current` | `documents.current_version_id = version_id` 且状态有效 | 可计算 | 必须同时校验 `version_state='VALID'` 与非归档；不一致按 503 |
| `version_state` | `document_versions.version_state` | 六值，含 `ARCHIVED` | R03 要求五值 + 独立 `is_archived`；需要投影映射/实施决策 |
| `is_archived` | 无独立列 | 缺失 | 由 `version_state='ARCHIVED'` 暂无法无损映射历史归档与独立状态；需 DDL 或合同确认的内部映射规则 |
| `registered_at` | `document_versions.registered_at` | 存在，带时区 | 输出转 RFC 3339 UTC `Z` |
| `updated_at`（版本） | `document_versions.changed_at` | 存在，带时区 | 投影改名+时区规范化 |
| `file_sha256` | `document_versions.file_sha256` | 存在 | R03 明确禁止对外返回；仅可内部使用 |
| 解析/QC 字段 | `parse_status`、`qc_status`、`current_parser_run_id` | 存在 | R03 API-01～04 明确禁止返回（F-01） |

## 4. 数据质量与约束缺口清单

| 编号 | 严重度（盘点判断，非正式定级） | 发现 | 证据 | 后续实施前置 |
|---|---|---|---|---|
| DM-01 | 高 | `product_business_key` 无生成、无回填，全部为空 | `models.py:323`；`service.py:809/851/908/3315`；实库 0 行非空 | D-02 生成器、产品级不可变绑定、历史回填审计、禁止从 MPN/内部 ID 派生 |
| DM-02 | 高 | PBK 存在 `product_identities` 而非产品主档，重新确认身份存在换 key 风险 | `models.py:296-330`；`service.py` identity 重建路径 | 在服务层以 `product_id` 为锚；增加不可变约束/校验 |
| DM-03 | 高 | 实库存在 `current_version_id` 指向 `REGISTERED` 版本的记录 | 实库 `DOC-V101-STAGEB1` 查询 | 读取投影必须校验当前版本 VALID 且非归档，否则 503；实施期需清理/修复但当前禁 DML |
| DM-04 | 高 | 版本状态六值 `ARCHIVED` 与 R03 五值 + `is_archived` 不一致 | `enums.py:59-65`；实库 CHECK | D-03/S1/S2 实施设计需给投影映射或 DDL 方案，不得静默改写 |
| DM-05 | 高 | 无“每产品最多一个有效 PRIMARY”数据库约束或服务预检 | `service.py:3113-3139`；实库唯一索引仅为三元组 | 加部分唯一索引或服务层锁定校验；历史多 PRIMARY 核查 |
| DM-06 | 中 | `unlink` 物理删除关联行，历史只在审计 | `postgres_store.py:608-616` | 如需查询关联历史，设计审计投影；WO-03 不要求提供历史关联接口 |
| DM-07 | 中 | `identity_state` 单枚举无法直接表达 R03 两独立维度 | `enums.py:50-56`；v4 `IdentityStatus` | 明确映射表：CONFIRMED→双 CONFIRMED、PENDING_BRAND→brand PENDING+mpn? 等需合同/设计确认 |
| DM-08 | 中 | `normalizer_version` 可空、`data_version` 无现有列 | 实库列定义；`models.py:312-330` | 必填字段补齐规则；data_version 派生或列实现 |
| DM-09 | 中 | `updated_at` 版本字段名/时区转换 | 实库 `changed_at` | 投影统一 RFC 3339 UTC |
| DM-10 | 信息/待核 | 仓库缺基础建表 SQL；生产态未验证 | `admin/migrations` 仅 0002/0003 | 实施前从受控环境导出基线 schema 并复核；本次不修改 |

## 5. 结论

Ds Bit Admin 已具备产品、身份、文档、版本、关联与审计的核心模型；`product_business_key` 列和部分唯一索引已在本地实库存在，但业务生成与历史回填**完全未实现**。现有数据模型中与 R03 最关键的不一致是：PBK 挂在 identity 且全空、版本状态包含 `ARCHIVED` 而无 `is_archived`、`current_version_id` 实际存在指向 `REGISTERED` 的数据、PRIMARY 无唯一性保障。以上均为 S1/S2 实施前置缺口，本次 S0 未进行任何修复或数据变更。
