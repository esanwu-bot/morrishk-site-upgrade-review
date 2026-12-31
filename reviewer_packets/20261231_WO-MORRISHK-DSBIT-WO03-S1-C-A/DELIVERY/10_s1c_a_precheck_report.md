# S1-C-A 前置检查与只读清点结果报告

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01`（v1.0） |
| 阶段 | `S1-C-A`（`GRANTED`，只读现状核查） |
| 状态 | `COMPLETED_PENDING_OWNER_REVIEW`（未自行宣告 Owner 接受） |
| 执行时间（Asia/Shanghai） | `2026-12-31 09:10:45` |
| 目标库 | `dsbit_wo03_s1b1_test`（PostgreSQL 16.10，`127.0.0.1:5432`） |
| 当前连接角色 | `dsbit_wo03_s1b1_owner` |
| 只读验证 | `SHOW transaction_read_only` = `on`；连接参数强制 `default_transaction_read_only=on` |

## 1. 检查清单与结论

| 编号 | 检查项 | 实测结果 | 结论 |
|---|---|---|---|
| S1C-A-01 | 目标数据库与连接身份 | `dsbit_wo03_s1b1_test`，`dsbit_wo03_s1b1_owner`；PostgreSQL 16.10 | PASS |
| S1C-A-02 | 只读事务强制 | `transaction_read_only=on`，脚本显式校验并在异常时拒绝执行 | PASS |
| S1C-A-03 | 目标角色 `dsbit_business_read` 是否存在 | 不存在（`pg_roles` 无记录） | PASS（满足 S1-C-B 前置条件） |
| S1C-A-04 | `dsbit_admin` schema 与对象清点 | schema 存在，所有者 `dsbit_wo03_s1b1_owner`；17 表、3 视图、0 sequence、3 函数 | PASS |
| S1C-A-05 | 业务表结构与 Business Read 白名单匹配 | 五张表显式列全部存在；`all_business_whitelists_match=true` | PASS |
| S1C-A-06 | Business Read 依赖范围 | 仅五张 `dsbit_admin` 表；无视图/函数/sequence/其他 schema 引用 | PASS |
| S1C-A-07 | 当前业务数据行数快照 | products=3、product_identities=2、documents=5、document_versions=7、product_documents=3 | PASS |
| S1C-A-08 | `schema_migrations` 登记 | 恰好 3 行：`0004A_s1_pbk_expand`、`0005_s1_version_link_foundation`、`0004B_s1_pbk_enforce`；`applied_by=dsbit_wo03_s1b1_owner`；同一 `applied_at=2026-12-31 08:57:55.228903+08` | PASS |
| S1C-A-09 | `product_read` schema | 不存在 | PASS（本次不创建、不授权） |
| S1C-A-10 | 其他非系统 schema 对象 | 无其他 schema 表/视图/sequence | PASS |
| S1C-A-11 | 表/视图/sequence 的 PUBLIC 权限 | 全部 `relacl IS NULL`，仅所有者持有默认权限；无 PUBLIC 授权 | PASS |
| S1C-A-12 | `dsbit_admin` schema 的 PUBLIC 权限 | `nspacl IS NULL`，仅所有者 `USAGE/CREATE`；无 PUBLIC 授权 | PASS |
| S1C-A-13 | 默认 ACL | `pg_default_acl` 共 0 行 | PASS |
| S1C-A-14 | 应用角色成员关系/继承 | `pg_auth_members` 仅 3 条内置 `pg_monitor` 关系；无自定义角色成员链 | PASS |
| S1C-A-15 | 现有角色对 `dsbit_admin` 有效权限 | 仅 `dsbit_wo03_s1b1_owner` 与超级用户 `postgres` 有 schema/表权限；其余应用角色均为无权限 | PASS |
| S1C-A-16 | 数据库级 PUBLIC 默认权限 | `PUBLIC` 有 `CONNECT`、`TEMPORARY`；`public` schema 有 PUBLIC `USAGE` | 披露/保留（既有全局默认，不在 S1-C-A 修改） |
| S1C-A-17 | 函数 `PUBLIC EXECUTE` | `dsbit_admin` 3 个触发器函数默认授予 `PUBLIC EXECUTE`，owner 亦有 EXECUTE | 需 Owner 在 S1-C-B 决定是否撤销（方案建议撤销） |
| S1C-A-18 | `product_identities.product_business_key` 旧列 | 表结构存在，但不在 Business Read 源码显式列白名单 | 披露（表级 SELECT 会在 DB 层覆盖该列；可在 S1-C-B 前改列级方案） |
| S1C-A-19 | S1-C-B 执行身份能力 | 当前角色 `dsbit_wo03_s1b1_owner` 无 `CREATEROLE`/`SUPERUSER`；实例仅 `postgres` 观察到具备该能力 | **S1-C-B 前置阻断项**，需 Owner 明确执行身份 |
| S1C-A-20 | `pg_hba` 认证方式可见性 | 当前连接角色读取 `pg_hba_file_rules` 返回 `permission denied for view pg_hba_file_rules` | 披露；S1-C-B 前需运维/Owner 确认认证方式 |
| S1C-A-21 | 基线库 `dsbit_admin_local` | S1-C-A 未连接、未修改基线库 | PASS |
| S1C-A-22 | 后续阶段边界 | S1-C-B、S1-C-C、S1-C-D、S1-D、S2–S5 均未启动；无写操作 | PASS |

## 2. 证据文件对应关系

| 文件 | 内容 |
|---|---|
| `01_instance_database_role_inventory.json` | 实例、数据库、schema、角色属性、成员关系、默认 ACL、迁移登记、对象数量 |
| `02_business_read_objects_dependencies.json` | 源码引用、五张表列/约束/索引/触发器/行数/ACL、白名单匹配、依赖结论 |
| `03_public_role_acl_default_acl_inventory.json` | PUBLIC 汇总、schema/关系/函数 ACL、默认 ACL、现有角色有效权限 |
| `04_instance_database_role_inventory_report.md` | 实例/数据库/角色清点摘要 |
| `05_business_read_objects_dependencies_report.md` | Business Read 对象与依赖摘要 |
| `06_existing_role_public_inheritance_default_acl_report.md` | PUBLIC/角色/继承/默认 ACL 摘要 |
| `07_dsbit_business_read_role_acl_proposal.md` | 角色属性、对象授权、凭据、验证、回滚方案及待决项 |
| `08_s1c_b_role_acl_DRAFT_NOT_EXECUTED.sql` | S1-C-B 角色与 ACL 草案（未执行） |
| `09_s1c_b_rollback_DRAFT_NOT_EXECUTED.sql` | S1-C-B 回滚草案（未执行） |

## 3. S1-C-A 结论说明

S1-C-A 只读清点已完成，证据支持以下事实：

- `dsbit_business_read` 当前不存在；目标五张表及五表结构、数据、ACL 状态已记录。
- 最小授权对象范围可精确限定为 `dsbit_admin` schema `USAGE` + 五张表 `SELECT`；无需视图、函数、sequence 或 `product_read`。
- S1-C-B 尚不能直接按现有连接角色执行：`dsbit_wo03_s1b1_owner` 无建角色权限；必须先由 Owner 对执行身份、函数 PUBLIC EXECUTE 撤销、凭据/认证方式、连接参数和表级/列级选择作出明确决定。

本报告不构成 S1-C-B 授权，也不改变以下状态：

| 阶段 | 状态 |
|---|---|
| S1-C-A | `GRANTED` / 证据已生成，待 Owner 审阅 |
| S1-C-B | `NOT_GRANTED` |
| S1-C-C / S1-C-D | `NOT_GRANTED / NOT_STARTED` |
| S1-D / S2–S5 | `NOT_GRANTED` |
