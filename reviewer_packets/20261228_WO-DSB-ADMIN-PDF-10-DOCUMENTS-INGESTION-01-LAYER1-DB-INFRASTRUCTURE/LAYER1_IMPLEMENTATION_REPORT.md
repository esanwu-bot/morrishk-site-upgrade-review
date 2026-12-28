# Layer 1 数据库基础设施实施报告

- 工单：`WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01`
- 授权依据：Owner 接受 T1（固定提交 `797fc2a22f397457f42d7cfcefbfe825eba531cc`、R9 修订固定提交 `5b67ffbcfa0dc32a5fa8600c769bcf2d371db086`），并选择“先实施 1：数据库基础设施”。
- 实施范围：仅创建 `dsbit_admin_local` 与三个角色，执行已复核的 PostgreSQL DDL。
- 未授权/未执行：Admin 持久化代码改造、Admin 接入、PDF 生成/导入/解析、T2–T6、S3、生产部署、Stage B-2、远程推送。

## 1. 实施前基线与备份

- PostgreSQL 16.10 本地服务 `postgresql-x64-16` 运行中；连接 `127.0.0.1:5432`，使用受控本地 DBA 登录 `postgres`。
- 实施前确认 `dsbit_admin_local` 数据库与 `dsbit_admin_*` 角色均不存在（`evidence/01_pre_state.txt`）。
- 实施前完成共享集群保护备份（保存于本地 `backup/`，不提交远程仓库）：
  - `backup/pre_globals.sql`，816 B，SHA-256 `b642d5cd7330f005dd53c3235a6dbbfab38355406b1cb17103884343bcb1b43e`
  - `backup/pre_icpdf_wp02_test.dump`，10,069 B，SHA-256 `67ae08eec73a0af78079750a0d444627593a5324014e1eb6372d028cb81daff6`
  - `pg_restore --list` 可读取备份目录（`evidence/06_backup_check.txt`）。
- 说明：`evidence/01_pre_state.txt` 中 `pg_roles.rolpassword` 为 PostgreSQL 视图掩码值；新角色是否无密码在 `evidence/04_post_verification.txt` 中通过 `pg_authid` 复核。

## 2. 数据库与角色创建

执行 `migration/bootstrap_roles_and_database.sql`（psql exit 0，`evidence/02_bootstrap_roles_and_database.log`）：

- `dsbit_admin_owner`：`NOLOGIN`、`NOSUPERUSER`、`NOCREATEDB`、`NOCREATEROLE`、`NOINHERIT`；无密码。
- `dsbit_admin_app`：`LOGIN`、`NOSUPERUSER`、`NOCREATEDB`、`NOCREATEROLE`、`NOINHERIT`；无密码。
- `dsbit_admin_ro`：`LOGIN`、`NOSUPERUSER`、`NOCREATEDB`、`NOCREATEROLE`、`NOINHERIT`；无密码。
- `dsbit_admin_local`：owner `dsbit_admin_owner`，`ENCODING='UTF8'`，`LC_COLLATE='C'`，`LC_CTYPE='C'`，`TEMPLATE=template0`。
- 已执行 `GRANT CONNECT ON DATABASE dsbit_admin_local TO dsbit_admin_app, dsbit_admin_ro`。
- 未设置密码；当前本地 `pg_hba.conf` 仍为 loopback `trust`，`ssl=off`（未修改集群认证配置）。后续在切换认证方式或 Admin 适配器配置前，需另行以安全通道设置 app/ro 密码，且不得写入仓库或证据。

## 3. DDL 执行

- 从审核仓库固定提交 `5b67ffbcfa0dc32a5fa8600c769bcf2d371db086` 提取已复核 DDL 到 `migration/0001_dsbit_admin_schema.sql`，字节 SHA-256 为 `4ef9f76d9bd67d9c630e139723e9362426bf8022b7d82a091b3fe434dcbeb126`，与固定提交内 `POSTGRESQL_16_DDL_DRAFT.sql` 一致。
- 以 DBA 登录 `postgres` 连接 `dsbit_admin_local`，先执行 `SET ROLE dsbit_admin_owner;` 并核对身份：
  - `effective_user = dsbit_admin_owner`
  - `login_user = postgres`
  - `db = dsbit_admin_local`
  - `tx_ro = off`（仅本次获授权 DDL 窗口）
