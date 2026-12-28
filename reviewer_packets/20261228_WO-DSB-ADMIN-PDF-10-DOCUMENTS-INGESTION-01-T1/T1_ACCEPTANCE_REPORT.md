# T1 验收报告（只读审计与 PostgreSQL 16 数据库设计）

- 工单：`WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01`
- 整体工单状态：`PROPOSED_NOT_APPROVED`（**T1 不构成整个 10 PDF 工单签发**）
- 本次授权状态：
  - T1 只读审计：`AUTHORIZED`
  - T1 数据库设计：`AUTHORIZED`
  - PostgreSQL 16 技术选型：`OWNER_DECIDED`
  - DDL 执行 / 数据库创建 / 数据迁移 / Admin 代码修改 / PDF 生成与解析 / 本地 Admin 数据写入：`NOT_AUTHORIZED`
- 交付性质：**只读审计交付包 + 数据库设计草案**；未产生功能代码 Commit（Admin 代码修改未授权），未执行任何 SQL 写操作。

## 1. 交付物清单

本固定只读审计交付包位于：

`C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\reviewer_packets\20261228_WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01-T1\`

| 交付物 | 状态 | 说明 |
|---|---|---|
| `T1_READ_ONLY_AUDIT_REPORT.md` | 已生成 | Admin 内存模型/API/页面数据流、PostgreSQL 16 本地实例、现有数据库/角色/权限、数据关系与代码改造范围评估 |
| `POSTGRESQL_16_SCHEMA_DESIGN.md` | 已生成 | PostgreSQL 16 增量兼容模型、表/视图/约束/映射/权限/风险设计 |
| `POSTGRESQL_16_DDL_DRAFT.sql` | 已生成，**未执行** | 完整 DDL 草案（schema、表、约束、索引、视图、最小权限、注释）；文件头明确禁止在 T1 执行 |
| `MIGRATION_AND_ROLLBACK_PLAN.md` | 已生成，未执行 | 迁移阶段、授权门槛、备份/恢复、回滚策略、风险清单与未来验收项 |
| `T1_ACCEPTANCE_REPORT.md` | 本文件 | T1 范围核对、已核实事实、未执行事项、Reviewer 复核指引 |
| `evidence/01_admin_repo_baseline.txt` | 已生成 | Admin 仓库基线、干净状态、无 DB 驱动/无数据库文件、本地只读 health/OpenAPI |
| `evidence/02_postgresql_instance_readonly.txt` | 已生成 | PostgreSQL 16 服务/版本/配置/认证/数据库/角色/既有库目录的只读输出 |
| `evidence/03_stage_b1_freeze_check.txt` | 已生成 | Stage B-1 固定 Commit 与工作区干净检查 |
| `evidence/04_scope_compliance.txt` | 已生成 | 检查结束时 Admin/Stage B-1 状态、无 `dsbit_admin_local` 库/角色确认 |
| `SHA256SUMS.txt` | 已生成 | 本交付包固定哈希清单 |
| `SHA256SUMS_VERIFICATION.txt` | 已生成 | 独立复算校验记录 |

## 2. 授权范围逐项核对

| 授权工作项 | 是否执行 | 证据/结果 |
|---|---|---|
| 审计 Admin 当前内存数据模型、API 和页面数据流 | 是（只读） | 代码阅读与只读 grep；证据 01；T1 审计报告 §2 |
| 检查 PostgreSQL 16 本地实例、数据库现状、连接配置和权限，不写操作 | 是（只读） | `psql -w -X` + `PGOPTIONS=-c default_transaction_read_only=on`；会话 `transaction_read_only=on`；证据 02 |
| 梳理文档、版本、文件、Parser Run、Evidence 数据关系 | 是（只读） | T1 审计报告 §2–§4；Schema 设计 §3–§5 |
| 设计 PostgreSQL 16 增量兼容数据模型 | 是（设计） | `POSTGRESQL_16_SCHEMA_DESIGN.md`、`POSTGRESQL_16_DDL_DRAFT.sql` |
| 准备 DDL 草案、迁移方案、备份恢复方案及风险清单 | 是（草案） | `POSTGRESQL_16_DDL_DRAFT.sql`、`MIGRATION_AND_ROLLBACK_PLAN.md` |
| 评估 Admin 从内存存储转向 PG 持久化所需的代码改造范围 | 是（评估） | T1 审计报告 §5；未改任何代码 |
| T1 交付物五项 | 是 | 见 §1 |
| SQL 文件仅作为设计草案，不得执行 | 遵守 | 未执行 SQL 写语句；04 证据确认无 `dsbit_admin_local` 数据库/角色 |

## 3. 已核实事实摘要（不代替 Reviewer 独立复核）

1. **Admin 仓库基线**：
   - `E:\workspace\.scratch\dsbit-admin-03-dev`，分支 `feat/dsbit-admin-local-dev-wo03`
   - HEAD `2b4ae719bfc96aedb02633b51cf39a9570971331`；`git status --porcelain` 为空
   - 运行中 Admin：PID 15044，`python admin\run_local.py`，`http://127.0.0.1:8090`，`GET /api/health` 返回 `local-synthetic`
