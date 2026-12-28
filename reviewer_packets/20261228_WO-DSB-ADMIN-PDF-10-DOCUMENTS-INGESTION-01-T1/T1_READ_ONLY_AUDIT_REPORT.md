# T1 只读审计报告：Ds Bit Admin 当前数据模型、API、页面与 PostgreSQL 16 现状

- 工单：`WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01`
- 整体工单状态：`PROPOSED_NOT_APPROVED`（未签发）
- 本次授权：`T1 只读审计及数据库设计`；PostgreSQL 16 技术选型为 `OWNER_DECIDED`
- 审计日期：2026-12-28
- 审计性质：**只读**。未修改 Admin 代码、未修改 Parser/Stage B-1、未创建数据库、未执行 DDL、未执行迁移、未生成 PDF、未调用解析、未写入本地 Admin 数据、未连接生产数据库或 S3、未远程推送。

## 1. 审计范围与方法

1. 只读检查 Ds Bit Admin 本地仓库：`E:\workspace\.scratch\dsbit-admin-03-dev`
   - 分支：`feat/dsbit-admin-local-dev-wo03`
   - HEAD：`2b4ae719bfc96aedb02633b51cf39a9570971331`
   - 工作区：`git status --porcelain` 为空（干净）
2. 只读检查运行中的 Admin：PID 15044，`python admin\run_local.py`，监听 `127.0.0.1:8090`；仅调用无副作用的 `GET /api/health` 与 `GET /api/openapi.json`。
3. 只读检查本地 PostgreSQL 16 实例：通过 `psql -w -X` 执行 `SELECT`/系统目录查询，会话显式设置 `PGOPTIONS='-c default_transaction_read_only=on'`，并复核 `current_setting('transaction_read_only') = on`；未执行任何 `INSERT/UPDATE/DELETE/CREATE/ALTER/DROP/GRANT/COPY/VACUUM/ANALYZE`；未读取既有业务表行数据（仅查询 `pg_database`、`pg_roles`、`pg_namespace`、`pg_tables` 等目录视图）。
4. 只读核对 Stage B-1 冻结基线：`E:\workspace\icpdf-extractor-stage-b1` 在 `55852f126d50971c67c42f0c2613ae585217adfd`，工作区干净；只读取既有 V101 `run_manifest.json` 字段，不运行解析。

原始只读证据：
- `evidence/01_admin_repo_baseline.txt`
- `evidence/02_postgresql_instance_readonly.txt`
- `evidence/03_stage_b1_freeze_check.txt`

## 2. Admin 当前现状

### 2.1 文档与版本模型

| 项目 | 现状 | 代码依据 |
|---|---|---|
| 数据库表/ORM | 无数据库表、无 ORM、无迁移、无 SQL/DDL | `admin/src/dsbit_admin/store.py:1-6`；`admin/README.md:15,81` |
| 文档模型 | Pydantic `DocumentRecord`：`document_id, title, source_type, versions[], current_version_id, created_by, created_at, updated_at` | `admin/src/dsbit_admin/models.py:344-352` |
| 版本模型 | Pydantic `DocumentVersion`：`version_id, document_version, file_sha256, version_state, note, registered_at, changed_at, changed_by`；版本内嵌于文档 `versions` 列表，没有独立版本表 | `admin/src/dsbit_admin/models.py:333-342` |
| 版本状态 | `REGISTERED / VALID / SUPERSEDED / INVALIDATED / WITHDRAWN / ARCHIVED` | `admin/src/dsbit_admin/enums.py:59-65` |
| 文档-版本关系 | 一个文档内嵌多个版本；`current_version_id` 指向当前版本；追加版本时更新 `current_version_id`；禁止重复 `document_version`；可选 `supersede_previous` 将旧 `VALID` 置为 `SUPERSEDED` | `admin/src/dsbit_admin/service.py:899-931` |
| 原始文件存储 | 无原始文件内容/blob 字段，无上传、无静态文件/下载端点；仅保存 `file_sha256` 指纹；页面用浏览器本地计算 SHA-256 后提交指纹 | `admin/src/dsbit_admin/models.py:6-7`；`admin/src/dsbit_admin/static/app.js:749-753,792-801` |
| Parser Run 关联 | 无 `parser_run_id`、`parse_status`、`parser_version`、`run_manifest` 字段；Admin 未调用 Stage B-1 | 对 `admin/src/dsbit_admin` 全量搜索无匹配；`app.py:381-410` 仅文档元数据接口 |
| Evidence 关联 | 无关联字段；Admin 模型不含 Evidence 内容；界面明确声明不提供 `/evidence` 或原始证据内容展示 | `admin/src/dsbit_admin/models.py:6`；`service.py:856`；`static/app.js:3,739`；`admin/README.md:69` |
| 当前持久化 | `InMemoryAdminStore` 纯内存；`run_local.py` 与 `create_admin_app` 默认创建内存 store；无 DB 驱动导入、无文件写操作；仓库内无 `.db/.sqlite/.sqlite3/.duckdb` 运行时文件；进程重启后数据丢失 | `admin/src/dsbit_admin/store.py:141-156`；`app.py:116,139`；`run_local.py:8-9,30-50` |
| Admin 依赖 | `fastapi>=0.115, pydantic>=2.7, PyJWT>=2.8,<3`；无 PostgreSQL 驱动 | `admin/pyproject.toml:10-14` |

