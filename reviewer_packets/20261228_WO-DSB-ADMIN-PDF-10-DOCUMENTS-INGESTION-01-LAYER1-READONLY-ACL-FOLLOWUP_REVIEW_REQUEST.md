# Reviewer Request — WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01 Layer 1 Read-Only ACL Follow-up (v2 Offline Draft)

- 提交日期：2026-12-28
- 工单：`WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01`
- 补充核查任务：`WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01-LAYER1-READONLY-ACL-FOLLOWUP`
- 任务状态：`PROPOSED_NOT_APPROVED`（仅离线准备修订版，未连接 PostgreSQL、未执行 SQL、未修改数据库或配置）
- 审核仓库分支：`review/20261228-wo-dsb-admin-pdf-10-documents-ingestion-01-layer1-readonly-acl-followup`
- 父提交 / 基线：`5f6f6090f0ce479480d41a082c10302c8899d296`（Layer 1 审核包固定提交，本分支不修改该提交）
- 本次包目录：

`reviewer_packets/20261228_WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01-LAYER1-READONLY-ACL-FOLLOWUP/`

## 1. 固定审核材料

包含：

- `WO-DSB-ADMIN-PDF-10-LAYER1-READONLY-ACL-FOLLOWUP-v2.sql`
- `SHA256SUMS-WO-DSB-ADMIN-PDF-10-LAYER1-READONLY-ACL-FOLLOWUP-v2.txt`
- `REVISION_NOTES_AND_STATIC_CHECK_v2.md`
- `.gitattributes`（`* -text`，保持文件字节不被 Git 规范化）

文件哈希（离线本地计算，等待 Reviewer 从固定提交独立复算）：

- SQL v2：`a5e6eafc6a30109decf36c66ac2f6366b7b60eb3248a2e6882e0d2c7ad1c7c24`（14,566 字节，382 行）
- 清单文件：`59343b45a2406cb4dfb60328cf2e7c62683f8a2952bdf56d9d8e76b00cff8e8f`

原 v1 离线草案未被修改，也未作为本包执行版本：SQL SHA-256 `36151252b7983632b3ea0816b21133d1ef7f8576d72f7c6049a814b8fbff5301`。

## 2. v2 修订对应 Reviewer 建议

1. **PUBLIC 数据库权限**：保留 `aclexplode(COALESCE(datacl, acldefault('d', datdba)))`，用 `grantee_oid = 0` / `is_public` 识别 `PUBLIC`，未将 `'public'` 作为普通角色传给 `has_database_privilege()`。
2. **角色密码状态**：新增 DBA 只读小节 2b，仅查询并输出 `password_is_null` 布尔值，不选择或输出密码字段值/哈希；该查询依赖 DBA/superuser 对 `pg_authid` 的读取权限。
3. **app / ro schema 权限**：新增对 `dsbit_admin` 与 `public` schema 的 `has_schema_privilege()` `USAGE` / `CREATE` 检查。
4. **对象权限范围**：新增 `dsbit_admin` schema 对象汇总（含表、视图、序列、索引及非预期 owner 计数），详细表/视图/序列/特殊对象 ACL 与有效权限查询限定到 `dsbit_admin`。
5. **ACL 来源**：数据库、schema、对象及特殊对象查询增加 `acl_source`，区分 `stored_acl`、`implicit_default_acl`，默认权限显式标为 `pg_default_acl`。
6. **独立本机只读核查项**：`pg_hba.conf`、`postgresql.conf`、SSL 配置和本机备份文件在 SQL 头部明确列为 SQL 之外的本机只读核查，不宣称 SQL 已覆盖。

## 3. 请独立复核的重点

1. **固定提交与哈希**：从本分支固定 Commit 读取文件，独立复算 SQL v2 的 SHA-256 并与清单比对。
2. **只读属性**：确认 SQL 不含写入、DDL、DML、权限授予/撤销、角色创建或配置修改；确认 `BEGIN TRANSACTION READ ONLY`、数据库名断言、`ON_ERROR_STOP` 和最终 `ROLLBACK` 存在。
3. **动态 SQL**：确认唯一 `\gexec` 路径只生成只读 `SELECT 'schema_migrations: NOT FOUND'` 或 `SELECT ... COUNT(*) FROM %I.%I`，无写入/配置修改生成能力。
4. **覆盖范围**：核对 v2 是否覆盖 F-01 的 PUBLIC 显式/默认 ACL、角色与对象权限、迁移账本状态、密码状态布尔检查；确认配置文件/SSL/备份仍明确为 SQL 范围外。
5. **边界**：确认本包仅为离线准备修订版，不包含数据库执行证据，也不代表 Layer 1 或 Layer 2 授权。

## 4. 当前治理状态

- 原 v1 SQL 草案：离线准备版本，尚未冻结为执行版本。
- v2 SQL：**离线准备修订版，尚未冻结为执行版本**。
- 只读核查任务：`PROPOSED_NOT_APPROVED`。
- 数据库连接及 SQL 执行：`NOT_GRANTED`。
- ACL 变更：`NOT_GRANTED`。
- Layer 2（Admin 代码修改、`PostgresAdminStore` 接入、PDF/业务数据导入等）：`NOT_GRANTED`。
- 整体 10-PDF 工单：`PROPOSED_NOT_APPROVED`；Stage B-1 冻结于 `55852f126d50971c67c42f0c2613ae585217adfd`。

本请求不扩大任务书，不创建新工单；仅在原只读补充核查任务下提交修订附件供 Reviewer 复核，之后由 Owner 决定是否授权执行。