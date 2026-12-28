# PostgreSQL 16 增量兼容数据模型设计（设计草案）

- 工单：`WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01`
- 设计状态：`T1 AUTHORIZED / DESIGN ONLY`
- 执行状态：**未创建数据库、未创建角色、未执行 DDL、未运行迁移**
- 对应 DDL 草案：`POSTGRESQL_16_DDL_DRAFT.sql`（该 SQL 文件仅设计草案，禁止在 T1 执行）

## 1. 设计目标与边界

目标：
1. 与现有 Ds Bit Admin 的 Pydantic 模型、REST API 和单页「文档与版本」数据流保持**增量兼容**，不重建一套互不兼容的模型。
2. 为 10 份合成 PDF 的文档/版本元数据、原始 PDF 引用、Parser Run、解析状态、QC 状态和 Evidence manifest 引用提供可追溯关系。
3. 为 Admin 从 `InMemoryAdminStore` 转向 PostgreSQL 16 持久化提供完整表结构基础。
4. 保持本工单边界：不创建产品主档、不自动确认产品身份、不将隔离参数升级为正式参数、不在 Admin 暴露 `/evidence` 或 Evidence 内容、不连接生产/S3。

非目标：
- 不在本阶段执行 DDL、创建数据库或应用迁移。
- 不把 PDF、Evidence 原文/截图或其他大对象存入 PostgreSQL。
- 不实现 Cross-PDF Linking / Global Product ID / Stage B-2。
- 不修改 Stage B-1 已冻结代码 `55852f126d50971c67c42f0c2613ae585217adfd`。

## 2. 目标数据库与命名

基于本地 PostgreSQL 16.10 实例只读实测结果（`evidence/02_postgresql_instance_readonly.txt`）：

| 项目 | 设计值（待未来授权后创建） | 说明 |
|---|---|---|
| PostgreSQL 版本 | 16.x（当前本机 16.10，server_version_num 160010） | OWNER_DECIDED |
| 数据库 | **`dsbit_admin_local`（新独立库，当前不存在）** | 不复用 `icpdf_wp02_test` 或其它既有库 |
| 数据库 owner | `dsbit_admin_owner`（NOLOGIN，非超级用户） | schema owner；不能直接登录。未来由受控本地 DBA 登录账户连接后 `SET ROLE dsbit_admin_owner` 执行 DDL/迁移；应用不使用 DBA 或 owner 登录 |
| Schema | `dsbit_admin` | 避免对象散落到 `public`；显式 schema 授权 |
| 应用角色 | `dsbit_admin_app`（LOGIN，非超级用户） | 仅 DML，无 DDL；密码未来通过 `\password` 等 out-of-band 设置，不写入仓库 |
| 只读/复核角色 | `dsbit_admin_ro`（LOGIN，仅 SELECT） | 供复核读取；不赋写权限 |
| 编码/区域 | `ENCODING='UTF8'`，`LC_COLLATE='C'`，`LC_CTYPE='C'`，`TEMPLATE=template0` | 与本机既有库 `UTF8/C/C` 一致；`C` 为确定性字节序比较，避免隐式大小写/重音合并；归一化在应用层处理 |
| 时间 | 全部 `timestamptz`，写入 UTC | 对应 Pydantic UTC datetime；会话 `SET LOCAL TIME ZONE 'UTC'` |
| 枚举表达 | `text + CHECK`，不使用 PG `ENUM` | 与 Python `str, Enum` 值一一对应，后续扩展避免 `ALTER TYPE` |

未来 Bootstrap 草案（**当前不执行**）：

```sql
-- 仅在未来 Owner 明确授权 CREATE ROLE / CREATE DATABASE 后，由受控本地 DBA 登录账户执行
-- （本地开发环境当前为 postgres；dsbit_admin_owner 为 NOLOGIN，不可作为 -U 登录）
CREATE ROLE dsbit_admin_owner NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT;
CREATE ROLE dsbit_admin_app LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT;
CREATE ROLE dsbit_admin_ro LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT;
-- 密码通过 \password 或安全通道设置，不写入 SQL/仓库
CREATE DATABASE dsbit_admin_local
  WITH OWNER = dsbit_admin_owner
       ENCODING = 'UTF8'
       LC_COLLATE = 'C'
       LC_CTYPE = 'C'
       TEMPLATE = template0;
GRANT CONNECT ON DATABASE dsbit_admin_local TO dsbit_admin_app, dsbit_admin_ro;

-- 未来 DDL 连接后必须先切换角色并验证：
-- SET ROLE dsbit_admin_owner;
-- SELECT current_user, session_user;  -- current_user=dsbit_admin_owner; session_user=受控 DBA 登录账户
```