### 2.2 文档 API 与页面数据流

- `GET /api/documents`：所有角色（`doc.read`）可读，返回 `{"total": N, "items": [DocumentRecord...]}`，无分页。
- `POST /api/documents`：仅 `R2` 产品管理员（`doc.manage`）可写；请求字段：`document_id, title, source_type, document_version, file_sha256, note, make_valid`；返回文档对象及 `duplicate_fingerprint_documents`。
- `POST /api/documents/{document_id}/versions`：追加版本，字段：`document_version, file_sha256, note, make_valid, supersede_previous`。
- `POST /api/documents/{document_id}/versions/{version_id}/state`：版本状态流转；`INVALIDATED`/`WITHDRAWN` 必须填写原因；`WITHDRAWN` 受角色与文档撤回联动规则约束。
- OpenAPI 实测文档管理路径：`/api/documents`、`/api/documents/{document_id}/versions`、`/api/documents/{document_id}/versions/{version_id}/state`；另存在 `/api/business-api/product-read/{document_id}`（Business API 适配器边界，不是文档管理页面接口）。
- `admin/src/dsbit_admin/static/app.js:733-841`：单页「文档与版本」渲染所有文档卡片及版本表；当前显示标题、`document_id`、`source_type`、版本号、`version_id`、SHA-256 前 16 位、版本状态、状态操作按钮和追加版本表单；**没有独立文档详情页**，也不显示原始 PDF 路径、Parser Run、解析状态或 Evidence。
- 文档模型和接口与产品生命周期/公开投影存在联动逻辑（文档失效/撤回归触发 `REEVALUATE_DOC` 任务），但本 T1 未执行任何产品、身份或文档写入。

### 2.3 T4 目标字段与现有模型映射

| T4 目标字段 | 当前模型对应 | 状态 |
|---|---|---|
| `document_id` | `DocumentRecord.document_id` | 已存在 |
| `document_name` | `DocumentRecord.title` | 已存在（名称不同，直接映射） |
| `document_type` | `DocumentRecord.source_type` | 已存在（默认 `DATASHEET_SYNTHETIC`） |
| `source_file` | 无 | **需新增**（建议版本级相对路径元数据） |
| `source_sha256` | `DocumentVersion.file_sha256` | 已存在 |
| `version_id` | `DocumentVersion.version_id` | 已存在 |
| `version_label` | `DocumentVersion.document_version` | 已存在 |
| `parser_run_id` | 无 | **需新增**（关联 Parser Run） |
| `parse_status` | 无（`version_state` 是文档可用性状态，不等于解析状态） | **需新增** |
| `created_at` | `DocumentRecord.created_at` / `DocumentVersion.registered_at` | 已存在 |
| 数据来源及合成测试标识 | 仅有 `source_type` 字符串；无显式合成来源字段 | 建议新增 `data_origin` 与 `synthetic_notice`（可选、默认合成） |

## 3. PostgreSQL 16 本地实例现状（只读实测）

### 3.1 服务与版本

| 项目 | 实测结果 |
|---|---|
| Windows 服务 | `postgresql-x64-16`，`Running`，`StartName=LocalSystem` |
| 服务命令 | `"D:\Program Files (x86)\PostgreSQL\16\bin\pg_ctl.exe" runservice -N "postgresql-x64-16" -D "D:\Program Files (x86)\PostgreSQL\16\data" -w` |
| 可执行文件 | `D:\Program Files (x86)\PostgreSQL\16\bin\postgres.exe` / `psql.exe` |
| 监听 | `127.0.0.1:5432`、`[::1]:5432`（PID 4996 postmaster） |
| 版本 | `PostgreSQL 16.10, compiled by Visual C++ build 1944, 64-bit`，`server_version_num=160010` |
| 字符集/区域 | `server_encoding=UTF8`，既有数据库均为 `UTF8` / `C` / `C`，locale provider `libc` |
| 关键配置 | `listen_addresses=localhost`（默认）、`port=5432`（默认）、`max_connections=100`、`ssl=off`、`password_encryption=scram-sha-256`、`data_directory=D:/Program Files (x86)/PostgreSQL/16/data` |
| 认证配置（pg_hba.conf 有效行） | `local all all trust`；`host all all 127.0.0.1/32 trust`；`host all all ::1/128 trust`；复制连接同样 trust |
| 连接配置 | 当前环境未设置 `PG*` 环境变量；`pgpass.conf` / `.pgpass` / `pg_service.conf` 均不存在；通过本机 loopback trust 以 `postgres` 只读连接成功；`PGPASSWORD` 未提供 |
| 网络 | 仅 loopback 监听；无外部监听证据；SSL 关闭 |

