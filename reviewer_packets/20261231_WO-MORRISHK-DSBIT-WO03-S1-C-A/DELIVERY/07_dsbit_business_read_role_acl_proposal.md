# `dsbit_business_read` 专用只读角色与最小 ACL 方案（供 Owner 审阅）

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01`（v1.0） |
| 方案状态 | `PROPOSED_NOT_APPROVED`（草案） |
| 对应阶段 | `S1-C-B`，当前状态 `NOT_GRANTED` |
| 目标环境 | `dsbit_wo03_s1b1_test`（PostgreSQL 16.10，`127.0.0.1:5432`） |
| 目标角色（规划） | `dsbit_business_read`（当前不存在） |
| 配套草案 SQL | `08_s1c_b_role_acl_DRAFT_NOT_EXECUTED.sql` |
| 配套回滚草案 | `09_s1c_b_rollback_DRAFT_NOT_EXECUTED.sql` |
| 边界 | 本文件及 SQL 均未执行；S1-C-A 未创建、修改、删除角色，未执行 GRANT/REVOKE/DDL/DML |

## 1. 方案目标

按技术方案 `S1-DB-05` 与 `S1-CFG-01` 契约，新建独立只读登录角色 `dsbit_business_read`，仅允许：

- 在 `dsbit_wo03_s1b1_test` 数据库建立连接；
- 使用 `dsbit_admin` schema；
- 对五张业务表执行 `SELECT`：`products`、`product_identities`、`documents`、`document_versions`、`product_documents`；
- 不授予其他 schema、表、视图、sequence、函数权限；
- 不读取 `product_read`（该 schema 在当前测试库本来也不存在）；
- 角色默认只读（`default_transaction_read_only=on`）与 Business Read 服务层 `SET TRANSACTION READ ONLY` 形成双重防线；
- 当前阶段不修改任何凭据或 `DSBIT_V1_READ_DATABASE_URL`。

## 2. 精确角色属性（Owner 待批准）

| 属性 | 方案值 | 理由 |
|---|---|---|
| 角色名 | `dsbit_business_read` | 与 `business_read/config.py` 的 `REQUIRED_READ_DB_ROLE` 一致 |
| `LOGIN` | 允许（`True`） | 作为 `DSBIT_V1_READ_DATABASE_URL` 的数据库用户名，必须能建立连接 |
| `SUPERUSER` | 禁止 | 最小权限，非超级用户 |
| `CREATEDB` | 禁止 | 只读查询不需要创建数据库 |
| `CREATEROLE` | 禁止 | 防止角色权限扩散 |
| `INHERIT` | 禁止（`NOINHERIT`） | 不自动继承任何未来误授的成员角色权限 |
| `REPLICATION` | 禁止 | 不允许复制连接 |
| `BYPASSRLS` | 禁止 | 五张表当前均未启用 RLS，无需旁路 |
| `CONNECTION LIMIT` | `5` | 为隔离测试期限制并发连接数；如测试连接池需要更高值，由 Owner 决定后调整 |
| 密码 | SQL 中 `PASSWORD NULL` | 草案不包含明文/密文凭据；后续凭据设置另行授权 |
| 角色成员关系 | 无 | 不属于任何现有角色，也不授权成为其他角色成员 |

### 2.1 角色级/数据库级设置

| 设置 | 方案值 | 说明 |
|---|---|---|
| `default_transaction_read_only` | `on` | 连接默认进入只读事务，避免服务漏设 `SET TRANSACTION READ ONLY` |
| `search_path` | `pg_catalog` | 不依赖 `public` 或可变 schema 解析；读取 SQL 显式限定 `dsbit_admin.*` |
| `statement_timeout` | `'3s'` | 与 Business Read 配置的 3000ms 查询超时一致 |
| `lock_timeout` | `'1s'` | 防止只读查询长期等待锁 |
| `idle_in_transaction_session_timeout` | `'5s'` | 降低长事务占用连接风险 |

上述设置仅通过 `ALTER ROLE dsbit_business_read IN DATABASE dsbit_wo03_s1b1_test SET ...` 作用于目标库，不改动全局数据库配置或其他角色。

## 3. 精确对象授权清单

| 层级 | 对象 | `dsbit_business_read` 方案权限 | 明确撤销/未授予 |
|---|---|---|---|
| 数据库 | `dsbit_wo03_s1b1_test` | `CONNECT` | `CREATE` 撤销；`TEMPORARY` 仍经 `PUBLIC` 默认继承（见 §5.2，保留披露） |
| Schema | `dsbit_admin` | `USAGE` | `CREATE` 及所有其他 schema 权限撤销；不授予其他 schema 的显式权限 |
| 表 | `dsbit_admin.products` | `SELECT` | `INSERT`, `UPDATE`, `DELETE`, `TRUNCATE`, `REFERENCES`, `TRIGGER` 全部撤销 |
| 表 | `dsbit_admin.product_identities` | `SELECT` | 同上 |
| 表 | `dsbit_admin.documents` | `SELECT` | 同上 |
| 表 | `dsbit_admin.document_versions` | `SELECT` | 同上 |
| 表 | `dsbit_admin.product_documents` | `SELECT` | 同上 |
| 其他表 | `dsbit_admin` 其余 12 张表 | 无 | 全部未授予（`REVOKE ALL` 兜底） |
| 视图 | `dsbit_admin` 3 个视图 | 无 | 全部未授予（`REVOKE ALL` 兜底） |
| Sequence | `dsbit_admin` 0 个 sequence | 无 | 全部未授予（`REVOKE ALL` 兜底） |
| 函数 | `dsbit_admin` 3 个触发器函数 | 无 | 目标角色无直接授权；同时建议 `REVOKE EXECUTE ON ALL FUNCTIONS IN SCHEMA dsbit_admin FROM PUBLIC`（见 §5.1） |
| 其他 schema | `public` / `pg_catalog` / `information_schema` | 不授予显式权限 | 仅保留 PostgreSQL 既有 `PUBLIC` 默认权限（见 §5.2） |
| `product_read` | 不存在 | 不适用 | 不创建、不授权、不读取 |
| 默认 ACL | `pg_default_acl` 行数 0 | 不修改 | 不执行 `ALTER DEFAULT PRIVILEGES` |

### 3.1 表级 SELECT 与旧列说明

技术方案明确要求“仅五表 `SELECT`”，因此草案采用**表级 `SELECT`**。实际源码 `postgres_reader.py` 的显式列白名单不读取 `product_identities.product_business_key`，但表级 `SELECT` 在数据库权限层会使该旧列处于可读范围。这是已知残余项：

- 若 Owner 接受技术方案原文，则按草案执行表级五表 `SELECT`；
- 若 Owner 希望进一步收紧到列级 `SELECT`，需在授权 S1-C-B 前明确改为列级授权清单（只授予源码白名单列，排除 `product_identities.product_business_key`）。本方案默认不擅自改动技术方案的表级授权设计。

## 4. 执行身份要求（S1-C-B 前置阻断项）

S1-C-A 实测：

- `dsbit_wo03_s1b1_owner`：`LOGIN=true`、`SUPERUSER=false`、`CREATEROLE=false`；拥有 `dsbit_admin` schema 及全部对象，但不能执行 `CREATE ROLE`。
- `postgres`：`SUPERUSER=true`、`CREATEROLE=true`；是当前实例中唯一观察到可创建角色的身份。
- 目标角色 `dsbit_business_read` 不存在。

因此 S1-C-B 若要执行，必须由 Owner 明确指定具备 `CREATEROLE` 或 `SUPERUSER` 的执行身份。建议：

- 在隔离测试库由 `postgres` 通过本机受控连接，在**单个事务**中执行 `08` 草案（含前置断言、`CREATE ROLE`、角色设置、精确 GRANT/REVOKE），提交后立即只读复验；
- 执行日志必须记录实际 `current_user`，不得沿用 `dsbit_wo03_s1b1_owner` 作为“创建者”叙述；
- 不建议为了本任务给 `dsbit_wo03_s1b1_owner` 授予 `CREATEROLE`（会扩大长期权限）；若 Owner 不授权使用 `postgres`，则 S1-C-B 保持阻塞，等待替代执行身份授权。

## 5. 需要 Owner 确认的残余/设计问题

### 5.1 `dsbit_admin` 三个触发器函数的 `PUBLIC EXECUTE`

当前 3 个函数为触发器函数且 `proacl IS NULL`（默认 `PUBLIC EXECUTE`）。在目标角色获得 schema `USAGE` 后，会经由 `PUBLIC` 获得 `EXECUTE`。方案草案包含：

```sql
REVOKE EXECUTE ON ALL FUNCTIONS IN SCHEMA dsbit_admin FROM PUBLIC;
```

影响：仅撤销这 3 个函数对 `PUBLIC` 的 EXECUTE；所有者 `dsbit_wo03_s1b1_owner` 保留 EXECUTE；不修改函数定义、不删除触发器、不影响表 `SELECT`。如 Owner 不接受修改 `PUBLIC` 函数 ACL，则需保留“目标角色可通过 PUBLIC 执行触发器函数（直接调用受 PostgreSQL trigger 语义限制）”的披露，并由 Owner 明确接受。

### 5.2 `PUBLIC` 默认权限残余（不修改全局 PUBLIC）

实测 `PUBLIC` 持有：数据库 `CONNECT`、`TEMPORARY`；`public`/`pg_catalog`/`information_schema` schema `USAGE`。目标角色会继承这些默认权限。本方案选择不撤销全局 `PUBLIC`，因为会影响其他现有角色且超出仅创建 `dsbit_business_read` 的最小范围；角色级 `default_transaction_read_only=on` 与服务层只读事务已降低写风险。若 Owner 要求彻底移除 `TEMPORARY`/`public` 默认权限，应另立全局 ACL 收敛授权项。

### 5.3 凭据与 `pg_hba` 认证方式

- 草案使用 `PASSWORD NULL`，不在 SQL、仓库或日志中保存任何密码/URL。
- 当前连接角色无法读取 `pg_hba_file_rules`（`permission denied for view pg_hba_file_rules`），因此本阶段**不能确认**本机认证方式；运维/Owner 需在 S1-C-B 前确认 `127.0.0.1` 的认证规则。
- 推荐凭据管理方式：在 Owner 单独批准后，由受控运维步骤使用 SCRAM-SHA-256 设置密码（例如 `psql` 的 `\password dsbit_business_read` 或密钥管理平台写入），密码仅进入运行时秘密存储，不写入本审核包/代码库/日志；`DSBIT_V1_READ_DATABASE_URL` 的配置另行授权，禁止包含 owner/app 角色。
- 若本机 `pg_hba` 为 `trust`，无密码也能以 `dsbit_business_read` 登录；这属于连接配置问题，不能通过角色 SQL 修复。是否调整 `pg_hba` 必须另行授权，本草案不修改。
- 轮换与吊销：通过受控秘密存储轮换密码；最终回滚执行 `DROP ROLE` 并确认无活动连接，不保留默认口令。

### 5.4 计划参数与连接数

建议 `CONNECTION LIMIT 5`、超时设置见 §2.1；如 Business Read 后续连接池需求不同，需 Owner 在 S1-C-B 授权时明确。

## 6. 执行前后验证方案（供 S1-C-B 使用）

### 6.1 执行前只读断言

1. `current_database() = 'dsbit_wo03_s1b1_test'`。
2. 执行者具备 `SUPERUSER` 或 `CREATEROLE`（当前建议 `postgres`）。
3. `pg_roles` 中不存在 `dsbit_business_read`。
4. `dsbit_admin` 存在，且 17 张表、3 个视图、3 个函数、0 个 sequence；`dsbit_admin` 与全部关系对象所有者仍为 `dsbit_wo03_s1b1_owner`。
5. `schema_migrations` 仍为 3 行；五张业务表行数与此前快照一致（3/2/5/7/3）。
6. `pg_default_acl` 仍为 0 行；`product_read` schema 不存在。
7. 采集执行前 ACL/角色/catalog 快照并计算 SHA-256，用于前后对照；本阶段已生成三份 JSON 清点作为基线证据。

### 6.2 执行后只读验证

1. `pg_roles` 中 `dsbit_business_read` 存在且属性精确匹配 §2：`rolcanlogin=true`、`rolsuper=false`、`rolcreatedb=false`、`rolcreaterole=false`、`rolinherit=false`、`rolreplication=false`、`rolbypassrls=false`、`rolconnlimit=5`。
2. `pg_auth_members` 中 `dsbit_business_read` 无成员关系（既不是其他角色成员，也没有成员加入）。
3. `has_schema_privilege('dsbit_business_read','dsbit_admin','USAGE')=true`、`CREATE=false`；其他 schema 无显式授权。
4. 五张目标表 `SELECT=true`；`INSERT/UPDATE/DELETE/TRUNCATE/REFERENCES/TRIGGER` 均为 `false`；其余 12 张表和 3 个视图 `SELECT=false`（通过 `has_table_privilege` 逐项验证）。
5. `dsbit_admin` 3 个函数目标角色 `EXECUTE=false`（若 §5.1 撤销 `PUBLIC EXECUTE` 被执行）；若 Owner 不撤销，则明确记录残余。
6. `pg_default_acl` 仍为 0；`product_read` 仍不存在；对象所有者未变化。
7. 角色设置可通过 `pg_db_role_setting` 验证 `default_transaction_read_only=on`、`search_path=pg_catalog` 等。
8. 待凭据在单独授权步骤配置后，再执行目标角色实际连接验证（连接 `dsbit_wo03_s1b1_test`、`SET TRANSACTION READ ONLY`、五表显式列 `SELECT` 正常、写入语句被拒绝）；该连接测试如超出 S1-C-B 授权范围，应放入另行授权的验证阶段。

## 7. 回滚与停止方案

### 7.1 执行中停止条件

- 任一前断言失败（目标库不符、角色已存在、执行身份不足、对象数量/所有者变化、`schema_migrations` 行数不为 3、默认 ACL 异常）；
- 任何 SQL 错误、权限错误或超时；
- 发现未预期的对象、ACL 或成员关系；
- 立即 `ROLLBACK`，保留事务错误日志与执行前快照，不重试部分 SQL；由 Owner 重新决定。

### 7.2 提交后回滚（需另行授权）

草案 `09_s1c_b_rollback_DRAFT_NOT_EXECUTED.sql`：

1. 前置断言目标库、角色存在、执行者具有角色管理权限；
2. `DROP OWNED BY dsbit_business_read;`（该角色不拥有对象，仅清理已授予权限/默认设置）；
3. `DROP ROLE dsbit_business_read;`；
4. `GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA dsbit_admin TO PUBLIC;` 恢复执行前函数默认 ACL（仅若 S1-C-B 执行了 §5.1 撤销）；
5. 只读复核角色不存在、3 个函数 ACL 恢复为 PUBLIC+owner EXECUTE、其他 ACL 与执行前快照一致。

若已按另行授权步骤设置了密码，`DROP ROLE` 会移除角色及密码；需确认不存在活跃会话（必要时由 Owner 另行授权终止会话）。基线库 `dsbit_admin_local` 始终不在操作范围。

## 8. 待 Owner 决定事项（S1-C-B 授权前）

| 编号 | 待决事项 | 方案建议 |
|---|---|---|
| D-S1C-01 | 是否批准执行 S1-C-B（当前 `NOT_GRANTED`） | 待 Owner 审阅本方案后单独明确授权 |
| D-S1C-02 | 执行身份与连接方式（`dsbit_wo03_s1b1_owner` 无 CREATEROLE） | 建议明确授权使用 `postgres` 在目标库单事务执行并留存日志；否则阻塞 |
| D-S1C-03 | 是否同意执行 `REVOKE EXECUTE ON ALL FUNCTIONS IN SCHEMA dsbit_admin FROM PUBLIC` | 建议同意；若不同意，需接受触发器函数 PUBLIC EXECUTE 残余披露 |
| D-S1C-04 | 凭据管理方式与 `pg_hba` 认证确认 | 单列受控步骤，使用秘密存储 + SCRAM；本阶段不改 `pg_hba` |
| D-S1C-05 | 角色 `CONNECTION LIMIT=5` 与超时设置 | 建议按 §2.1；可调整后写入执行版 SQL |
| D-S1C-06 | 表级 SELECT 是否接受对旧列 `product_identities.product_business_key` 的数据库层可读 | 建议按技术方案执行表级 SELECT；如不接受则改为列级授权 |
| D-S1C-07 | 是否另行发起全局 `PUBLIC` 数据库 TEMP / `public` schema USAGE 收敛 | 当前建议不在 S1-C-B 修改，另行评估授权 |
