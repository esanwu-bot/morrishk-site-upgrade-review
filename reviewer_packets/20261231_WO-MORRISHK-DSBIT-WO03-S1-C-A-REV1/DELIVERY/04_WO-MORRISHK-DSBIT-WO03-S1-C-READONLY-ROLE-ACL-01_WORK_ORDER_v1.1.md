# WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01
## S1-C 简化范围与 S1-C-B 最小权限方案工单（v1.1 修订版，未执行）

| 字段 | 内容 |
|---|---|
| 工单版本 | v1.1（基于 v1.0 修订，修订日期 2026-12-31） |
| 修订状态 | `REVISION_01_PENDING_TARGETED_REVIEW` |
| S1-C-SIMPLIFIED-SCOPE | `OWNER_CONFIRMED` |
| S1-C-A 只读核查 | 等待 Owner 最终验收（按最新确认口径） |
| S1-C-A 补充实例级 CONNECT 核查与方案修订 | 已按授权完成证据、SQL 草案与授权申请编制；仅只读/文档，未执行写操作 |
| S1-C-B 创建专用角色与最小 ACL | `NOT_GRANTED`（本工单仅提交待审执行方案与授权申请） |
| S1-C-C 实际权限测试 | `NOT_GRANTED` |
| S1-C-D 证据交付 | `NOT_GRANTED` |
| S1-D、S2–S5 | `NOT_GRANTED` |
| 目标数据库 | `dsbit_wo03_s1b1_test`（PostgreSQL 16.10，`127.0.0.1:5432`） |
| 目标角色（规划，当前不存在） | `dsbit_business_read` |
| 目标 schema | `dsbit_admin` |
| 授权申请文件 | `09_s1c_b_authorization_request_v1.1.md`（未批准） |

## 1. 简化范围原则（Owner 已确认）

1. 不再扩展为 PostgreSQL 全面权限治理。
2. 保留现有 S1-C-A 审核包，不重复已完成的核查；仅补充必要的实例级数据库 `CONNECT`/`PUBLIC` ACL 只读核查。
3. S1-C-B 采用最小权限方案：五张业务表**列级 `SELECT`**，排除 `product_identities.product_business_key`。
4. **不做函数权限清理**：不执行 `REVOKE EXECUTE ON ALL FUNCTIONS IN SCHEMA dsbit_admin FROM PUBLIC`，不清理 3 个触发器函数的 `PUBLIC EXECUTE`。
5. **不做全局 ACL 清理**：不修改其他数据库的 `PUBLIC CONNECT/TEMPORARY`，不修改 `public` schema 的 `PUBLIC USAGE`。
6. **不做默认 ACL 改造**：不执行 `ALTER DEFAULT PRIVILEGES`，不修改 `pg_default_acl`。
7. 回滚不使用未经限定的 `DROP OWNED`，不使用 `GRANT EXECUTE ON ALL FUNCTIONS`；只做精确限定到目标库、`dsbit_admin` schema、五张目标表/指定列的撤销及 `DROP ROLE`。
8. 保留 `default_transaction_read_only=on`，但**写入拒绝的安全验证依据是实际 ACL 检查**（列级 `SELECT` 精确授予、写权限/其他对象无授权），不是只读设置本身。
9. 凭据、`pg_hba`、连接配置不在本次补充工作范围；本工单不修改，也不将其写成已确认。
10. 本工单及配套 SQL/验证/授权申请全部为**未执行草案**；S1-C-B 及后续阶段继续保持 `NOT_GRANTED`。

## 2. S1-C-B 建议执行内容（待 Owner 另行授权）

