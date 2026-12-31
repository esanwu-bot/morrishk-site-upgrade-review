# `dsbit_business_read` 专用只读角色与最小 ACL 方案 v1.1（修订草案，未执行）

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01`（v1.1 修订） |
| 方案状态 | `PROPOSED_NOT_APPROVED`（待 Owner 针对性复核/授权） |
| 对应阶段 | `S1-C-B`，当前状态 `NOT_GRANTED` |
| 目标环境 | `dsbit_wo03_s1b1_test`（PostgreSQL 16.10，`127.0.0.1:5432`） |
| 目标角色（规划，当前不存在） | `dsbit_business_read` |
| 配套执行 SQL（未执行） | `06_s1c_b_role_acl_DRAFT_v1.1_NOT_EXECUTED.sql` |
| 配套回滚 SQL（未执行） | `07_s1c_b_rollback_DRAFT_v1.1_NOT_EXECUTED.sql` |
| 配套验证清单 | `08_s1c_b_verification_checklist_v1.1.md` |
| 授权申请 | `09_s1c_b_authorization_request_v1.1.md` |

## 1. 修订摘要（相对 v1.0）

| 修订项 | v1.0 旧设计 | v1.1 新设计（Owner 简化范围） |
|---|---|---|
| 五张业务表 SELECT | 表级 `SELECT`，旧列在数据库层可读 | **列级 `SELECT`，共 66 列，明确排除 `product_identities.product_business_key`**；不授予表级 `SELECT` |
| 函数权限 | 草案含 `REVOKE EXECUTE ON ALL FUNCTIONS IN SCHEMA dsbit_admin FROM PUBLIC` | **不执行该 REVOKE，不做函数权限清理**；3 个触发器函数保留现状 `PUBLIC EXECUTE` 并披露 |
| 全局 ACL | 保留 PUBLIC 默认但未充分评估其他数据库 | 补充实例级数据库 CONNECT/PUBLIC ACL 核查；**仍不做全局 ACL 清理**；披露其他数据库 PUBLIC CONNECT 残余 |
| 角色设置作用域 | 数据库级 `IN DATABASE` 设置 | 改为**仅作用于新角色的 cluster-wide 角色设置**，使其他数据库连接也默认只读；目的仍为附加防线 |
| 回滚 | 含 `DROP OWNED BY dsbit_business_read` 和 `GRANT EXECUTE ON ALL FUNCTIONS ... TO PUBLIC` | **重写为精确限定撤销**：目标库 CONNECT、schema USAGE、五表指定列 SELECT、五表表级权限；校验角色无对象后 `DROP ROLE`；**不使用 `DROP OWNED`，不执行 `GRANT EXECUTE ON ALL FUNCTIONS`** |
| 写入拒绝依据 | 曾强调只读设置 | 保留 `default_transaction_read_only=on`，但**安全验证依据明确为实际 ACL 拒绝写入**（列级 SELECT 白名单、无写权限、无其他对象授权） |
| 凭据/`pg_hba`/连接配置 | 单列方案 | 明确**不在本次补充范围**，本草案不修改、不推断、不记为已确认 |

## 2. 角色属性与设置（精确值）

### 2.1 角色属性

| 属性 | 方案值 | 说明 |
|---|---|---|
| 角色名 | `dsbit_business_read` | 与配置契约 `REQUIRED_READ_DB_ROLE` 一致；实例级角色 |
| `LOGIN` | true | 作为 `DSBIT_V1_READ_DATABASE_URL` 用户名，需要连接能力 |
| `SUPERUSER` | false | 非超级用户 |
| `CREATEDB` | false | 不允许创建数据库 |
| `CREATEROLE` | false | 不允许管理角色 |
| `INHERIT` | false（`NOINHERIT`） | 不继承未来误授的角色成员权限；当前无成员关系 |
| `REPLICATION` | false | 不允许复制连接 |
| `BYPASSRLS` | false | 五张目标表当前未启用 RLS |
| `CONNECTION LIMIT` | 5 | 限制该角色实例级并发连接数 |
| 密码 | SQL 中 `PASSWORD NULL` | 不嵌入任何凭据；认证/凭据配置不在本次范围 |

### 2.2 角色级设置（仅 `dsbit_business_read`，cluster-wide）

| 设置 | 值 | 作用域与说明 |
|---|---|---|
| `default_transaction_read_only` | `on` | 角色在实例各数据库的默认事务只读；作为附加防线，**不是写入拒绝的唯一依据** |
| `search_path` | `pg_catalog` | 避免默认 `public` schema 优先解析；读取 SQL 显式限定 `dsbit_admin.*` |
| `statement_timeout` | `'3s'` | 与 Business Read 3000ms 查询超时一致 |
| `lock_timeout` | `'1s'` | 限制只读查询等锁时间 |
| `idle_in_transaction_session_timeout` | `'5s'` | 限制空闲事务占用连接 |

说明：角色设置通过 `ALTER ROLE dsbit_business_read SET ...`（不带 `IN DATABASE`）仅施加于新角色自身，不修改其他角色、不修改数据库级默认配置，也不修改 `pg_hba`/凭据/连接配置。

## 3. 精确授权清单（S1-C-B 执行内容）

### 3.1 数据库与 Schema

| 对象 | 授权 | 明确说明 |
|---|---|---|
| `DATABASE dsbit_wo03_s1b1_test` | `GRANT CONNECT TO dsbit_business_read` | 仅目标库显式连接；不修改任何其他数据库 ACL、不修改 PUBLIC ACL |
| `SCHEMA dsbit_admin` | `GRANT USAGE TO dsbit_business_read` | 仅目标 schema 的 USAGE；不授予 `CREATE`；不授予其他 schema 显式权限 |
| 其他数据库/schema | 不授予、不修改 | 实例级角色仍可通过其他数据库既有 `PUBLIC CONNECT` 连接，见 §5 残余披露 |

### 3.2 五张业务表：列级 `SELECT`（共 66 列）

> 以下列清单与 S1-C-A 的 Business Read 源码白名单一致；不授予表级 `SELECT`；不授予 `INSERT/UPDATE/DELETE/TRUNCATE/REFERENCES/TRIGGER`。

| 表 | 授权列数 | 列清单（均为 `SELECT`） | 排除列 |
|---|---:|---|---|
| `dsbit_admin.products` | 15 | `product_id`, `lifecycle_stage`, `product_label`, `description`, `current_identity_id`, `product_business_key`, `data_version`, `row_version`, `withdrawal_kind`, `allow_withdrawn_restore`, `last_publication_sync`, `scope`, `created_by`, `created_at`, `updated_at` | 无 |
| `dsbit_admin.product_identities` | 16 | `identity_id`, `product_id`, `mpn_raw`, `brand_raw`, `mpn_norm`, `brand_norm`, `normalizer_version`, `identity_state`, `active`, `confirmed_by`, `confirmed_at`, `change_reason`, `conflict_note`, `source_document_id`, `created_at`, `updated_at` | **`product_business_key`（旧列，明确排除）** |
| `dsbit_admin.documents` | 9 | `document_id`, `title`, `source_type`, `data_origin`, `synthetic_notice`, `current_version_id`, `created_by`, `created_at`, `updated_at` | 无 |
| `dsbit_admin.document_versions` | 16 | `version_id`, `document_id`, `document_version`, `file_sha256`, `version_state`, `note`, `source_file`, `source_file_size_bytes`, `parse_status`, `qc_status`, `evidence_count`, `current_parser_run_id`, `registered_at`, `changed_at`, `changed_by`, `is_archived` | 无 |
| `dsbit_admin.product_documents` | 10 | `link_id`, `product_id`, `document_id`, `relation_role`, `linked_by`, `reason`, `linked_at`, `unlinked_at`, `unlinked_by`, `unlink_reason` | 无 |

合计：5 张表、66 个列级 `SELECT`；`product_identities` 实际 17 列中仅排除 1 列 `product_business_key`，其余 16 列均授权。所有 Business Read SQL 的 `SELECT`/`WHERE`/`ORDER BY` 引用列均在上述白名单中。

### 3.3 明确不授予/不修改的范围

| 范围 | 处理 |
|---|---|
| 五张表的表级权限 | 不授予表级 `SELECT`；对 `INSERT`、`UPDATE`、`DELETE`、`TRUNCATE`、`REFERENCES`、`TRIGGER` 不授予，并在草案中对目标角色做显式 `REVOKE` 兜底（仅目标角色、仅五张表） |
| `dsbit_admin` 其余 12 张表、3 个视图、0 个 sequence | 不授予任何显式权限，不修改其 ACL |
| `dsbit_admin` 3 个触发器函数 | **不做函数权限清理**：不执行 `REVOKE EXECUTE ON ALL FUNCTIONS IN SCHEMA dsbit_admin FROM PUBLIC`；不授予目标角色显式函数权限；现状 `PUBLIC EXECUTE` 保留并披露 |
| 其他数据库 `PUBLIC CONNECT/TEMPORARY` | 不做全局 ACL 清理，不修改 |
| `public` schema 的 `PUBLIC USAGE` | 不做全局 ACL 清理，不修改 |
| `pg_default_acl` / `ALTER DEFAULT PRIVILEGES` | 不修改、不执行 |
| `product_read` | 不创建、不授权、不读取 |
| 凭据、`pg_hba`、连接配置、`DSBIT_V1_READ_DATABASE_URL` | 不在本次补充范围；不修改、不配置 |

## 4. 实例级作用范围与残余披露

依据补充只读核查（`01_instance_database_connect_public_acl_inventory.json`、`02`/`03` 报告）：

1. PostgreSQL 角色是实例级对象；`dsbit_business_read` 虽然只在 `dsbit_wo03_s1b1_test` 获得对象权限，但角色本身存在于整个实例。
2. 当前实例 10 个数据库中有 9 个存在生效的 `PUBLIC CONNECT`（8 个非模板数据库全部包含在内，另有 `template1`）；仅 `template0` 因 `datallowconn=false` 不可连接。因此具备 `LOGIN` 的新角色在其他允许 PUBLIC CONNECT 且认证规则允许的数据库上具有连接通道。
3. 其他数据库不会因本草案自动获得表/列/模式授权；但其他数据库内部对象级 PUBLIC 权限不在本次“必要实例级 CONNECT 核查”范围内，未清点，不宣称其安全。
4. 按 Owner 简化范围，本草案**不修改其他数据库 PUBLIC ACL、不修改 `pg_hba`/凭据/连接配置、不做全局 ACL 清理**；上述“实例级登录角色 + 其他数据库 PUBLIC CONNECT”作为需要在 S1-C-B 授权申请中明确知悉的残余披露。
5. 目标库 `PUBLIC CONNECT/TEMPORARY` 与 `public` schema `PUBLIC USAGE` 同样保持现状，不做全局清理；目标角色对这些 PUBLIC 权限的继承是既有默认状态。

## 5. 执行身份、凭据与 `pg_hba` 边界

- **执行身份前置**：`dsbit_wo03_s1b1_owner` 无 `CREATEROLE`/`SUPERUSER`，不能执行 `CREATE ROLE`/`ALTER ROLE`；实例中仅观察到 `postgres` 具备 `SUPERUSER`+`CREATEROLE`。拟请 Owner 在授权时明确允许由 `postgres` 在目标库单事务执行；执行日志必须记录实际 `current_user`。不通过给 `dsbit_wo03_s1b1_owner` 授予 `CREATEROLE` 来绕过。
- **凭据/认证**：本草案包含 `PASSWORD NULL`，不包含任何密码；凭据设置、`pg_hba`、连接配置不在本次补充范围，未修改也未确认认证方式。对外宣称前必须保留披露：若本机认证规则允许免密连接，新 `LOGIN` 角色可能无需密码即可连接；该问题不由本 SQL 草案解决，需 Owner 另行安排或接受。
- `DSBIT_V1_READ_DATABASE_URL` 不在本草案设置；后续连接配置变更需单独授权。

## 6. 写入拒绝验证策略（实际 ACL 为依据）

保留角色级 `default_transaction_read_only=on` 作为纵深防御，但 S1-C-B 执行后的安全验证**以实际 ACL 检查为准**：

1. 66 个白名单列逐一验证 `has_column_privilege('dsbit_business_read', table, column, 'SELECT') = true`。
2. 排除列 `product_identities.product_business_key` 验证 `SELECT = false`；五张表验证 `has_column_privilege`/`has_any_column_privilege` 的写权限（INSERT/UPDATE）为 false，表级 `INSERT/UPDATE/DELETE/TRUNCATE/REFERENCES/TRIGGER` 为 false。
3. 通过 `pg_class.relacl` 的 `aclexplode` 确认五张表无目标角色的表级 `SELECT` 条目（仅有列级 `attacl` 授权）。
4. 其余表/视图/sequence 无目标角色 ACL 条目；无函数显式 ACL 变更；函数 ACL 前后一致（保留 `PUBLIC EXECUTE`）。
5. 其他数据库 `pg_database` ACL 前后对比：除目标库新增目标角色 `CONNECT`（及其回滚语义）外，无其他数据库 ACL 变化；不修改 PUBLIC。
6. 若后续 S1-C-C 获授权，再实际尝试写入测试作为功能验证；本次 S1-C-B 不依赖写操作测试，只读验证 ACL 拒绝写入。

## 7. 回滚方案（精确限定，不使用 `DROP OWNED`）

回滚草案见 `07_s1c_b_rollback_DRAFT_v1.1_NOT_EXECUTED.sql`，设计原则：

1. 前置断言：目标库正确、执行者具有角色管理权限、角色存在、角色在目标库不拥有任何对象（检查 `pg_class`/`pg_namespace`/`pg_proc` owner）；若发现角色拥有对象则**拒绝回滚并停止**，不使用广泛清理。
2. 精确撤销：逐表 `REVOKE SELECT (66 列清单) ON TABLE ... FROM dsbit_business_read`；对五张表 `REVOKE ALL PRIVILEGES ON TABLE ... FROM dsbit_business_read` 兜底表级项；`REVOKE USAGE ON SCHEMA dsbit_admin FROM dsbit_business_read`；`REVOKE CONNECT ON DATABASE dsbit_wo03_s1b1_test FROM dsbit_business_read`。
3. **不使用 `DROP OWNED BY ...`**；**不执行 `GRANT EXECUTE ON ALL FUNCTIONS ...`**（因为 S1-C-B 未修改任何函数 ACL，无需恢复）。
4. 确认无残留目标角色 ACL 后 `DROP ROLE dsbit_business_read`；角色级设置随之移除。
5. 说明：PostgreSQL 在显式 GRANT/REVOKE 后可能保留具体 ACL 数组表现形式而非恢复 `NULL`，但应确保语义权限集合与执行前一致（目标库只恢复既有 owner/PUBLIC 权限，目标角色不存在）；只读验证检查语义 ACL 与目标对象归属。其他数据库 ACL 未被修改，无需回滚。

## 8. 停止条件

执行中如出现以下任一情况立即 `ROLLBACK` 并停止，保留日志：

- 目标库/执行身份不符；角色已存在；schema/表/列结构或所有者偏离预期；`schema_migrations` 行数非 3。
- 任何 SQL 错误或权限不足；发现任何未预期的现有 ACL、函数 ACL、默认 ACL 或其他数据库 ACL 变化。
- 回滚前置检查发现角色拥有对象，或 `DROP ROLE` 因残留依赖失败。

## 9. 状态与边界

- 本方案、SQL、验证清单和授权申请均为 **未执行状态**；S1-C-B `NOT_GRANTED`，S1-C-C `NOT_GRANTED`，S1-C-D `NOT_GRANTED`。
- 本次补充工作只做只读核查和文档/SQL 草案修订；未创建/修改角色，未执行 GRANT/REVOKE/DDL/DML，未修改凭据/`pg_hba`/连接配置，未修改 `dsbit_admin_local`。
