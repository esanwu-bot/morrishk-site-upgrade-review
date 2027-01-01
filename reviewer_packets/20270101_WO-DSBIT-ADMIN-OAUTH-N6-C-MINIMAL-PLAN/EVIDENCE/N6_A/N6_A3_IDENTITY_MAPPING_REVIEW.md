# N6-A3 PostgreSQL 身份映射只读核验报告

| 项目 | 内容 |
|---|---|
| 所属工作令 | `WO-DSBIT-ADMIN-OAUTH-N6-LOCAL-INTEGRATION-01`（v1.1）阶段 **N6-A3** |
| 授权状态 | N6-A3 本轮获 `GRANTED`（仅本地只读核验）；N6-B / N6-C 仍 `NOT_GRANTED` |
| 目标数据库 | `postgresql://127.0.0.1:5432/dsbit_production_pilot_local`（应用角色 `dsbit_admin_app`） |
| **A3 总结论** | **`PASS_WITH_DISCLOSURE`**（PG 侧 `prod_mgr` 存在、启用、未锁定，其 `user_id` 与 N4 历史记录的 Keycloak Claim 值精确一致；披露：Keycloak 当前实时属性值因 A2 `BLOCKED` 尚未在线核实） |
| 检查时间 | 2027-01-01T14:07:03+08:00（脚本执行本地时间） |

---

## 1. 证据来源与只读事务证明

- **执行方式**：使用 Python `psycopg` 直连 `127.0.0.1:5432` 的 PostgreSQL（本地原生进程，未使用容器）。执行脚本与原始结果文件均位于仓库外的 scratch 目录，以下路径均已核实存在：
  - 执行脚本：`E:\workspace\.scratch\run_a3_pg_readonly.py`
  - 原始结果 JSON：`E:\workspace\.scratch\n6-a3-evidence.json`

### 事务与只读保护（实测读回）
1. 连接时使用 `autocommit=True`，随后立即显式执行 `BEGIN READ ONLY`（数据库服务端强制只读事务）；
2. 第一条语句 `SHOW transaction_read_only` **实测返回 `on`**（脚本中有强断言，非 `on` 直接抛错终止）；
3. 连接串设置 `options="-c statement_timeout=5000"`（5 秒语句超时兜底）与 `connect_timeout=5`；
4. 所有查询在 `finally` 中执行 **`ROLLBACK`** 后 `conn.close()` 结束连接，**零 COMMIT、零写入**；
5. 数据库环境自检 SQL（`SELECT current_database(), current_user, session_user, host(inet_server_addr()), inet_server_port()`）实测返回：
   - `current_database = "dsbit_production_pilot_local"`
   - `current_user = "dsbit_admin_app"`，`session_user = "dsbit_admin_app"`（与 Pilot Admin 应用角色一致）
   - `server_addr = "127.0.0.1"`，`server_port = 5432`

### 凭据使用说明（未读取任何密码 Secret 文件）
- 连接前只读检查了本机 `pg_hba.conf` 非注释行，确认本地 PostgreSQL 既有规则对 `127.0.0.1/32` 为 `trust`（免密回环认证，这是 pilot 阶段就已存在并在 `LOCAL_PILOT_BASELINE.md` 披露的本地配置）。
- 因此本次 A3 连接**没有读取任何密码文件、没有密码输入、没有打印任何 DSN 密码**。`trust` 仅限本地回环，不是生产配置，本次未修改它。

---

## 2. 实际执行的 SQL 清单（全部 SELECT，显式非敏感列名，绝不使用 `SELECT *`）

按执行顺序完整列出（参数值非 Secret）：
1. `BEGIN READ ONLY`（事务控制，非数据写入）
2. `SHOW transaction_read_only`
3. `SELECT current_database(), current_user, session_user, host(inet_server_addr()), inet_server_port()`
4. `SELECT to_regclass('dsbit_admin.users')::text`
5. `SELECT column_name FROM information_schema.columns WHERE table_schema='dsbit_admin' AND table_name='users' ORDER BY ordinal_position`（**只取列名元数据**）
6. `SELECT count(*) FROM dsbit_admin.users`（仅用户总数，未拉取其他用户记录）
7. 按用户名精确查询 `prod_mgr`：
   `SELECT user_id, username, roles, active, failed_login_count, locked_until FROM dsbit_admin.users WHERE username = %s ORDER BY user_id`（参数 `'prod_mgr'`）
8. 按历史 Claim 值精确查询 `user_id`（验证该键对应的就是 `prod_mgr`）：
   `SELECT user_id, username, roles, active, failed_login_count, locked_until FROM dsbit_admin.users WHERE user_id = %s`（参数 `'SEED-PROD_MGR'`）
9. `ROLLBACK`（事务控制）→ 关闭连接

- **未读取任何敏感列**：`dsbit_admin.users` 表本身只有 8 个列：`user_id, username, display_name, roles, active, failed_login_count, locked_until, created_at`；不含 `password` / `secret` / `token` / `totp` 类列。本次 SELECT 更进一步只显式选取其中 6 个非敏感状态列（未选 `display_name` 和 `created_at`）。
- 未查询 `audit_events` 内容，未做任何 INSERT/UPDATE/DELETE/DDL/权限变更。

---

## 3. 实测读回结果（来自真实本地 PostgreSQL）

### 3.1 表存在与总体状态
- `dsbit_admin.users` 表存在：`to_regclass` 非空，`users_table_exists = true`。
- `secret_like_columns_present = []`（列名中无任何密码/Secret/Token/TOTP 字样）。
- 用户表总记录数 `users_total_count = 5`。