1. 在目标库 `dsbit_wo03_s1b1_test` 单事务创建 `dsbit_business_read` 角色并设置精确属性与角色级只读/超时设置。
2. 仅向目标库 `dsbit_wo03_s1b1_test` 授予 `CONNECT`，向 `dsbit_admin` schema 授予 `USAGE`。
3. 仅向五张目标表授予显式列级 `SELECT`（共 66 列），排除 `product_identities.product_business_key`（1 列）。
4. 不授予表级 `SELECT`、不授予其他表/视图/sequence/函数权限、不修改任何 `PUBLIC` ACL、函数 ACL、其他数据库 ACL 或默认 ACL。
5. 执行前/后按 `08_s1c_b_verification_checklist_v1.1.md` 做只读验证，特别验证实际 ACL 对写入的拒绝及实例级数据库 ACL 未发生越界变化。
6. 执行身份：S1-C-A 已确认 `dsbit_wo03_s1b1_owner` 无 `CREATEROLE`/`SUPERUSER`；拟由 Owner 明确授权使用实例中唯一观察到具备 `SUPERUSER`/`CREATEROLE` 的 `postgres` 在目标库执行并记录 `current_user`。若 Owner 不授权该身份，S1-C-B 保持阻塞。

## 3. 精确对象范围摘要

- **角色**：`dsbit_business_read`；`LOGIN`、`NOSUPERUSER`、`NOCREATEDB`、`NOCREATEROLE`、`NOINHERIT`、`NOREPLICATION`、`NOBYPASSRLS`、`CONNECTION LIMIT 5`、`PASSWORD NULL`；无成员关系。
- **角色设置（仅此角色，cluster-wide）**：`default_transaction_read_only=on`、`search_path=pg_catalog`、`statement_timeout='3s'`、`lock_timeout='1s'`、`idle_in_transaction_session_timeout='5s'`。
- **数据库**：`dsbit_wo03_s1b1_test` 显式 `CONNECT`；不修改其他数据库 ACL；角色仍会经由既有 `PUBLIC CONNECT` 具有其他数据库连接通道（实例级残余披露）。
- **Schema**：`dsbit_admin` 仅 `USAGE`；不授予 `CREATE`，不授予其他 schema 的显式权限。
- **表与列（列级 `SELECT`，排除旧列）**：
  - `dsbit_admin.products`：15 列；
  - `dsbit_admin.product_identities`：16 列（排除 `product_business_key`）；
  - `dsbit_admin.documents`：9 列；
  - `dsbit_admin.document_versions`：16 列；
  - `dsbit_admin.product_documents`：10 列；
  - 合计 66 列；五表表级 `SELECT` 不授予；`INSERT/UPDATE/DELETE/TRUNCATE/REFERENCES/TRIGGER` 目标角色均不授予。
- **视图/sequence/函数**：不授予目标角色显式权限；3 个触发器函数保留现状 `PUBLIC EXECUTE`（按 Owner 要求不做函数权限清理）。
- **默认 ACL**：不修改。
- **凭据、`pg_hba`、连接配置**：不在本次范围，不修改；角色 `PASSWORD NULL`，登录认证能力另议。

## 4. 交付与等待事项

| 文件 | 用途 |
|---|---|
| `01_instance_database_connect_public_acl_inventory.json` | 本次补充只读核查原始 JSON |
| `02_instance_database_connect_public_acl_report.md` | 实例数据库 CONNECT/PUBLIC ACL 报告 |
| `03_role_instance_scope_assessment.md` | PostgreSQL 角色实例级作用范围评估 |
| `05_dsbit_business_read_role_acl_proposal_v1.1.md` | 修订后的 S1-C-B 方案 |
| `06_s1c_b_role_acl_DRAFT_v1.1_NOT_EXECUTED.sql` | 最终执行 SQL 草案（未执行） |
| `07_s1c_b_rollback_DRAFT_v1.1_NOT_EXECUTED.sql` | 精确限定回滚草案（未执行） |
| `08_s1c_b_verification_checklist_v1.1.md` | 前后只读验证清单 |
| `09_s1c_b_authorization_request_v1.1.md` | S1-C-B 授权申请（待 Owner 决定） |
| `10_supplement_boundary_report.md` | 本次补充工作边界报告 |

等待一次针对性复核后，由 Owner 决定是否授权 S1-C-B 实际执行。Agent 不自行执行任何写操作，也不自行改变阶段状态。