2. **Admin 当前实现**：
   - 文档/版本使用 Pydantic `DocumentRecord` / `DocumentVersion`，无独立数据库表；默认 `InMemoryAdminStore`；无 DB 驱动导入、无文件写操作；仓库无 `.db/.sqlite/.sqlite3/.duckdb` 运行时文件
   - 文档 API 为 `GET/POST /api/documents`、`POST /api/documents/{id}/versions`、`POST /api/documents/{id}/versions/{version_id}/state`；单页内联卡片展示，无独立详情页、无 `/evidence`
   - 当前无 `source_file`、`parser_run_id`、`parse_status`、`qc_status`、Evidence 引用字段
3. **PostgreSQL 16 本地实例**：
   - 服务 `postgresql-x64-16` 运行中；版本 `PostgreSQL 16.10`（64-bit，`server_version_num=160010`）
   - 监听 `127.0.0.1:5432` / `[::1]:5432`，`listen_addresses=localhost`，`ssl=off`，`password_encryption=scram-sha-256`
   - `pg_hba.conf` 对 loopback `all trust`（本地开发现状；已在审计报告披露风险）
   - 既有数据库：`icpdf_wp02_test`（owner `icpdf_wp02_test_role`，`product_read` schema 3 张表）、`inquiry_agent`、`post163`、`postgres`、`tradeprocure`、`ytt`，以及模板库；**无 `dsbit_admin_local` 或 `dsbit_admin` 数据库**
   - 既有角色：`postgres`（超级用户）、`icpdf_wp02_test_role`（可登录、非超级用户）、`tradeprocure_app`（NOLOGIN）及内置角色；**无 `dsbit_admin_*` 角色**
   - 未设置 `PG*` 环境变量，无 `pgpass.conf`/`.pgpass`/`pg_service.conf`；本次只读连接仅通过 loopback trust 以 `postgres` 查询系统目录，未读取既有业务表行数据
4. **Stage B-1 冻结基线**：
   - `E:\workspace\icpdf-extractor-stage-b1` HEAD `55852f126d50971c67c42f0c2613ae585217adfd`，工作区干净；未修改 Parser/Stage B-1；未重新运行解析
5. **设计结论**：
   - 建议使用独立 `dsbit_admin_local` 数据库 + `dsbit_admin` schema + 独立 owner/app/ro 角色；
   - 追加 `documents.data_origin/synthetic_notice`、`document_versions.source_file/parse_status/qc_status/evidence_count/current_parser_run_id`、`parser_runs`、`evidence_manifests` 及兼容现有所需实体表；
   - 通过 `v_document_version_trace` 视图暴露 T4 目标字段；不重复创建与现有模型冲突的列；
   - 不将 PDF/Evidence 内容存入数据库，不新增 `/evidence`；不创建产品主档。

## 4. 明确未执行的事项（重要披露）

- **未创建数据库**：未创建 `dsbit_admin_local`；未创建/修改任何 PostgreSQL 角色；未修改 `pg_hba.conf` 或 `postgresql.conf`。
- **未执行 DDL**：`POSTGRESQL_16_DDL_DRAFT.sql` 仅为设计文本，未用 `psql -f` 或任何方式执行；未创建 schema/表/视图/索引/权限。
- **未执行迁移、备份或恢复**：未运行 `pg_dump`/`pg_restore`/`createdb`/`dropdb`；未做恢复演练。
- **未修改 Admin 代码**：未编辑 `dsbit-admin-03-dev` 内任何文件；未安装 `psycopg` 等依赖；未重启 Admin 进程。
- **未生成 PDF、未启动解析**：未创建 10 份合成 PDF，未调用 Stage B-1，未写入任何 Run/Evidence/QC/Admin 数据。
- **未访问生产/S3/远程**：未连接生产/预发环境、未连接 S3、未推送远程或审核仓库、未启动 Stage B-2。
- **未执行产品主档写入**：未创建 `Product`/`ProductIdentity`/`global_product`，未创建产品-文档关联。
- **未登录/写入运行中的 Admin**：仅使用无副作用 GET health/OpenAPI；未调用登录 POST 或文档写 API；运行中内存状态未导出、未修改。