### 3.2 `prod_mgr` 用户记录（按 `username='prod_mgr'` 查询恰好 1 行）

| 字段 | 实测值 | 说明 |
|---|---|---|
| `user_id` | `SEED-PROD_MGR` | PG 中该 Admin 用户的真实主键值 |
| `username` | `prod_mgr` | 精确匹配 |
| `roles` | `["R2"]` | 产品管理员角色 `R2` |
| `active` | `true` | 账号已启用 |
| `failed_login_count` | `0` | 当前无失败计数累积 |
| `locked_until` | `null`（计算 `is_locked_now = false`） | 当前未锁定 |

### 3.3 按 `user_id = 'SEED-PROD_MGR'` 精确反查
- 命中行数：`match_count = 1`；
- 该行 `username = "prod_mgr"`，`active = true`，`roles = ["R2"]` —— 说明 `user_id='SEED-PROD_MGR'` 精确对应的就是 `prod_mgr`，没有歧义、没有其他用户占用该 ID。

### 3.4 与 Keycloak Claim 的比对结果

| 比对项 | 值 | 结论 |
|---|---|---|
| PG `prod_mgr` 的真实 `user_id`（本轮在线实测） | `SEED-PROD_MGR` | 已在线确认 |
| Keycloak `dsbit_admin_user_id`（**历史记录值**，来自 N4-B1 读回与 N4-D 实测） | `SEED-PROD_MGR` | 历史值 |
| PG `user_id` 与历史 Claim 值是否字符串完全相等 | **相等（`true`）** | 与历史记录映射一致 |
| Keycloak **当前运行中的实时属性值**是否已核实 | **未核实（`live_keycloak_claim_verified = false`）** | 因 A2 `BLOCKED`（Keycloak 8081 未运行）无法读取当前在线属性 |

### 停止条件核验（Owner A3 约束第 5 条 & 工作令 v1.1 第 8 条）
- 用户不存在？**否**（恰好 1 行）。
- 账号状态异常（停用/锁定）？**否**（`active=true`、`locked_until=null`、`failed_login_count=0`）。
- 权限不足？**否**（应用角色 `dsbit_admin_app` 正常读取全部所需列）。
- 映射不一致？**与历史记录 Claim 一致**；但因 Keycloak 实时值未在线读取，**无法排除当前运行中 Keycloak 属性后来被改过或尚未持久化的风险**（H2 `dev-file` 已落盘文件存在，但在线值需 A2 补查确认）。
- 本次核验未触发停止条件，没有做任何数据修复，也没有去推断替代映射（仅执行上述 2 个精确映射 SELECT）。

---

## 4. 未检查事项（明确不覆盖）

1. **Keycloak 当前实时用户属性 `dsbit_admin_user_id`**（依赖 A2，当前 `BLOCKED` / `NOT_VERIFIED`）；
2. Keycloak `prod_mgr` 当前 TOTP MFA 是否仍有效配置（依赖 A2）；
3. 其他 4 个用户的具体 `user_id` / 角色明细（按最小必要原则只取了 `count=5`，未拉取其他用户行）；
4. PostgreSQL 内 `prod_mgr` 当前密码哈希或任何 Secret（明确禁止，且表中无密码列）；
5. 真实 OIDC 登录与 `PostgresAdminStore.get_user` 的真实联调（属于 N6-C，`NOT_GRANTED`）；
6. 全量 pytest / PG E2E（A3 不是测试阶段，未运行 pytest）。

---

## 5. 披露事项

1. **对历史记录一致 vs 实时一致的区别（核心披露）**：本报告确认 PG 侧 `prod_mgr.user_id = 'SEED-PROD_MGR'` 是真实存在且启用的，但它只是与 **N4 时 Keycloak 属性记录值**一致。**只有等 Keycloak 8081 恢复运行并由 A2 补做在线 `GET /admin/realms/.../users` 读到同一属性值后，才能把 G1 用户映射标记为“当前双向实时确认一致”。**
2. **本地 PG `trust` 认证披露**：本地 PostgreSQL 16 对 `127.0.0.1` 回环采用既有 `trust` 免密规则，连接本地库无需密码；该规则为环境原有配置，本次只读未修改，且仅限本地测试环境。
3. **`user_id` 带 `SEED-` 前缀的来源说明**：PG 中 `prod_mgr` 的 `user_id` 为 `SEED-PROD_MGR` 是既有 pilot 数据库内已存在的数据（总用户数 5 与历史种子结构吻合）。本次 N6-A3 严格遵守“不 Seed、不建用户、不改用户数据”，未新增、修改或重命名任何用户。N6-C 若真实以 `dsbit-admin-login` 登录成功，会直接命中这条既有用户记录并映射为 `R2` 权限，不会触发创建用户。

---

## 6. 后续衔接

- A3 已完成，结论 **`PASS_WITH_DISCLOSURE`**；停止相关操作，停在 N6-A 只读核验边界内。
- N6-B（最小代码适配）、N6-C（真实本地联调）仍为 **`NOT_GRANTED`**。
- 下一步可选路径（需 Owner 决定）：
  1. Owner 启动 Keycloak 或单独授权启动 Keycloak 后，补做一次 **N6-A2 只读补核**（此时 A1、A2、A3 全部闭环，再产出 v1.1 第 4 节汇总报告 `N6_READONLY_PREFLIGHT_REPORT.md`）；
  2. 由 Owner 根据 A1–A3 报告决定下一步是否授权 N6-B 最小适配或单独处理 Keycloak 启动事项。
