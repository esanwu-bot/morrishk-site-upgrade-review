# Reviewer Request — WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01 Layer 1 DB Infrastructure

- 提交日期：2026-12-28
- 工单：`WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01`
- 授权范围：Owner 已接受 T1（`797fc2a22f397457f42d7cfcefbfe825eba531cc` + R9 修订 `5b67ffbcfa0dc32a5fa8600c769bcf2d371db086`），并选择“先实施 1：数据库基础设施”。
- Layer 1 范围：创建 `dsbit_admin_local` 与三个角色，执行已复核的 PostgreSQL DDL。
- 审核仓库分支：`review/20261228-wo-dsb-admin-pdf-10-documents-ingestion-01-layer1-db-infrastructure`
- 父提交：`5b67ffbcfa0dc32a5fa8600c769bcf2d371db086`
- 本分支固定提交：HEAD（提交信息：`docs(review): submit WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01 Layer 1 DB infrastructure packet`）

## 1. 固定审核材料

目录：

`reviewer_packets/20261228_WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01-LAYER1-DB-INFRASTRUCTURE/`

包含：

- `LAYER1_IMPLEMENTATION_REPORT.md`
- `SHA256SUMS.txt`（10 个内容对象）
- `SHA256SUMS_VERIFICATION.txt`（生成时本地校验记录，不在 10 项清单内）
- `.gitattributes`（`* -text`，保持字节不被 Git 规范化）
- `migration/bootstrap_roles_and_database.sql`
- `migration/0001_dsbit_admin_schema.sql`
- `evidence/01_pre_state.txt`
- `evidence/02_bootstrap_roles_and_database.log`
- `evidence/03_ddl_execution.log`
- `evidence/04_post_verification.sql`
- `evidence/04_post_verification.txt`
- `evidence/05_role_connectivity.txt`
- `evidence/06_backup_check.txt`

## 2. 备份与敏感材料说明

- 实施前共享集群备份保存在本地 `backup/pre_globals.sql`、`backup/pre_icpdf_wp02_test.dump`，**未纳入审核仓库**，避免传播其他项目角色定义或数据。
- `evidence/06_backup_check.txt` 提供 `pg_restore --list` 输出及两个备份文件的 SHA-256/大小，供核对备份完整性证据；审核方无法仅凭审核仓库读取本地备份原文，此项应标为未独立验证或依赖本机证据。
- 审核仓库不包含任何数据库密码或密码哈希；三个新角色均未设置密码。

## 3. 请独立复核的重点

1. **交付完整性与哈希**：核对包内文件是否齐全；从固定 Commit 读取 10 个清单对象并独立复算 SHA-256，与 `SHA256SUMS.txt` 逐项核对，不直接采信 `SHA256SUMS_VERIFICATION.txt`。
2. **数据库与角色**：核对报告/证据中的数据库属性（`dsbit_admin_local`、owner `dsbit_admin_owner`、UTF8/C/C、template0）、角色属性（`owner NOLOGIN`，`app/ro LOGIN`，均 `NOSUPERUSER/NOCREATEDB/NOCREATEROLE/NOINHERIT`）、角色无密码及连接身份记录。
3. **对象完整性与所有权**：核对 `migration/0001_dsbit_admin_schema.sql` 与 T1 R9 固定 DDL `4ef9f76d9bd67d9c630e139723e9362426bf8022b7d82a091b3fe434dcbeb126` 一致，以及 15 张表、2 个视图、41 个索引、非 owner 对象为 0 的验证记录。
4. **权限安全**：核对 app/ro、`audit_events`、`schema_migrations`、默认权限 `pg_default_acl` 是否符合设计，是否存在额外授权。
5. **迁移与备份**：确认 `schema_migrations` 为空已在报告中准确披露；核对备份检查证据及本地备份排除说明。
6. **范围合规**：核对仅执行 Layer 1，未修改 Admin 代码、未写入业务/产品/审计数据、未生成/解析 PDF、未连接生产或 S3。

## 4. 已知披露与边界

- 三个新角色无密码，依赖本地 loopback `trust`；`ssl=off` 未改变。
- `schema_migrations` 为 0 行：已复核 DDL 未包含迁移账本 `INSERT`，T1 设计注明需确认，本次未擅自写入。
- `evidence/01_pre_state.txt` 的 `pg_roles.rolpassword` 列为视图掩码值；实际无密码状态由 `evidence/04_post_verification.txt` 中 `pg_authid` 查询证实。
- 审核仓库只能提供交付物及当时证据；数据库实时状态、Admin 工作区未改动等运行时事实需结合本机只读查询另行核实，不能仅凭仓库独立证明。
- Layer 1 复核结论不代表 Layer 2（`PostgresAdminStore`、Admin 接入与测试）或任何后续阶段获授权；整体 10 PDF 工单仍为 `PROPOSED_NOT_APPROVED`，Stage B-1 仍冻结于 `55852f126d50971c67c42f0c2613ae585217adfd`。