说明：当前集群存在共享的 `icpdf_wp02_test`、`inquiry_agent`、`post163`、`tradeprocure`、`ytt`、`postgres` 等库；新建 `dsbit_admin_local` 不触碰任何既有数据库。未来 DDL 仅连接到 `dsbit_admin_local` 并在单一事务中执行。

## 3. 数据关系概览

```
users (独立)
documents 1 ─── N document_versions
documents.current_version_id ──> document_versions(version_id)  [DEFERRABLE FK]
document_versions 1 ─── N parser_runs
document_versions.current_parser_run_id ──> parser_runs(parser_run_id) [DEFERRABLE FK]
parser_runs 1 ─── 0..1 evidence_manifests (metadata reference only)
parser_runs.input_source_sha256 == document_versions.file_sha256 [composite FK]

products 1 ─── N product_identities
products.current_identity_id ──> product_identities(identity_id) [DEFERRABLE FK]
products 1 ─── N product_documents N ─── 1 documents
product_identities.source_document_id ──> documents(document_id) [nullable FK]
products 1 ─── N state_transitions / reviews / publications / integration_tasks
audit_events (append-only audit sink target)
idempotency_keys (idempotency payload store)
schema_migrations (migration ledger; owner-managed)
```

关系设计要点：
- **文档-版本**：沿用现有 `DocumentRecord.versions` 一文档多版本模型，版本表独立化；`current_version_id` 通过 `(document_id, version_id)` 复合外键保证当前版本属于同一文档，延迟到事务提交校验。
- **原始 PDF**：`document_versions.source_file` 保存相对工作区的路径（如 `source_pdfs/PDF-001_....pdf`），`file_sha256` 保存原始 PDF 的 SHA-256（即目标 `source_sha256`），`source_file_size_bytes` 记录字节数；不存储 PDF 二进制内容，Admin 不暴露上传/下载端点。
- **Parser Run**：`parser_runs` 记录每次 Stage B-1 运行（允许同版本多次重试）；`document_versions.current_parser_run_id` 指向当前 Run，使目标字段 `parser_run_id` 可直接通过视图取得；`parser_runs.input_source_sha256` 与版本 `file_sha256` 做复合外键，保证 Run 输入 PDF 哈希与登记版本一致。
- **Evidence**：`evidence_manifests` 每个 Parser Run 最多一行，仅存 `manifest_relpath`（指向外部 `evidence/evidence.json`）、SHA-256、`evidence_status`（`COMPLETE/PARTIAL`）、`evidence_count`、`candidate_count`、`missing_evidence_count`。不存 Evidence 文本/截图/内容，Admin 不新增 `/evidence`。
- **失败记录**：失败 Run 也写入 `parser_runs`（`run_status='FAILED'`、`failed_stage`、`error_code`、`error_message`），版本 `parse_status='FAILED'`；版本状态不强制 `VALID`，不插入静态 Mock 记录。

## 4. 表结构说明

### 4.1 文档与版本

#### `documents`
- 主键：`document_id text`
- 兼容字段：`title`（映射 target `document_name`）、`source_type`（映射 target `document_type`）、`current_version_id`、`created_by`、`created_at`、`updated_at`
- 增量字段：`data_origin text NOT NULL DEFAULT 'SYNTHETIC_TEST_DATA'`（CHECK 仅允许 `SYNTHETIC_TEST_DATA`/`REAL_BUSINESS_DATA`，本工单只用前者）、`synthetic_notice text`（如页面/内容中的合成测试声明说明）
- 约束：ID/title 非空；`(document_id, current_version_id)` 复合 FK 指向 `document_versions(document_id, version_id)`（`DEFERRABLE INITIALLY DEFERRED`，`ON DELETE RESTRICT`）

#### `document_versions`
- 主键：`version_id text`
- 兼容字段：`document_id`、`document_version`（映射 target `version_label`）、`file_sha256`（映射 target `source_sha256`）、`version_state`、`note`、`registered_at`（映射 target `created_at` 的版本时间）、`changed_at`、`changed_by`
- 增量字段：
  - `source_file text`（相对路径，可空以兼容旧记录）
  - `source_file_size_bytes bigint`
  - `parse_status text NOT NULL DEFAULT 'NOT_RUN' CHECK IN ('NOT_RUN','COMPLETED','FAILED')`
  - `qc_status text CHECK IN ('PASS','PASS_WITH_WARNINGS','FAIL')`（可空，失败前无 QC）
  - `evidence_count integer`（可空，>=0）
  - `current_parser_run_id text`（映射 target `parser_run_id`；复合 FK 指向 `parser_runs(version_id, parser_run_id)`，延迟校验）
