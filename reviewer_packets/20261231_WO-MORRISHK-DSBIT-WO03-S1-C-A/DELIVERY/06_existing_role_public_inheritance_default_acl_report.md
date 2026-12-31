# S1-C-A 清点报告：现有角色、PUBLIC 权限、继承关系与默认 ACL

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01`（v1.0） |
| 阶段 | `S1-C-A` |
| 证据 JSON | `03_public_role_acl_default_acl_inventory.json`、`01_instance_database_role_inventory.json` |
| 目标库 | `dsbit_wo03_s1b1_test` |

## 1. 数据库级 ACL

`pg_database` 原始 `datacl IS NULL`（使用默认 ACL），展开后：

| 权限主体 | CONNECT | CREATE | TEMPORARY |
|---|---:|---:|---:|
| `PUBLIC` | 有 | 无 | 有 |
| `dsbit_wo03_s1b1_owner` | 有 | 有 | 有 |

没有其他角色在数据库层级直接持有权限。

## 2. Schema 级 ACL

| Schema | 所有者 | 原始 ACL | 展开后的 PUBLIC 权限 | 展开后的非 PUBLIC 权限 |
|---|---|---|---|---:|
| `dsbit_admin` | `dsbit_wo03_s1b1_owner` | `IS NULL`（默认） | 无 | owner: `USAGE`, `CREATE` |
| `public` | `pg_database_owner` | 非空 | `USAGE` | `pg_database_owner`: `CREATE`, `USAGE` |
| `pg_catalog` | `postgres` | 非空 | `USAGE` | `postgres`: `CREATE`, `USAGE` |
| `information_schema` | `postgres` | 非空 | `USAGE` | `postgres`: `CREATE`, `USAGE` |

补充：`product_read` schema 不存在；没有其他用户自定义 schema。

## 3. `dsbit_admin` 表/视图/sequence ACL

- 当前 `dsbit_admin` 内 20 个关系对象（17 张表 + 3 个视图），其 `relacl` 均为 `IS NULL`（默认 ACL），即默认只有对象所有者 `dsbit_wo03_s1b1_owner` 持有表级全部权限（SELECT/INSERT/UPDATE/DELETE/TRUNCATE/REFERENCES/TRIGGER）。
- 所有对象均 **无 `PUBLIC` 授权、无其他角色显式授权**。
- `dsbit_admin` 内无 sequence（0 个）。

## 4. `dsbit_admin` 函数 ACL

| 函数签名 | 所有者为 | `prosecdef` | `proacl` 原始状态 | 展开后的 ACL |
|---|---|---:|---|---|
| `dsbit_admin.product_documents_unlink_immutable_fn()` | `dsbit_wo03_s1b1_owner` | false | `IS NULL`（默认） | `PUBLIC`: `EXECUTE`；owner: `EXECUTE` |
| `dsbit_admin.products_pbk_immutable_fn()` | `dsbit_wo03_s1b1_owner` | false | `IS NULL`（默认） | `PUBLIC`: `EXECUTE`；owner: `EXECUTE` |
| `dsbit_admin.products_pbk_required_on_insert_fn()` | `dsbit_wo03_s1b1_owner` | false | `IS NULL`（默认） | `PUBLIC`: `EXECUTE`；owner: `EXECUTE` |

说明：三者均为普通触发器函数（`prokind=f`，返回 trigger，非 `SECURITY DEFINER`）。由于 `dsbit_admin` schema 目前没有 `PUBLIC USAGE`，`PUBLIC` 还不能直接进入该 schema 调用函数；但目标角色获得 `dsbit_admin` `USAGE` 后，会同时继承 `PUBLIC` 的 `EXECUTE`，因此方案草案建议撤销这 3 个函数的 `PUBLIC EXECUTE`（由 Owner 在 S1-C-B 审阅决定）。

## 5. 默认 ACL（`pg_default_acl`）

- 全库 `pg_default_acl` 行数为 **0**。
- 未发现任何 `ALTER DEFAULT PRIVILEGES` 形成的默认授权，因此未来新建表/函数在当前状态下不会自动产生额外授予；S1-C-B 也不修改默认 ACL。

## 6. 继承与成员关系

- `pg_auth_members` 仅见 3 条 PostgreSQL 内置 `pg_monitor` 成员关系，不涉及 `dsbit_*` 应用角色。
- `dsbit_wo03_s1b1_owner` 的 `rolinherit=true`，但不属于其他自定义角色；`dsbit_admin_app`、`dsbit_admin_owner`、`dsbit_admin_ro` 均为 `rolinherit=false`。
- 角色侧未发现可传递到目标角色的额外对象权限链。

## 7. 现有角色对 `dsbit_admin` 的有效权限

| 角色 | schema `USAGE` | schema `CREATE` | 五张业务表是否存在任一权限 |
|---|---:|---:|---|
| `dsbit_wo03_s1b1_owner` | true | true | 是（五表均 SELECT/INSERT/UPDATE/DELETE） |
| `postgres` | true | true | 是（超级用户旁路） |
| `dsbit_admin_app` | false | false | 否 |
| `dsbit_admin_owner` | false | false | 否 |
| `dsbit_admin_ro` | false | false | 否 |
| `icpdf_wp02_test_role` | false | false | 否 |
| `tradeprocure_app` | false | false | 否 |

## 8. 与 S1-C-B 相关的风险/待决点

1. **PUBLIC 的数据库 `TEMPORARY` 与 `public` schema `USAGE` 是既有全局默认状态**。`dsbit_business_read` 通过 `PUBLIC` 会继承 `CONNECT`/`TEMPORARY`（以及对 `public`/`pg_catalog`/`information_schema` 的 `USAGE`）。本方案不修改全局 `PUBLIC`，避免影响其他角色；同时通过角色级 `default_transaction_read_only=on` + 服务层 `SET TRANSACTION READ ONLY` 双重限制写风险。若需进一步收敛全局 `PUBLIC`，应另立授权项。
2. **三个函数的 `PUBLIC EXECUTE`**：如上，建议在 S1-C-B 中按草案撤销，但该动作会修改 `PUBLIC` 在这 3 个函数上的 ACL；需 Owner 明确审阅同意。
3. **目标角色 `dsbit_business_read` 当前不存在**；`dsbit_wo03_s1b1_owner` 无 `CREATEROLE`，执行身份需在 S1-C-B 前明确。
