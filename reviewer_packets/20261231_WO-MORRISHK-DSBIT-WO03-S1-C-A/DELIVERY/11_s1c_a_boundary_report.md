# S1-C-A 边界执行报告

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01`（v1.0） |
| 阶段 | `S1-C-A` 只读现状核查（Owner `GRANTED`） |
| 执行日期 | 2026-12-31（Asia/Shanghai） |
| 目标环境 | `dsbit_wo03_s1b1_test` @ `127.0.0.1:5432`（PostgreSQL 16.10） |
| 连接身份 | `dsbit_wo03_s1b1_owner`（只读会话） |
| 状态 | `COMPLETED_PENDING_OWNER_REVIEW` |
| 审核包数据库执行状态 | 已完成只读清点与文件编制；未执行 S1-C-B 及后续阶段 |

## 1. 已执行操作

1. 创建/更新本工单目录下的工单说明与 Owner 决定记录文件。
2. 编写只读清点脚本 `s1c_readonly_inventory.py`；脚本连接前/后强制：
   - 连接参数：`options=-c default_transaction_read_only=on -c statement_timeout=15000 -c lock_timeout=2000`；
   - 执行前读取 `SHOW transaction_read_only`，必须为 `on`，否则拒绝继续；
   - 校验 `current_database()='dsbit_wo03_s1b1_test'` 且 `current_user='dsbit_wo03_s1b1_owner'`，否则拒绝继续。
3. 执行只读 SQL：`SHOW`、`SELECT` 查询 `pg_catalog`/`information_schema` 元数据、对五张业务表执行 `SELECT count(*)`、读取 `dsbit_admin.schema_migrations` 三行登记、读取业务表约束/索引/触发器元数据。
4. 生成三份原始 JSON 清点、三份 Markdown 清点报告、角色与 ACL 方案、两份 `DRAFT_NOT_EXECUTED` SQL 草案、前置检查报告、本边界报告及 SHA-256 清单。

## 2. 未执行操作（明确边界）

以下操作均**未执行**：

- 未创建、修改、删除任何数据库角色（包括未创建 `dsbit_business_read`）。
- 未执行任何 `GRANT`、`REVOKE`、`CREATE`、`ALTER`、`DROP`、`INSERT`、`UPDATE`、`DELETE`、`TRUNCATE` 或迁移 SQL。
- 未执行 `08_s1c_b_role_acl_DRAFT_NOT_EXECUTED.sql` 或 `09_s1c_b_rollback_DRAFT_NOT_EXECUTED.sql`；两者仅为待审草案。
- 未修改 `dsbit_admin` 的表结构、索引、触发器、函数、业务数据或 `schema_migrations`（保持 3 行）。
- 未修改任何连接配置、`pg_hba.conf`、`DSBIT_V1_READ_DATABASE_URL` 或凭据。
- 未连接或修改基线库 `dsbit_admin_local`。
- 未启动 S1-C-B、S1-C-C、S1-C-D、S1-D、S2–S5 或任何 OAuth/Keycloak/Scope/Client、业务源码修改、生产/预发布部署、外部网络开放动作。
- 未修改 Ds Bit 业务源码仓库或审核仓库中的既有文件（如后续将本审核包推送至审核仓库独立分支，属于独立的文档交付动作，不改变数据库状态）。

## 3. 只读失败尝试与披露

- 尝试以只读方式读取 `pg_hba_file_rules` 以确认本机认证规则时，PostgreSQL 返回 `permission denied for view pg_hba_file_rules`（当前连接角色权限不足）。
- 该查询失败未改变任何数据库状态；本审核包已如实记录“认证方式未能由 Agent 直接确认”，并在方案中将其列为 S1-C-B 前的运维/Owner 确认项。
- 因当前连接角色权限不足，`pg_hba.conf`、连接凭据配置未在本阶段被读取、修改或推断。

## 4. 证据与哈希

- 本目录原始清点 JSON、报告、方案与 SQL 草案均位于 `S1_C_A_EVIDENCE`。
- `12_SHA256SUMS.txt` 记录本阶段交付文件的 SHA-256；未包含该清单自身；可由独立复核方按相对路径复算。
- 只读清点脚本 `00_s1c_readonly_inventory.py` 随包保存，便于复核者检查其仅含 `SELECT`/`SHOW`/catalog 查询与只读连接守卫。

## 5. 后续状态约束

| 项目 | 状态 |
|---|---|
| S1-C-A | `GRANTED`；证据已生成，待 Owner 审阅 |
| S1-C-B | `NOT_GRANTED` |
| S1-C-C / S1-C-D | `NOT_GRANTED / NOT_STARTED` |
| S1-D / S2–S5 | `NOT_GRANTED` |
| Owner 最终验收 | `PENDING`（Agent 不自行宣告接受） |

本次只读核查不构成 S1-C-B 或任何后续阶段的实施授权；Owner 审阅本方案后如决定授权 S1-C-B，仍需明确执行身份、函数 PUBLIC EXECUTE 处理、凭据/认证与连接参数等前置项。