- 唯一约束：`(document_id, document_version)`（与现有重复版本拒绝逻辑一致）、`(document_id, version_id)`（供文档当前版本复合 FK）、`(version_id, file_sha256)`（供 Parser Run 输入哈希复合 FK）
- 状态值 CHECK 与 `DocumentVersionState` 完全一致：`REGISTERED/VALID/SUPERSEDED/INVALIDATED/WITHDRAWN/ARCHIVED`

### 4.2 Parser Run 与 Evidence

#### `parser_runs`
- 主键：`parser_run_id text`（Stage B-1 Run ID，如 `b1-...`）
- FK：`version_id` 通过 `(version_id, input_source_sha256)` 引用 `document_versions(version_id, file_sha256)`（`ON DELETE RESTRICT`）
- 核心字段：`version_id`、`input_source_sha256`、`run_status`（`COMPLETED/FAILED`）、`failed_stage`（null 或 `raw/parse/domain/evidence/eval/parquet/duckdb`）、`qc_status`（`PASS/PASS_WITH_WARNINGS/FAIL` 或 null）、`parser_callable`、`parser_version`、`parser_implementation_commit`（40 位 commit；`55852f1...` 类）、`parser_fingerprint`、`parser_fingerprint_lf_normalized`、`requested_mpn`
- 计数：`page_count`、`table_count`、`candidate_count`、`evidence_count`、`quarantined_parameter_count`、`formal_parameter_count`（均允许 null/非负）
- 产物引用：`run_dir`、`run_manifest_relpath`、`run_manifest_sha256`、`parse_result_relpath`、`qc_report_relpath`（相对路径与 SHA；不存实际 JSON 大对象）
- 失败信息：`warnings jsonb`（数组）、`error_code`、`error_message`
- 时间：`started_at`、`finished_at`、`created_at`
- 说明：`requested_mpn` 仅作为合成文档解析上下文记录，**不创建或更新 ProductIdentity**；`formal_parameter_count` 如实记录 0，不能解释为解析失败，也不能虚报正式参数。

#### `evidence_manifests`
- 主键：`evidence_manifest_id text`
- `parser_run_id text NOT NULL UNIQUE` → `parser_runs(parser_run_id)`（`ON DELETE RESTRICT`，一 Run 最多一 manifest 摘要）
- `manifest_relpath`（如 `<run_dir>/evidence/evidence.json`）、`manifest_sha256`、`evidence_status`（`COMPLETE/PARTIAL`）、`evidence_count`、`candidate_count`、`missing_evidence_count`
- 约束：计数非负；`missing_evidence_count <= candidate_count`；不存 Evidence 内容/bbox/截图路径明细（这些外部文件保留在交付包 `evidence/` 和 Run 目录）。

### 4.3 现有 Admin 实体兼容表

| 表 | 对应 Pydantic 模型/组件 | 关键兼容点 |
|---|---|---|
| `users` | `AdminUser` | `roles text[]` CHECK 角色集合；保留 R3/R4 分离 CHECK；唯一 `username` |
| `products` | `Product` | `lifecycle_stage` L1–L9 CHECK；`row_version` 用于乐观锁；`last_publication_sync` CHECK；`current_identity_id` 延迟 FK |
| `product_identities` | `ProductIdentity` | 保留 `active`、`identity_state`、`product_business_key`、`source_document_id`；部分唯一索引维持 `CONFIRMED + active` 的 `(COALESCE(brand_norm,''), mpn_norm)` 唯一语义和 `product_business_key` 唯一 |
| `product_documents` | `ProductDocumentLink` | 唯一 `(product_id, document_id, relation_role)`；`PRIMARY` 必须非空 reason CHECK；不自动建 `PRIMARY` |
| `state_transitions` / `reviews` / `publications` | 对应记录模型 | 枚举值 CHECK；追加写入、`ON DELETE RESTRICT` 保留历史 |
| `integration_tasks` | `IntegrationTask` | 状态 CHECK；`attempt_count >= 0`；任务更新时间 |
| `audit_events` | `AuditEvent` / `AuditSink` | `before_values`/`after_values jsonb` 仅对象；应用角色只读/插入，不可更新/删除（append-only） |
| `idempotency_keys` | `AdminStore` 幂等存储 | `scope_key` 主键，`response_payload jsonb`；对应 `get_idempotent` / `put_idempotent` |
| `schema_migrations` | 迁移账本 | 仅迁移 owner 写入；记录迁移版本/描述/时间/执行者 |

