# Reviewer Request — WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01 Layer 1 Read-Only ACL Follow-up v5 (Post-Execution Review)

- 提交日期：2026-12-28
- 工单：`WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01`
- 补充核查任务：`WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01-LAYER1-READONLY-ACL-FOLLOWUP`
- 审核仓库分支：`review/20261228-wo-dsb-admin-pdf-10-documents-ingestion-01-layer1-readonly-acl-followup-v5`
- 父提交：`c2d4d83d1800363b83b3a4bc05e12eb9bdb6c27a`（v4 固定提交；v4 包及其固定提交不被改写）
- 本次新增包目录：

`reviewer_packets/20261228_WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01-LAYER1-READONLY-ACL-FOLLOWUP-v5/`

## 1. 背景：v4 实际执行失败

v4 在 Owner 授权下执行固定 SQL，退出码 3，在 SQL 第 209 行 `3b` 的 `out_paths` 递归查询规划阶段报错：

```text
ERROR: recursive query "out_paths" column 2 has collation "default" in non-recursive term but collation "C" overall
HINT: Use the COLLATE clause to set the collation of the non-recursive term.
```

原因是 `target_roles` 的 VALUES 字面量使用数据库默认 collation，而递归项中的 `pg_roles.rolname::text` 继承系统目录 `"C"` collation。v4 执行仅到 `3a`，证据保存在本包的 `execution_20261228_v4/`。

## 2. v5 最小修订

Owner 于 2026-12-28 直接指示“直接修正COLLATE 问题，重新执行”。v5 仅修改 v4 的 `3b` `target_roles` 三个 VALUES 表达式与版本头注释：

```sql
target_roles(role_name) AS (
    VALUES ('dsbit_admin_owner'::text COLLATE "C"),
           ('dsbit_admin_app'::text COLLATE "C"),
           ('dsbit_admin_ro'::text COLLATE "C")
),
```

未改动其他查询、权限逻辑、事务保护或核查范围。v3 的 F-02（`current_role_name` 与递归成员路径）和 F-03（分区索引 `'I'`）内容保持有效。

## 3. 固定材料与哈希

- `WO-DSB-ADMIN-PDF-10-LAYER1-READONLY-ACL-FOLLOWUP-v5.sql`
  - SHA-256：`0641ecb848a764cec16729480105a7045a7ac10bdd91f54cb694eb9189b1d2fd`
  - 17,941 字节，470 行
- `SHA256SUMS-WO-DSB-ADMIN-PDF-10-LAYER1-READONLY-ACL-FOLLOWUP-v5.txt`
  - SHA-256：`9b8ca82004694729b934afada34e286422b765b4fe66c660df516b9c582015c8`
- v4 SQL 保持未修改：`a67ddf2ddb2d6ef6a323ef528e669eb02185196e3dadf515350463ee312d8c46`
- 包级校验清单：`SHA256SUMS-v5-packet.txt`

## 4. 执行结果（请独立核验）

- 执行对象：`127.0.0.1:5432/dsbit_admin_local`，DBA 登录 `postgres`，psql 16.10
- 执行前/后 v5 SQL SHA-256 一致：`0641ecb8...b1d2fd`
- 退出码：**0**；stderr：**0 字节**；stdout：**77,048 字节 / 405 行**
- 全 11 节完成；最终 `transaction_read_only=on`、`ROLLBACK`、`Read-only inspection completed; transaction rolled back.`
- 原始输出、元数据及结果说明在 `execution_20261228_v5/`。
- 关键只读结果：`dsbit_admin` schema 无 PUBLIC 授权；15 表、2 视图、41 索引全部 owner=`dsbit_admin_owner`；193 条对象 ACL 均非 PUBLIC 且非 grantable；app 对普通业务表 CRUD、对 `audit_events` 仅 SELECT/INSERT、对 `schema_migrations` 仅 SELECT；ro 全只读；直接及递归成员关系均为 0；`schema_migrations` 0 行。数据库级 `PUBLIC CONNECT/TEMPORARY` 与 `public` schema 默认 `PUBLIC USAGE` 仍存在。

## 5. 请独立复核重点

1. 固定提交、父提交关系、包内文件清单及 `SHA256SUMS-v5-packet.txt` 哈希。
2. v4→v5 最小差异是否仅为版本头注释与 `target_roles` 三个 VALUES 的 `::text COLLATE "C"`；v3/v4 固定提交未被改写。
3. v5 只读属性：`ON_ERROR_STOP`、目标库断言、`BEGIN TRANSACTION READ ONLY`、最终 `ROLLBACK`、无 DDL/DML/GRANT/REVOKE/配置修改、`\gexec` 仅生成只读 SELECT/COUNT 且保留 `%L`/`%I`。
4. v5 执行证据完整性：退出码、原始 stdout/stderr、执行元数据、SQL 前后哈希、时间戳、全节输出及最终 ROLLBACK。
5. v4 失败记录是否完整保留（`execution_20261228_v4/`）且未被覆盖。
6. 复核披露边界：v5 是在 Owner 直接指示下先执行后送审，未声称有 v5 执行前 Reviewer PASS；认证配置、SSL、备份不在 SQL 范围；不得将只读核查结果视为 ACL 修复授权。

## 6. 当前治理状态

- v3 执行：`FAILED_STOPPED`（保留）
- v4 执行：`FAILED_STOPPED`（保留）
- v5 执行：`COMPLETED`，退出码 0（按 Owner 直接指示执行）
- v5 独立 Reviewer 复核：本次提交后待复核
- ACL / 角色 / 配置修改：`NOT_GRANTED`
- Layer 2：`NOT_GRANTED`
- 补充核查任务：`PROPOSED_NOT_APPROVED`
- 整体 10-PDF 工单：`PROPOSED_NOT_APPROVED`；Stage B-1 冻结基线不变