> 安全边界说明：当前本地集群对 loopback 的 `all trust` 配置仅适合隔离本地开发；不能将本机端口暴露到非受信网络，也不代表生产认证/传输安全已满足。

### 3.2 现有数据库与角色（只读）

- 数据库共 6 个非模板库：
  - `icpdf_wp02_test`（owner `icpdf_wp02_test_role`，8172 kB，UTF8/C/C；schema `product_read` 下有既有 3 张表 `pending_product_records`、`product_documents`、`product_identities`）
  - `inquiry_agent`（owner `postgres`，11 MB）
  - `post163`（owner `postgres`，9081 kB）
  - `postgres`（owner `postgres`，8332 kB）
  - `tradeprocure`（owner `postgres`，97 MB）
  - `ytt`（owner `postgres`，11 MB）
  - 模板库：`template0`、`template1`
- **不存在**名为 `dsbit_admin_local` 或 `dsbit_admin` 的数据库；现有角色中也没有 `dsbit_admin_owner`、`dsbit_admin_app`、`dsbit_admin_ro`。
- 现有角色要点：
  - `postgres`：`rolsuper=true`、`rolcreaterole=true`、`rolcreatedb=true`、可登录
  - `icpdf_wp02_test_role`：可登录、非超级用户、无建库/建角色权限；是 `icpdf_wp02_test` 的 owner
  - `tradeprocure_app`：`rolcanlogin=false`
  - 其余为 PostgreSQL 内置角色（`pg_*`）
- 结论：本机已有与其他项目共享的 PostgreSQL 16 集群。**不得复用 `icpdf_wp02_test` 作为 Admin 数据库，也不得修改既有数据库表/角色**；T1 仅做设计，建议未来授权后使用独立数据库 `dsbit_admin_local` 与独立角色，保持与既有库隔离。

## 4. 数据关系审计结论

1. **现有 Admin 的文档闭环不完整**：
   - 文档/版本只能登记 `document_id/title/source_type/version/SHA-256/状态`，无法记录原始 PDF 路径、Parser Run、解析状态和 Evidence 引用；
   - 当前无持久化数据库，仅内存 store；无法满足“实际持久化”和进程重启后仍在；
   - 当前无独立详情页，仅单页内联卡片。
2. **T3 已有可复用的 Stage B-1 输出**：
   - `run_manifest.json` 提供 `run_id`、`document_sha256`、`source_sha256`、`parser_run_id`、`parser_version`、`implementation_commit`、`run_status`、`qc_status`、`page_count/table_count/candidate_count/evidence_count/quarantined_parameter_count/formal_parameter_count`；
   - `input/raw_manifest.json` 提供原始文件名、路径、大小、SHA；
   - `parse_result.json`、`domain_result.json`、`evidence.json`、`qc_report.json`、`duckdb_verification.json` 提供各阶段状态与计数；
   - 这些字段足够写入 PostgreSQL 的 `documents / document_versions / parser_runs / evidence_manifests`，无需修改 Stage B-1 冻结基线。
3. **产品主档边界保持**：
   - 本工单核心是文档数据闭环，不创建 `Product`、`ProductIdentity`、`global_product`；
   - 不将 `quarantined` 参数升级为正式参数；
   - 不自动建立 `product_documents` 关联；数据库设计中保留 `products` 等既有表以保持 AdminStore 完整迁移路径，但本次 T1 不写入任何产品数据。

## 5. Admin 从内存转向 PostgreSQL 16 的代码改造范围评估

以下为**评估结论，未修改任何文件**：