### 4.4 视图（直接满足 T4 字段识别）

`v_document_version_trace`：每文档版本一行（经 LEFT JOIN 当前 Parser Run / Evidence manifest），字段包括：

- 文档：`document_id`、`document_name`（=`title`）、`document_type`（=`source_type`）、`data_origin`、`is_synthetic_test_data`、`synthetic_notice`、`document_created_at`、`document_updated_at`
- 版本/文件：`version_id`、`version_label`（=`document_version`）、`version_state`、`source_file`、`source_sha256`（=`file_sha256`）、`source_file_size_bytes`、`version_created_at`、`version_updated_at`
- Parser：`parser_run_id`（=`current_parser_run_id`）、`parse_status`、`qc_status`、`parser_version`、`parser_implementation_commit`、`requested_mpn`、`page_count`、`table_count`、`candidate_count`、`evidence_count`、`quarantined_parameter_count`、`formal_parameter_count`、`parser_run_status`、`failed_stage`、`run_dir`、`run_manifest_relpath`、`run_manifest_sha256`
- Evidence 元数据：`evidence_manifest_id`、`evidence_manifest_path`、`evidence_manifest_sha256`、`evidence_status`、`evidence_manifest_count`、`evidence_candidate_count`、`missing_evidence_count`

`v_parser_run_evidence`：Parser Run → 文档/版本/Evidence manifest 的核对视图，供 QC/复核查询；不含 Evidence 内容。

> 视图只读；不向 Admin 暴露 `/evidence` 路由。T4 目标字段 `document_name/document_type/source_sha256/version_label/parser_run_id/created_at` 通过该视图和 API 映射取得，不在 `documents`/`document_versions` 中创建重复列，避免模型漂移。

## 5. 与现有模型/API 的兼容性映射

| 现有 API/模型 | PostgreSQL 映射规则 |
|---|---|
| `DocumentRecord.versions` | 由 `documents` + 按 `document_id` 查询 `document_versions` 组装（按 `registered_at, version_id` 排序） |
| `DocumentRecord.current_version_id` | `documents.current_version_id`，复合 FK 约束同文档 |
| `DocumentVersion.version_id` / `document_version` / `file_sha256` / `version_state` / `note` / `registered_at` / `changed_at` / `changed_by` | 同名字段直接映射；`file_sha256` 即 target `source_sha256` |
| `DocumentRegisterRequest` | 现有字段全部保留；可选新增 `source_file`, `source_file_size_bytes`, `data_origin`, `synthetic_notice`, `parse_status`, `qc_status`, `evidence_count`, `current_parser_run_id`（默认为空/NOT_RUN），旧请求不受影响 |
| `GET /api/documents` | 返回结构仍为 `{total, items: [DocumentRecord...]}`；`items` 内版本对象可多出可选追溯字段（Pydantic 新增字段带默认值） |
| `POST /api/documents` | 现有行为（版本初始 `REGISTERED/VALID`、重复指纹提示、409 重号）保持不变；额外字段与审计在同一事务 |
| `POST /api/documents/{id}/versions` | 保持唯一版本号/当前版本/可选 supersede 语义；新增追溯字段写入 |
| 文档状态流转 | 保持现有转换矩阵、原因必填、撤回角色检查；不改 `Product` 生命周期 |
| 重复指纹查询 | 通过 `document_versions_file_sha256_idx` 支持现有跨文档同指纹提示 |
| `AdminStore.save_all` | PG 适配器用单事务实现；异常回滚；注意现有内存实现快照包含 products/identities/documents/links/transitions/reviews/publications/tasks，PG 实现应覆盖同等写入集合及 users/audit 的对应路径 |
| 乐观锁 `Product.row_version` | `UPDATE ... WHERE product_id=$1 AND row_version=$2`，影响行数 0 时映射 `STALE_VERSION` |
| 幂等 `get_idempotent/put_idempotent` | `idempotency_keys` upsert/查询；事务内与业务写入一致 |
| Audit | `audit_events` append-only；敏感字段脱敏仍由现有 `audit.py` 负责；数据库不得降低脱敏要求 |

## 6. 权限与隔离设计