- 执行 `psql -v ON_ERROR_STOP=1 -c "SET ROLE dsbit_admin_owner;" -f 0001_dsbit_admin_schema.sql`，exit code 0，DDL 单一事务 `COMMIT`（`evidence/03_ddl_execution.log`）。
- DDL 文件仍保留“DESIGN ONLY / 禁止 T1 执行”的原始文本；本次执行依据 Owner 对 Layer 1 的单独授权，未改动已复核 DDL 文本及审核仓库固定提交。

## 4. 实施后只读验证（`evidence/04_post_verification.txt`）

- **对象数量与所有权**：
  - 表：15 张（`users`、`documents`、`document_versions`、`parser_runs`、`evidence_manifests`、`products`、`product_identities`、`product_documents`、`state_transitions`、`reviews`、`publications`、`integration_tasks`、`audit_events`、`idempotency_keys`、`schema_migrations`）
  - 视图：2 个（`v_document_version_trace`、`v_parser_run_evidence`）
  - 索引：41 个
  - 表/视图/索引 owner 全部为 `dsbit_admin_owner`；`non_owner_objects = 0`
- **权限矩阵**：
  - `dsbit_admin_app`：schema `USAGE=true`、`CREATE=false`；数据库 `CREATE=false`；`documents` 的 `SELECT/INSERT/UPDATE/DELETE` 均为 true。
  - `audit_events`：app `SELECT=true`、`INSERT=true`、`UPDATE=false`、`DELETE=false`。
  - `schema_migrations`：app `SELECT=true`、`INSERT=false`、`UPDATE=false`、`DELETE=false`。
  - `dsbit_admin_ro`：schema `USAGE=true`、`CREATE=false`；`documents SELECT=true`、`INSERT=false`；`audit_events SELECT=true`、`INSERT=false`。
  - 默认权限：`{dsbit_admin_app=r/dsbit_admin_owner,dsbit_admin_ro=r/dsbit_admin_owner}`（仅 `SELECT`，无默认 DML）。
- **角色连通性（只读事务）**：
  - `dsbit_admin_app` 与 `dsbit_admin_ro` 均成功登录 `dsbit_admin_local` 并执行只读 `SELECT`（`transaction_read_only=on`，`evidence/05_role_connectivity.txt`）。
  - `documents` 行数 0；`v_document_version_trace` 行数 0；`v_parser_run_evidence` 行数 0。
- **既有数据库**：`pg_database` 列表仅新增 `dsbit_admin_local`；`icpdf_wp02_test` 等既有库 owner 与列表保持原状，未向既有库写入或修改对象。

## 5. 披露与待确认事项

1. `schema_migrations` 当前行数为 0：已复核 DDL 草案未包含迁移账本 `INSERT`，T1 文档注明“手工同事务插入需设计确认”。本次未擅自插入账本记录；如需登记 `0001_dsbit_admin_schema`，需确认版本/描述/`applied_by` 字段后另行执行。
2. `dsbit_admin_app` / `dsbit_admin_ro` 当前无密码，仅依赖本地 loopback `trust` 连接；该现状仅适用于本地隔离开发。切换 `pg_hba` 或进入 Layer 2 前应另行设置密码并安全保存。
3. 本地 `pg_hba.conf` 的 loopback `trust` 与 `ssl=off` 未改变；继续作为本地安全风险披露，不属于生产安全配置。
4. 未执行 Layer 2（`PostgresAdminStore`、Admin 接入与测试）、未生成或解析 10 份 PDF、未写入任何业务文档/产品/审计数据；等待 Owner 单独授权下一层。
5. 共享集群备份位于本地 `backup/`，可能包含其他项目历史数据与角色定义；不得提交到审核仓库或公开位置。

## 6. 证据文件

- `migration/bootstrap_roles_and_database.sql`
- `migration/0001_dsbit_admin_schema.sql`
- `evidence/01_pre_state.txt`
- `evidence/02_bootstrap_roles_and_database.log`
- `evidence/03_ddl_execution.log`
- `evidence/04_post_verification.sql`
- `evidence/04_post_verification.txt`
- `evidence/05_role_connectivity.txt`
- `evidence/06_backup_check.txt`
- `backup/pre_globals.sql`（本地受控，不推送）
- `backup/pre_icpdf_wp02_test.dump`（本地受控，不推送）