| 模块/文件 | 改造需求 | 风险/备注 |
|---|---|---|
| `admin/src/dsbit_admin/store.py` | 新增 `PostgresAdminStore(AdminStore)` 实现（基于 `psycopg` 3.x 或等价本地驱动），覆盖 `AdminStore` 全部抽象方法；事务化实现 `save_all`、乐观锁 `save_product(expected_version)`、冲突映射（`ConflictError`）和不可变历史追加；保留 `InMemoryAdminStore` 供单测/无 DSN 回退 | 代码改造量最大；不能只实现文档方法而让其他接口失效 |
| `admin/src/dsbit_admin/models.py` | `DocumentRecord` 增加可选 `data_origin`、`synthetic_notice`；`DocumentVersion` 增加可选 `source_file`、`source_file_size_bytes`、`parse_status`、`qc_status`、`evidence_count`、`current_parser_run_id`；`DocumentRegisterRequest`/版本创建请求增加对应可选字段；保持 `extra="forbid"` 语义，旧请求默认值不变 | 需回归全部 W1–W8 测试，确认响应字段新增不破坏既有断言 |
| `admin/src/dsbit_admin/config.py` | 增加 PostgreSQL DSN/存储后端配置；仅允许 `127.0.0.1`/`localhost`/`::1` + 数据库名 `dsbit_admin_local` 的白名单校验，缺失/非法配置 fail-closed；默认仍可为内存模式以保持旧测试 | 禁止默认连接生产/远程 DB；禁止在日志打印 DSN 密码 |
| `admin/run_local.py` | 启动时根据显式本地 DSN 选择 `PostgresAdminStore`，否则 `InMemoryAdminStore`；启动时输出存储后端（不打印凭据）；可增加本地数据目录/存储状态检查 | 当前运行进程在未授权前不得重启/改变行为 |
| `admin/src/dsbit_admin/service.py` | 文档登记/追加版本/状态流转写入新增追溯字段；`register_document`、`add_document_version`、`change_document_version_state` 等跨表操作用单事务；审计与文档写入同事务或明确失败策略；保持 W5 状态机、指纹重复提示、不自动 PRIMARY、不自动产品关联 | 不改变现有文档生命周期语义；版本 `VALID` 与 `parse_status` 不混用 |
| `admin/src/dsbit_admin/app.py` | 若沿用单页，`GET /api/documents` 直接返回扩展字段即可；可选新增只读 `GET /api/documents/{document_id}` 供详情核验，但不强制；绝不新增 `/evidence` | API 兼容性由现有测试 + 新增 PG 集成测试覆盖 |
| `admin/src/dsbit_admin/static/app.js` | 文档卡片显示 `source_file`（路径）、`parser_run_id`、`parse_status`、`qc_status`、`evidence_count` 等；不展示 Evidence 原文、不提供文件上传或证据接口 | 需避免 XSS（继续使用 `esc`）；无详情页时可保持单页 |
| `admin/pyproject.toml` | 增加本地 PostgreSQL 驱动（建议可选组 `postgres = ["psycopg[binary]>=3.2"]`）；不改核心依赖或仅在获授权实施时加入 | 当前环境未检查/安装该依赖；不得在 T1 安装或连接 |
| `admin/tests/` | 保留现有内存单测；新增 PG 适配器集成测试（DDL 临时库/独立测试库）、重启持久化、约束/冲突、文档版本/解析状态/证据引用测试 | 需要未来单独授权测试库创建与写入 |
| `admin/README.md` / 配置文档 | 更新存储架构、启动方式、备份/恢复说明与安全边界 | 文档更新属未来实施任务 |

**预计需要修改的文件集合**：`store.py`、`models.py`、`config.py`、`run_local.py`、`service.py`、`app.py`（可选）、`static/app.js`、`pyproject.toml`、相关测试与 README；**Stage B-1 worktree 与 Parser 源码不在修改范围内**。

## 6. T1 结论与后续门槛

1. 只读审计完成：Admin 当前为纯内存、无数据库实现；PostgreSQL 16.10 本地集群可用，但当前无 Admin 专用数据库/角色；既有 `icpdf_wp02_test` 等库必须保持不动。
2. 数据库设计草案见 `POSTGRESQL_16_SCHEMA_DESIGN.md` 和 `POSTGRESQL_16_DDL_DRAFT.sql`（未执行）。
3. 迁移、备份和回滚方案见 `MIGRATION_AND_ROLLBACK_PLAN.md`；本 T1 未执行任何数据库创建、DDL、迁移、备份或恢复操作。
4. T1 验收对照见 `T1_ACCEPTANCE_REPORT.md`。
5. 下一步需由 Owner 对 T1 交付物复核后，另行明确授权：是否创建 `dsbit_admin_local`、执行 DDL、实现 Admin PostgreSQL 适配与代码改造，以及是否进入 T2–T6；当前不构成整个 10 PDF 工单签发。