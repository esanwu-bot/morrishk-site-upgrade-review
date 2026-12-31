# S1-C-B 前后只读验证清单 v1.1（未执行）

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01`（v1.1 修订） |
| 适用阶段 | S1-C-B 执行前/后只读验证（**S1-C-B 当前 `NOT_GRANTED`，本清单尚未执行**） |
| 目标数据库 | `dsbit_wo03_s1b1_test` |
| 目标角色 | `dsbit_business_read`（拟创建，当前不存在） |
| 安全验证依据 | **实际 ACL 拒绝写入及精确列级授权**；`default_transaction_read_only=on` 仅作附加防线 |
| 凭据/`pg_hba`/连接配置 | 不在本次范围，不验证、不修改 |

## 1. 执行前只读检查（Pre-Check）

| 编号 | 检查项 | 预期/判定 |
|---|---|---|
| PRE-01 | 当前数据库与执行身份 | `current_database()='dsbit_wo03_s1b1_test'`；实际执行者需具备 `SUPERUSER` 或 `CREATEROLE`（当前建议候选 `postgres`，须 Owner 授权）；日志记录 `current_user` |
| PRE-02 | 只读基线 | 执行前会话 `SHOW transaction_read_only=on`；复用 S1-C-A 既有证据，不重复已完成对象核查 |
| PRE-03 | 目标角色不存在 | `pg_roles` 无 `dsbit_business_read`；`pg_auth_members` 无相关成员关系 |
| PRE-04 | 目标对象状态 | `dsbit_admin` schema 存在且 owner=`dsbit_wo03_s1b1_owner`；五张目标表存在且 owner 均为 `dsbit_wo03_s1b1_owner`；五表列数分别为 15/17/9/16/10（共 67 列，含待排除旧列） |
| PRE-05 | 迁移与默认 ACL | `schema_migrations` 为 3 行；目标库 `pg_default_acl` 为 0 行；`product_read` schema 不存在 |
| PRE-06 | 函数/全局 ACL 基线快照 | 记录 `dsbit_admin` 3 个函数 ACL（当前为 owner+PUBLIC EXECUTE）；记录实例 `pg_database` 10 个数据库 ACL（使用 `01_instance_database_connect_public_acl_inventory.json` 作为基线），确认 S1-C-B 不改任何其他数据库/PUBLIC/默认 ACL |
| PRE-07 | 对象所有权/结构 | 记录五表列/约束/索引/触发器及对象所有者快照，用于执行后对比；确认角色当前不存在，无法拥有对象 |

## 2. S1-C-B 执行后只读检查（Post-Check）

### 2.1 角色属性、设置与成员关系

| 编号 | 检查项 | 预期/判定 |
|---|---|---|
| POST-01 | 角色存在与属性 | `pg_roles` 存在 `dsbit_business_read`：`rolcanlogin=true`、`rolsuper=false`、`rolcreatedb=false`、`rolcreaterole=false`、`rolinherit=false`、`rolreplication=false`、`rolbypassrls=false`、`rolconnlimit=5` |
| POST-02 | 角色成员关系 | `pg_auth_members` 中 `dsbit_business_read` 既不是任何角色成员，也无任何成员加入该角色 |
| POST-03 | 角色级设置 | `pg_db_role_setting` 中该角色存在 `setdatabase=0` 设置：`default_transaction_read_only=on`、`search_path=pg_catalog`、`statement_timeout=3s`、`lock_timeout=1s`、`idle_in_transaction_session_timeout=5s`；仅该角色生效 |
| POST-04 | 凭据/认证边界 | 不检查、不设置、不修改密码/`pg_hba`/连接配置；保持 `PASSWORD NULL` 的初始状态说明，凭据另行授权 |

### 2.2 数据库、schema 与其他数据库未越界

| 编号 | 检查项 | 预期/判定 |
|---|---|---|
| POST-05 | 目标库显式权限 | `has_database_privilege('dsbit_business_read','dsbit_wo03_s1b1_test','CONNECT')=true`；`CREATE=false`；`pg_database` 中目标库仅新增该角色 `CONNECT`（及既有 PUBLIC/owner 权限），PUBLIC 权限未改变 |
| POST-06 | 目标 schema 权限 | `has_schema_privilege('dsbit_business_read','dsbit_admin','USAGE')=true`、`CREATE=false`；`dsbit_admin` 的 `nspacl` 展开后目标角色只有 `USAGE`，无其他权限；schema owner 仍为 `dsbit_wo03_s1b1_owner` |
| POST-07 | 其他 schema 无显式授权 | 目标角色在 `public`、`pg_catalog`、`information_schema` 等无显式新增 ACL 条目（继承既有 PUBLIC 默认权限的披露保持不变）；不修改 `public` schema ACL |
| POST-08 | 其他数据库 ACL 未变化 | 重新只读读取 `pg_database` 全实例 ACL，与 `PRE-06` 基线对比：除目标库目标角色 `CONNECT` 外，其他 9 个数据库 ACL、所有 PUBLIC 权限均逐项一致；`template0` 仍 `datallowconn=false` |
| POST-09 | 全局/默认 ACL 未变化 | 未修改任何函数 ACL；未修改 `pg_default_acl`（仍 0 行）；未执行任何其他数据库/`PUBLIC`/默认 ACL 变更 |

### 2.3 五张表列级 SELECT 精确性（66 列）

| 编号 | 检查项 | 预期/判定 |
|---|---|---|
| POST-10 | 白名单列全部可读 | 对 66 个白名单列逐列执行 `has_column_privilege('dsbit_business_read', 'dsbit_admin.<table>', '<column>', 'SELECT')` = true（五表列数：15+16+9+16+10=66） |
| POST-11 | 旧列明确不可读 | `has_column_privilege('dsbit_business_read', 'dsbit_admin.product_identities', 'product_business_key', 'SELECT') = false`；该列 `pg_attribute.attacl` 无目标角色授权 |
| POST-12 | 无表级 SELECT 授权 | 对五张表 `pg_class.relacl` 用 `aclexplode(COALESCE(relacl, acldefault('r', relowner)))` 展开：不存在目标角色的表级 `SELECT` 或其他表级权限条目；五表 `attacl` 仅有 66 个白名单列的 `SELECT` 授权，无其他列/权限条目 |
| POST-13 | 其他 12 表/3 视图/0 sequence 无授权 | 其余表、视图、sequence 的 `relacl`/`attacl` 展开不存在目标角色 ACL 条目；`has_any_column_privilege(role, obj, 'SELECT')=false`（对非目标对象逐项检查） |

### 2.4 实际 ACL 拒绝写入（安全验证依据）

| 编号 | 检查项 | 预期/判定 |
|---|---|---|
| POST-14 | 表级写/管理权限拒绝 | 对五张目标表逐表执行 `has_table_privilege('dsbit_business_read', table, 'INSERT')`、`UPDATE`、`DELETE`、`TRUNCATE`、`REFERENCES`、`TRIGGER` 均为 `false` |
| POST-15 | 列级写权限拒绝 | 对五张表执行 `has_any_column_privilege('dsbit_business_read', table, 'INSERT') = false`、`UPDATE = false`；并可逐列核验 `has_column_privilege(..., 'INSERT'/'UPDATE') = false` |
| POST-16 | 无任何额外 DDL/对象权限 | 目标角色无 `CREATE`（schema/数据库）；无其他表/视图/sequence 权限；`product_read` 仍不存在；对象所有者与表结构快照前后一致 |
| POST-17 | 函数权限按范围保持现状 | 3 个 `dsbit_admin` 触发器函数的 ACL 与执行前快照完全一致（保留 owner+`PUBLIC EXECUTE`）；目标角色无显式函数 ACL 条目（不执行 `REVOKE EXECUTE ... FROM PUBLIC`） |

### 2.5 说明与后续 S1-C-C 边界

- POST-10～POST-17 的 ACL 检查结果是“实际 ACL 拒绝写入”的直接依据；`default_transaction_read_only=on` 是额外防线，不能替代上述 ACL 检查。
- 实际以新角色建立连接并尝试写入的负向功能测试属于 **S1-C-C**，当前 `NOT_GRANTED`；凭据、`pg_hba`、连接配置也不在本次范围，因此本 S1-C-B 验证不连接目标角色、不设置密码、不修改认证配置。
- 所有验证均为只读查询；验证输出需保存为 JSON/文本并计算 SHA-256，纳入 S1-C-D（另行授权前仅形成本地证据，不改变阶段授权）。

## 3. 停止条件

出现任一项立即回滚/停止并保留日志：

1. PRE 任一断言失败（目标库不符、角色已存在、schema/表/列/所有者漂移、迁移行数非 3、默认 ACL 非空、执行身份不足）。
2. 执行后出现任何未授权的对象/表/列/数据库/PUBLIC/函数/默认 ACL 变化。
3. 66 列白名单未全部命中、旧列可读、出现表级 SELECT 或任何写权限为 true。
4. 任何 SQL 错误或权限错误；不得重试部分 SQL。
5. 回滚前置检查发现角色拥有对象，或 `DROP ROLE` 因残留依赖失败。

## 4. 回滚后只读检查（Rollback-Check，另行授权）

| 编号 | 检查项 | 预期/判定 |
|---|---|---|
| RB-01 | 角色不存在 | `pg_roles` 无 `dsbit_business_read`；`pg_auth_members` 无相关条目 |
| RB-02 | 目标库/schema/表语义恢复 | 目标库、`dsbit_admin` schema、五张表的 ACL 展开后不再含目标角色；仅保留执行前已有的 owner/PUBLIC/其他授权主体权限（PostgreSQL 可能保留显式 ACL 数组形式而非 NULL，需按语义权限集合核对） |
| RB-03 | 其他范围无副作用 | 函数 ACL、其他数据库 ACL、`pg_default_acl`、对象所有者、表结构/数据快照与执行前一致；`schema_migrations` 仍 3 行；未执行任何 `DROP OWNED` 或函数 ACL 恢复语句 |