- 数据库 `dsbit_admin_local` 与角色 `dsbit_admin_owner/app/ro` 均为新建独立对象；不修改既有 `icpdf_wp02_test`、`icpdf_wp02_test_role` 等其他项目对象。
- `dsbit_admin_app`：
  - `USAGE` on schema `dsbit_admin`；
  - 对初始 13 张普通业务表（`users`、`documents`、`document_versions`、`parser_runs`、`evidence_manifests`、`products`、`product_identities`、`product_documents`、`state_transitions`、`reviews`、`publications`、`integration_tasks`、`idempotency_keys`）显式授予 `SELECT/INSERT/UPDATE/DELETE`；不向视图授予写权限；
  - `audit_events` 仅 `SELECT/INSERT`（禁止 UPDATE/DELETE）；
  - `schema_migrations` 仅 `SELECT`；
  - 无 `CREATE` on schema/database，无角色管理，无超级用户。
- `dsbit_admin_ro`：schema `USAGE` + 所有表/视图 `SELECT`；不赋写权限。
- `PUBLIC` 从 schema 撤销全部权限；`ALTER DEFAULT PRIVILEGES` 对 `dsbit_admin_owner` 未来创建的表仅默认授予 `dsbit_admin_app`/`dsbit_admin_ro` `SELECT`，不默认授予 `INSERT/UPDATE/DELETE`。后续每个前向迁移必须显式给普通业务表授予 `dsbit_admin_app` 所需 DML；未来审计表保持 `SELECT/INSERT`、迁移账本保持 `SELECT`，避免 `audit_events` 或 `schema_migrations` 类对象继承写权限。
- DDL 执行身份：`dsbit_admin_owner` 为 `NOLOGIN`，不能直接作为登录账户；未来由受控本地 DBA 登录账户（本地开发环境为 `postgres`）连接 `dsbit_admin_local`，执行 `SET ROLE dsbit_admin_owner;`，核对 `session_user` 为 DBA 登录、`current_user` 为 `dsbit_admin_owner` 后再执行 DDL，并验证所有对象 owner 为 `dsbit_admin_owner`。Admin 应用运行时始终只使用 `dsbit_admin_app`，不使用 DBA 或 owner 账户。
- 数据库名与 host 白名单将在未来 Admin 配置层校验（仅 loopback + `dsbit_admin_local`），防止误连其他库/生产。
- 本地集群当前 loopback `trust`、`ssl=off` 的现状在方案风险中披露；本设计不尝试修改集群认证配置（未授权）。

## 7. 关键不变量与验证查询（供未来迁移/验收使用，T1 不执行）

1. 每个 `document_versions` 的 `file_sha256` 符合 `^[0-9a-f]{64}$`。
2. `documents.current_version_id` 若不为空，必须指向同 `document_id` 的版本。
3. `document_versions.current_parser_run_id` 若不为空，必须指向同 `version_id` 的 `parser_runs`。
4. 每个 `parser_runs` 的 `input_source_sha256` 必须等于所属版本的 `file_sha256`（复合 FK 保证）。
5. `evidence_manifests.parser_run_id` 唯一；`missing_evidence_count <= candidate_count`。
6. 目标 10 文档验证（未来 T4 后）：
   - `SELECT COUNT(*) FROM dsbit_admin.documents WHERE data_origin='SYNTHETIC_TEST_DATA'` 与实际登记数一致；
   - `SELECT COUNT(*) FROM dsbit_admin.document_versions WHERE file_sha256 IS NOT NULL` 与 `source_manifest.json` 对照；
   - `SELECT COUNT(*) FROM dsbit_admin.parser_runs` 与成功/失败记录总数一致；
   - `v_document_version_trace` 每份文档至少一行；失败文档 `parse_status='FAILED'` 且 `parser_run_status='FAILED'`；
   - 每个成功 Run 的 `evidence_manifests` 与外部 `evidence.json` 的 SHA/count 一致。

## 8. 待 Reviewer / Owner 关注的设计决策

1. **DB/角色命名**：建议 `dsbit_admin_local` / `dsbit_admin_owner` / `dsbit_admin_app` / `dsbit_admin_ro`；当前均不存在，需未来授权创建。
2. **增量字段**：把文档追溯字段放在 `document_versions` + `parser_runs` + `evidence_manifests`，`documents` 仅加来源/声明字段；通过视图暴露目标字段，避免重复冗余列。
3. **全量 AdminStore 兼容**：DDL 草案包含现有 Admin 所有实体表（而非仅文档表），以便未来完整从内存切换到 PG；本工单 T2–T6 只使用文档/版本/Parser/Evidence 相关表，不创建产品主档数据。
4. **不把 Evidence 内容入库**：保持 Admin 既有“无 `/evidence`、无 Evidence 内容”边界；Evidence 原件/截图在交付包 `evidence/` 与 Run 目录，由数据库引用 manifest 路径和哈希。
5. **未执行事项**：所有 DDL、数据库创建、角色创建、备份/恢复演练均未在 T1 执行，需另行授权。