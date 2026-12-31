# S1-C-A 补充报告：实例级数据库 CONNECT / PUBLIC ACL 只读核查

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01` |
| 补充阶段 | `S1-C-A-SUPPLEMENT-01`（Owner 可安排，仅只读） |
| 只读核查时间（UTC） | `2026-12-31T01:23:02.785190+00:00` |
| 只读核查时间（Asia/Shanghai） | `2026-12-31 09:23:02` |
| 连接 | `dsbit_wo03_s1b1_test` @ `127.0.0.1:5432`，`current_user=dsbit_wo03_s1b1_owner` |
| 只读强制 | `SHOW transaction_read_only` = `on`；连接参数 `default_transaction_read_only=on` |
| 证据 JSON | `01_instance_database_connect_public_acl_inventory.json` |
| 状态 | `COMPLETED_PENDING_OWNER_REVIEW`（未执行任何写操作） |

## 1. 核查范围说明

本次仅补充实例级 `pg_database` 的数据库 `CONNECT`/`PUBLIC` ACL 清点，不重复既有 S1-C-A 的角色、对象、函数、默认 ACL 与 Business Read 对象核查。查询仅发往当前已授权的 `dsbit_wo03_s1b1_test` 数据库；未连接其他数据库，也未修改任何数据库。

## 2. 实例数据库总览

实例共有 **10 个数据库**，其中非模板数据库 8 个、模板数据库 2 个。

| 数据库 | 所有者 | `datallowconn` | `datistemplate` | `datacl` 状态 | PUBLIC 权限 | PUBLIC CONNECT 生效 | 其他显式授权主体 |
|---|---|---:|---:|---|---|---|---|
| `dsbit_admin_local` | `dsbit_admin_owner` | true | false | 非空显式 ACL | `CONNECT`, `TEMPORARY` | **是** | `dsbit_admin_app`（CONNECT）、`dsbit_admin_ro`（CONNECT）；owner 有 CONNECT/CREATE/TEMPORARY |
| `dsbit_wo03_s1b1_test`（目标库） | `dsbit_wo03_s1b1_owner` | true | false | `IS NULL`（默认 ACL） | `CONNECT`, `TEMPORARY` | **是** | 无；owner 有 CONNECT/CREATE/TEMPORARY |
| `icpdf_wp02_test` | `icpdf_wp02_test_role` | true | false | `IS NULL` | `CONNECT`, `TEMPORARY` | **是** | 无 |
| `inquiry_agent` | `postgres` | true | false | `IS NULL` | `CONNECT`, `TEMPORARY` | **是** | 无 |
| `post163` | `postgres` | true | false | `IS NULL` | `CONNECT`, `TEMPORARY` | **是** | 无 |
| `postgres` | `postgres` | true | false | `IS NULL` | `CONNECT`, `TEMPORARY` | **是** | 无 |
| `tradeprocure` | `postgres` | true | false | `IS NULL` | `CONNECT`, `TEMPORARY` | **是** | 无 |
| `ytt` | `postgres` | true | false | `IS NULL` | `CONNECT`, `TEMPORARY` | **是** | 无 |
| `template1` | `postgres` | true | true | 非空显式 ACL | `CONNECT` | **是**（因 `datallowconn=true`） | `postgres`（CONNECT/CREATE/TEMPORARY） |
| `template0` | `postgres` | **false** | true | 非空显式 ACL | `CONNECT`（但不可连接） | **否**（`datallowconn=false`） | `postgres`（CONNECT/CREATE/TEMPORARY） |

## 3. 汇总结果

| 统计项 | 结果 |
|---|---|
| 实例数据库总数 | 10 |
| 非模板数据库 | 8（全部存在生效的 `PUBLIC CONNECT`） |
| `PUBLIC CONNECT` 生效的数据库 | 9 个：`dsbit_admin_local`、`dsbit_wo03_s1b1_test`、`icpdf_wp02_test`、`inquiry_agent`、`post163`、`postgres`、`template1`、`tradeprocure`、`ytt` |
| 无生效 `PUBLIC CONNECT` 的数据库 | 1 个：`template0`（`datallowconn=false`；其 ACL 中仍有 PUBLIC CONNECT） |
| `PUBLIC TEMPORARY` 存在的数据库 | 8 个非模板数据库（均有 PUBLIC TEMPORARY） |
| `PUBLIC CREATE` 存在的数据库 | 0 个 |
| `datacl IS NULL` 的数据库 | `dsbit_wo03_s1b1_test`、`icpdf_wp02_test`、`inquiry_agent`、`post163`、`postgres`、`tradeprocure`、`ytt` |
| 有 owner/PUBLIC 之外显式授权主体的数据库 | 仅 `dsbit_admin_local`：`dsbit_admin_app`、`dsbit_admin_ro` 各持有 `CONNECT` |

## 4. 关键结论与风险披露

1. **目标库 `dsbit_wo03_s1b1_test` 的 PUBLIC 权限与既有 S1-C-A 结果一致**：`PUBLIC CONNECT`、`PUBLIC TEMPORARY`，无 `PUBLIC CREATE`；`datacl IS NULL` 使用默认 ACL。
2. **实例中绝大多数数据库允许 PUBLIC CONNECT**：除 `template0` 因 `datallowconn=false` 不可连接外，其余 9 个数据库均存在生效的 PUBLIC CONNECT，包括 8 个非模板数据库与 `template1`。
3. **`dsbit_admin_local` 的既有显式 ACL**：`dsbit_admin_app` 与 `dsbit_admin_ro` 有显式 CONNECT；`dsbit_admin_owner` 为所有者持有 CONNECT/CREATE/TEMPORARY；PUBLIC 仍有 CONNECT/TEMPORARY。本次未修改该数据库任何内容。
4. **未做全局 ACL 清理**：按 Owner 简化范围要求，不修改其他数据库的 PUBLIC CONNECT/TEMPORARY，不修改 `public` schema 的 PUBLIC 权限，不修改默认 ACL。因此，新建的 `dsbit_business_read` 若为 LOGIN 角色，将因实例级角色作用域与上述 PUBLIC CONNECT 而能够连接至其他存在 PUBLIC CONNECT 的数据库；此为需要在 S1-C-B 授权申请中明确接受的披露项，不在本次补充范围做全局收敛。
5. 本补充未检查其他数据库内部 schema/对象级 PUBLIC 权限（超出“必要实例级 CONNECT 核查”范围）；若角色连接到其他数据库，其对象级访问能力取决于那些数据库自身的 ACL，当前不宣称全面核查。