## 5. 限制与待决事项

1. 本交付物是 **T1 设计交付**，不构成 DDL 实施授权、数据库创建授权、Admin 代码改造授权或 10 PDF 工单签发。
2. DDL 草案未在 PostgreSQL 16 实例上执行语法/对象验证（因 DDL 执行未授权）；未来执行前需在授权环境按 `MIGRATION_AND_ROLLBACK_PLAN.md` 流程应用并校验。
3. 本机 PostgreSQL 为共享本地集群、loopback trust、无 SSL；该现状仅适用于本地隔离开发，不作为生产安全结论。
4. 现有运行中 Admin 为纯内存，无历史持久数据；本 T1 未读取其内存内容。未来若进入实施，10 份文档将作为新数据登记，不宣称从旧库迁移。
5. 数据库表/角色命名、是否在 DDL 首版包含全部 AdminStore 实体表、未来 Admin 驱动选型与测试库策略，均需 Reviewer/Owner 复核确认。

## 6. Reviewer 复核指引

1. 核对五个交付文件存在且 `SHA256SUMS.txt` 校验通过（见 `SHA256SUMS_VERIFICATION.txt`）。
2. 打开 `POSTGRESQL_16_DDL_DRAFT.sql`，仅做文本/设计审查；**不要执行**。
3. 核对 `evidence/01`–`04` 中只读命令输出与报告事实一致；可用只读 `psql` 查询复核当前数据库/角色列表（建议同样设置 `PGOPTIONS=-c default_transaction_read_only=on`）。
4. 核对 `git -C E:\workspace\.scratch\dsbit-admin-03-dev status --porcelain` 为空、HEAD 仍为 `2b4ae719bfc96aedb02633b51cf39a9570971331`；`git -C E:\workspace\icpdf-extractor-stage-b1 rev-parse HEAD` 仍为 `55852f126d50971c67c42f0c2613ae585217adfd` 且干净。
5. 检查 PostgreSQL 中不存在 `dsbit_admin_local` 数据库及 `dsbit_admin_*` 角色，确认 T1 未执行创库/DDL/角色操作。

## 7. T1 结论

T1 授权范围已完成：只读审计报告、PostgreSQL 16 schema 设计、DDL 草案、迁移/备份/回滚方案与验收报告齐备，所有操作未越过只读与设计边界。整体工单仍为 `PROPOSED_NOT_APPROVED`；等待 Reviewer 复核与 Owner 决定是否授权后续数据库创建、DDL 实施及 T2–T6。

## 8. R9 定向修订记录（T1-REVIEW-FIX-01）

针对 Reviewer 对固定提交 `797fc2a22f397457f42d7cfcefbfe825eba531cc` 提出的 R9（`dsbit_admin_owner` 为 `NOLOGIN` 但迁移步骤要求直接登录），本次仅做设计修订：

- 统一 DDL 预置条件、Schema 设计及迁移步骤：`dsbit_admin_owner` 保持 `NOLOGIN`，不得作为 `psql -U` 登录账户；由受控本地 DBA 登录账户（本地开发环境为 `postgres`）连接 `dsbit_admin_local`，先执行 `SET ROLE dsbit_admin_owner;`，核对 `current_user=dsbit_admin_owner`、`session_user=<受控DBA登录>`，再在单一事务执行 DDL，并校验所有对象 owner 为 `dsbit_admin_owner`。Admin 应用运行时始终只使用 `dsbit_admin_app`。
- 调整默认权限：`ALTER DEFAULT PRIVILEGES` 未来仅默认授予 `dsbit_admin_app`/`dsbit_admin_ro` `SELECT`，不默认授予 `INSERT/UPDATE/DELETE`；初始普通业务表由 DDL 显式授予 `dsbit_admin_app` 所需 DML，`audit_events` 保持仅 `SELECT/INSERT`，`schema_migrations` 保持仅 `SELECT`；后续前向迁移需显式授权普通业务表 DML，防止审计表或迁移账本继承写权限。
- 更新 `POSTGRESQL_16_DDL_DRAFT.sql`、`POSTGRESQL_16_SCHEMA_DESIGN.md`、`MIGRATION_AND_ROLLBACK_PLAN.md` 及本验收报告的定向修订说明，并重新生成 `SHA256SUMS.txt` 与 `SHA256SUMS_VERIFICATION.txt`。

本次修订未重跑 T1 只读审计、未创建数据库/角色、未执行 DDL 或迁移、未修改 Admin 代码、未生成或解析 PDF。整体授权边界不变，仍待 Reviewer 定向复核与 Owner 决定。