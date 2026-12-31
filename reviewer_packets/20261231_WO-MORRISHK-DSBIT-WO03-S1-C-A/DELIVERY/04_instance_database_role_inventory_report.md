# S1-C-A 只读清点报告：实例、数据库、角色与迁移状态

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01`（v1.0） |
| 阶段 | `S1-C-A`（Owner 已授权只读核查） |
| 核查时间（UTC） | `2026-12-31T01:10:45.182548+00:00` |
| 核查时间（Asia/Shanghai） | `2026-12-31 09:10:45` |
| 证据 JSON | `01_instance_database_role_inventory.json` |
| 只读强制 | 已确认 `SHOW transaction_read_only` = `on`；连接参数 `default_transaction_read_only=on` |
| 当前连接 | `dsbit_wo03_s1b1_test` @ `127.0.0.1:5432`，`current_user=dsbit_wo03_s1b1_owner` |
| 执行状态 | `COMPLETED_PENDING_OWNER_REVIEW` |

## 1. 实例与数据库

| 项目 | 实测值 |
|---|---|
| PostgreSQL 版本 | PostgreSQL 16.10（64-bit，`server_version_num=160010`） |
| 数据库 | `dsbit_wo03_s1b1_test` |
| 数据库所有者 | `dsbit_wo03_s1b1_owner` |
| 编码 / 排序 / 字符分类 | `UTF8` / `C` / `C` |
| 连接限制 / 模板 / 允许连接 | `-1` / `false` / `true` |
| 时区 / `search_path` | `Asia/Shanghai` / `"$user", public` |
| 数据库 ACL 原始状态 | `acl_is_null=true`（默认 ACL 生效） |
| 数据库 ACL 展开 | `PUBLIC`: `CONNECT`, `TEMPORARY`；`dsbit_wo03_s1b1_owner`: `CONNECT`, `CREATE`, `TEMPORARY` |

## 2. Schema 与对象数量

- 数据库内 schema 共 4 个：`dsbit_admin`、`information_schema`、`pg_catalog`、`public`。
- `product_read` schema **不存在**。
- `dsbit_admin` 对象清点：**17 张表、3 个视图、0 个 sequence、3 个函数**；全部属于 `dsbit_admin` 命名空间，所有者均为 `dsbit_wo03_s1b1_owner`。
- 其他非系统 schema 未发现业务表/视图：`other_schema_tables=[]`。

### `schema_migrations` 当前登记（只读查询）

| version | description | applied_by | applied_at |
|---|---|---|---|
| `0004A_s1_pbk_expand` | S1 PBK expand migration | `dsbit_wo03_s1b1_owner` | `2026-12-31 08:57:55.228903+08` |
| `0004B_s1_pbk_enforce` | S1 PBK NOT NULL enforcement migration | `dsbit_wo03_s1b1_owner` | `2026-12-31 08:57:55.228903+08` |
| `0005_s1_version_link_foundation` | S1 version and link foundation migration | `dsbit_wo03_s1b1_owner` | `2026-12-31 08:57:55.228903+08` |

## 3. 角色清点（实例级共 21 个角色）

### 3.1 非内置/应用相关角色属性

| 角色 | LOGIN | INHERIT | SUPER | CREATEDB | CREATEROLE | REPLICATION | BYPASSRLS | CONN LIMIT |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `dsbit_wo03_s1b1_owner` | true | true | false | false | false | false | false | -1 |
| `dsbit_admin_app` | true | false | false | false | false | false | false | -1 |
| `dsbit_admin_owner` | false | false | false | false | false | false | false | -1 |
| `dsbit_admin_ro` | true | false | false | false | false | false | false | -1 |
| `icpdf_wp02_test_role` | true | true | false | false | false | false | false | -1 |
| `tradeprocure_app` | false | true | false | false | false | false | false | -1 |
| `postgres` | true | true | true | true | true | true | true | -1 |
| `dsbit_business_read` | **不存在** | — | — | — | — | — | — | — |

其余 14 个角色为 PostgreSQL 内置 `pg_*` 角色（`pg_monitor`、`pg_read_all_data`、`pg_read_all_settings`、`pg_read_server_files`、`pg_write_all_data` 等），未列入本次新建范围。

### 3.2 角色成员关系

- 全实例 `pg_auth_members` 仅 3 条成员关系：`pg_monitor` 分别继承 `pg_read_all_settings`、`pg_read_all_stats`、`pg_stat_scan_tables`（grantor 为 `postgres`）。
- 未发现任何自定义角色之间的成员关系；`dsbit_wo03_s1b1_owner` 不属于其他角色。

## 4. 当前五个业务表的行数（只读快照，供 S1-C-B 前后比对）

| 表 | 当前行数 |
|---|---:|
| `dsbit_admin.products` | 3 |
| `dsbit_admin.product_identities` | 2 |
| `dsbit_admin.documents` | 5 |
| `dsbit_admin.document_versions` | 7 |
| `dsbit_admin.product_documents` | 3 |

## 5. 关键结论

1. `dsbit_business_read` 当前确实不存在，可在后续 S1-C-B 中按前置检查新建。
2. 当前连接角色 `dsbit_wo03_s1b1_owner` **没有 `CREATEROLE` 和 `SUPERUSER`**；S1-C-B 的 `CREATE ROLE` 不能由该角色直接完成，必须由具备 `CREATEROLE` 或 `SUPERUSER` 的角色执行（当前实例仅观察到 `postgres` 具备该能力）。这是 S1-C-B 的前置执行身份问题，不是 S1-C-A 的写操作。
3. 目标库 `dsbit_admin` 命名空间与业务对象均由 `dsbit_wo03_s1b1_owner` 拥有，基线对象归属清晰；本阶段没有触碰 `dsbit_admin_local`。
