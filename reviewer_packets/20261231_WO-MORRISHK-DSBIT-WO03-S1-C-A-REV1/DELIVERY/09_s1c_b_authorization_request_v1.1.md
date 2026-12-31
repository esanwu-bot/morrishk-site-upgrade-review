# S1-C-B 执行授权申请（v1.1，待 Owner 决定）

| 字段 | 内容 |
|---|---|
| 申请日期 | 2026-12-31（Asia/Shanghai） |
| 工单 | `WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01`（v1.1 修订） |
| 申请阶段 | `S1-C-B`：在目标隔离库创建 `dsbit_business_read` 并配置最小 ACL |
| 当前状态 | `NOT_GRANTED`（本申请不自行执行） |
| 关联范围记录 | `S1-C-SIMPLIFIED-SCOPE: OWNER_CONFIRMED` |
| 目标环境 | `dsbit_wo03_s1b1_test` @ `127.0.0.1:5432`（PostgreSQL 16.10） |
| 目标角色 | `dsbit_business_read`（当前不存在） |
| 拟执行内容 | `06_s1c_b_role_acl_DRAFT_v1.1_NOT_EXECUTED.sql` 单事务执行；执行前后按 `08_s1c_b_verification_checklist_v1.1.md` 只读验证 |
| 拟回滚内容 | `07_s1c_b_rollback_DRAFT_v1.1_NOT_EXECUTED.sql`（仅另行授权后使用；不使用 `DROP OWNED`，不使用 `GRANT EXECUTE ON ALL FUNCTIONS`） |

## 1. 本次申请的最小范围

1. 创建角色 `dsbit_business_read`：`LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOREPLICATION NOBYPASSRLS CONNECTION LIMIT 5 PASSWORD NULL`。
2. 仅对该新角色设置 cluster-wide 角色参数：`default_transaction_read_only=on`、`search_path=pg_catalog`、`statement_timeout='3s'`、`lock_timeout='1s'`、`idle_in_transaction_session_timeout='5s'`；不修改其他角色或数据库配置。
3. 目标库 `dsbit_wo03_s1b1_test`：`GRANT CONNECT` 给目标角色（仅此一个数据库级显式授权）。
4. `dsbit_admin` schema：仅 `GRANT USAGE` 给目标角色；不授予 `CREATE`。
5. 五张业务表：仅列级 `SELECT` 共 66 列；明确排除 `product_identities.product_business_key`；不授予表级 `SELECT`；对五张表显式撤销表级写/管理权限。
6. 不做：函数权限清理（不执行 `REVOKE EXECUTE ... FROM PUBLIC`）、全局 ACL 清理（不修改其他数据库 `PUBLIC CONNECT/TEMPORARY` 或 `public` schema `PUBLIC USAGE`）、默认 ACL 改造、凭据/`pg_hba`/连接配置修改、其他 schema/表/视图/sequence 授权、`product_read` 创建或读取。

## 2. 请 Owner 决定的事项

| 编号 | 决定事项 | 申请/说明 |
|---|---|---|
| AUTH-01 | 是否授权执行 S1-C-B（按 v1.1 最终 SQL） | 当前 `NOT_GRANTED`；请明确授权或退回修改。授权仅限隔离测试库 `dsbit_wo03_s1b1_test` |
| AUTH-02 | S1-C-B 执行身份 | `dsbit_wo03_s1b1_owner` 无 `CREATEROLE`/`SUPERUSER`；请授权使用实例中唯一观察到具备 `SUPERUSER`+`CREATEROLE` 的 `postgres`（在目标库单事务执行并记录 `current_user`），或指定其他具备该权限的身份；否则无法执行 `CREATE ROLE` |
| AUTH-03 | 接受实例级角色 + 其他数据库 PUBLIC CONNECT 残余 | 实例 10 个数据库中有 9 个存在生效 PUBLIC CONNECT（8 个非模板数据库全部 + template1），仅 template0 不可连接；本方案不做全局 ACL/`pg_hba`/连接配置清理。需确认知悉/接受此残余，或另行安排后续收敛（本申请不包含） |
| AUTH-04 | 接受列级授权清单 | 五表 66 列；`product_identities.product_business_key` 排除；不授予表级 SELECT；其他 12 表/3 视图/0 sequence 不授权 |
| AUTH-05 | 接受函数/全局/默认 ACL 保持现状 | 3 个触发器函数保留 `PUBLIC EXECUTE`；其他数据库 PUBLIC ACL、`public` schema ACL、`pg_default_acl` 均不改动；仅目标库目标角色新增 `CONNECT` 会改变目标库 `datacl` 呈现 |
| AUTH-06 | 凭据/`pg_hba`/连接配置仍不在本次范围 | 草案 `PASSWORD NULL`，未设置密码/URL/认证规则；S1-C-B 不执行目标角色实际连接或写入测试（S1-C-C 另议）。需知悉：若现有本机 `pg_hba` 允许免密方式，新 `LOGIN` 角色的连接控制需另行处理 |
| AUTH-07 | 验证与回滚方案 | 执行后按 `08` 只读清单验证实际 ACL 拒绝写入、66 列白名单命中、旧列拒绝；回滚仅在另行授权后按 `07` 执行，无 `DROP OWNED`/函数恢复 |

## 3. 申请状态声明

- 本申请提交时 S1-C-B 仍为 `NOT_GRANTED`；Agent 未执行任何角色创建、GRANT、REVOKE、DDL、DML 或凭据/配置修改。
- `S1-C-A` 按最新 Owner 口径等待最终验收；本次仅完成 Owner 可安排的补充实例级 CONNECT 核查与方案/SQL/证据修订。
- S1-C-C（实际权限测试）、S1-C-D（证据交付）、S1-D、S2–S5 均保持 `NOT_GRANTED`。
- 如 Owner 批准，建议先做一次针对性复核确认本申请/SQL/验证清单/Draft 未变，再另起执行阶段并记录执行日志与前后快照。
