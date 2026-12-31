# PostgreSQL Role 实例级作用范围评估

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01` |
| 补充阶段 | `S1-C-A-SUPPLEMENT-01` |
| 目标角色（规划，未创建） | `dsbit_business_read` |
| 目标数据库 | `dsbit_wo03_s1b1_test` |
| 状态 | 草案评估，不构成 S1-C-B 授权 |

## 1. 实例级作用范围事实

1. **角色本身是 PostgreSQL 实例（cluster）级对象**：`CREATE ROLE dsbit_business_read` 创建的角色存在于整个 PostgreSQL 实例，不属于单一数据库；角色名、`LOGIN`、`SUPERUSER`、`CREATEDB`、`CREATEROLE`、`INHERIT`、`REPLICATION`、`BYPASSRLS`、`CONNECTION LIMIT` 与角色成员关系均为实例级。无法仅通过 `CREATE ROLE` 把角色限制在某个数据库内。
2. **连接能力受数据库 `CONNECT` 与 `pg_hba` 共同约束**：只要数据库 `datallowconn=true` 且该角色（直接或经 `PUBLIC`）具有 `CONNECT`，并且认证规则允许，角色即可连接该数据库。当前实例除 `template0`（`datallowconn=false`）外，其余 9 个数据库均存在生效的 `PUBLIC CONNECT`；因此 `dsbit_business_read` 若为 `LOGIN` 角色，将具备连接这些数据库的通道。
3. **数据库级/模式级/对象级授权是数据库内作用域**：`GRANT CONNECT ON DATABASE`、`GRANT USAGE ON SCHEMA`、`GRANT SELECT (columns) ON TABLE` 只影响对应数据库内对象；`pg_default_acl` 也是按数据库独立的目录。目标库之外不会因本次 S1-C-B 草案自动获得表/列/模式权限。
4. **角色级 `SET` 与数据库级 `SET` 的区别**：`ALTER ROLE dsbit_business_read SET ...`（不带 `IN DATABASE`）对角色在整个实例的所有数据库连接生效；`ALTER ROLE ... IN DATABASE dsbit_wo03_s1b1_test SET ...` 仅对该数据库生效。若只设置 `IN DATABASE`，角色连接到其他允许 PUBLIC CONNECT 的数据库时不会继承目标库的该设置。
5. **执行身份与角色创建权限是实例级门槛**：既有 S1-C-A 已确认 `dsbit_wo03_s1b1_owner` 没有 `CREATEROLE`/`SUPERUSER`；在实例中仅观察到 `postgres` 具备 `SUPERUSER` 与 `CREATEROLE`。S1-C-B 的实际执行身份仍须 Owner 在授权时明确。
6. **凭据、`pg_hba`、连接配置不在本次补充范围**：无法通过本次核查确认本机认证方式；即使角色属性为 `LOGIN` 且 `PASSWORD NULL`，若 `pg_hba` 允许免密方式，仍可能被本地连接利用。该风险需在 S1-C-B 授权申请中如实披露，另由 Owner 决定是否另行安排凭据/认证/连接配置工作。

## 2. 对 `dsbit_business_read` 的实例级残余风险

按 Owner 简化范围（仅做目标库最小 ACL、不做全局 ACL 清理、不做函数权限清理、不做默认 ACL 改造、不修改 `pg_hba`/凭据/连接配置）：

| 残余项 | 实际情况 | 本次方案处理 | 后续可选的独立收敛方式（非本次授权） |
|---|---|---|---|
| 角色为实例级 | 角色可被整个实例引用 | 仅在目标库授予最小对象权限；角色属性限制为 `LOGIN`、非 superuser、不能建库/建角色/复制/旁路 RLS、`NOINHERIT`、连接数限制 5 | 如需严格隔离，另立授权评估独立实例或连接代理；不在 S1-C-B 范围 |
| 其他数据库 PUBLIC CONNECT | 9/10 数据库生效 PUBLIC CONNECT（含 8 个非模板数据库、template1） | 不修改其他数据库 ACL；在授权申请中披露 | 另行授权按数据库 `REVOKE CONNECT ... FROM PUBLIC` 或 `pg_hba` 限制；当前不做 |
| 目标库 PUBLIC TEMPORARY | 目标库 PUBLIC 有 TEMPORARY | 不清理 PUBLIC；角色 `default_transaction_read_only=on` 作为附加防线；不把它当作写入拒绝的唯一依据 | 另行授权全局 ACL 收敛；当前不做 |
| `public` schema PUBLIC USAGE | `public` schema 对 PUBLIC 有 USAGE | 不清理全局 ACL；目标角色不获得 `dsbit_admin` 以外显式对象权限 | 另行授权评估；当前不做 |
| 函数默认 `PUBLIC EXECUTE` | `dsbit_admin` 3 个触发器函数默认 PUBLIC EXECUTE | 按 Owner 要求不做函数权限清理，保留现状并披露 | 保留披露；本草案不执行 `REVOKE ... FROM PUBLIC` |
| 认证/凭据未确认 | `pg_hba` 不在本次范围；角色密码为 NULL | 不修改 `pg_hba`/凭据/连接配置；作为 S1-C-B 授权前的披露项 | 如需控制登录方式，另行授权配置认证/凭据 |
| 其他数据库对象级 PUBLIC 权限未清点 | 本次仅做实例级 CONNECT/PUBLIC ACL 核查 | 不宣称其他数据库对象安全；授权申请中明确范围限制 | 如需评估，单独授权只读清点 |

## 3. 草案采用的处理策略

- 角色属性保持最小：`LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOREPLICATION NOBYPASSRLS CONNECTION LIMIT 5 PASSWORD NULL`。
- 角色级设置采用**实例级（cluster-wide）角色设置**（仅作用于 `dsbit_business_read` 自身，不影响其他角色）：`default_transaction_read_only=on`、`search_path=pg_catalog`、`statement_timeout='3s'`、`lock_timeout='1s'`、`idle_in_transaction_session_timeout='5s'`。这样即使该角色连接到其他存在 PUBLIC CONNECT 的数据库，默认事务也为只读；但方案仍明确：**写入拒绝的安全验证依据是实际 ACL 检查，而不是只读设置**。
- 目标库内精确授权：`CONNECT` + `dsbit_admin` schema `USAGE` + 五张业务表的列级 `SELECT`（共 66 列，排除 `product_identities.product_business_key`）；不授予其他 schema/表/视图/sequence/函数的显式权限；不修改任何函数 ACL、全局 PUBLIC ACL 或默认 ACL。
- 授权申请中要求 Owner 明确知悉并接受“实例级角色 + 其他数据库 PUBLIC CONNECT”残余；不在本阶段执行任何全局 ACL 收敛。
