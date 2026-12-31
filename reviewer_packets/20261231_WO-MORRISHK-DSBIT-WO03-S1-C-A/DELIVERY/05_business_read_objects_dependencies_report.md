# S1-C-A 清点报告：Business Read 实际读取对象与依赖

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01`（v1.0） |
| 阶段 | `S1-C-A` |
| 证据 JSON | `02_business_read_objects_dependencies.json` |
| 被清点源码 | `E:\workspace\.scratch\dsbit-admin-wo03-s1a\admin\src\dsbit_admin\business_read\postgres_reader.py` |
| 源码 SHA-256 | `11f37c01907a3ddb26ca10f87380c3a0ddc77c89a63b50d06a73d8e5ec9f291a` |

## 1. 源码静态引用结论

`postgres_reader.py` 中出现的全部 `dsbit_admin.*` 引用恰好为五张表：

- `dsbit_admin.products`
- `dsbit_admin.product_identities`
- `dsbit_admin.documents`
- `dsbit_admin.document_versions`
- `dsbit_admin.product_documents`

同一 `business_read` 包内其他 Python 模块未出现其他 `dsbit_admin.*` 引用。读取逻辑使用固定显式列清单（无 `SELECT *`）、参数化值绑定，并在每次读取事务的第一条语句执行 `SET TRANSACTION READ ONLY`；未引用任何 `dsbit_admin` 视图、函数或 sequence。

## 2. 五张实际读取对象清点

| 对象 | 行数 | 源码显式列数 | 与真实列匹配 | 额外列（未被源码读取） | RLS（启用/强制） | 触发器数 |
|---|---:|---:|---|---|---|---:|
| `dsbit_admin.products` | 3 | 15 | 是 | 无 | false / false | 2 |
| `dsbit_admin.product_identities` | 2 | 16 | 是 | `product_business_key`（旧列） | false / false | 0 |
| `dsbit_admin.documents` | 5 | 9 | 是 | 无 | false / false | 0 |
| `dsbit_admin.document_versions` | 7 | 16 | 是 | 无 | false / false | 0 |
| `dsbit_admin.product_documents` | 3 | 10 | 是 | 无 | false / false | 1 |

- 五张表的所有源码显式列均存在于当前实际表结构中，`all_business_whitelists_match=true`。
- 五张表均无 RLS 策略强制/启用；读取路径不依赖行级安全策略。
- 触发器：`products` 有 `products_pbk_immutable_trg`、`products_pbk_required_on_insert_trg`；`product_documents` 有 `product_documents_unlink_immutable_trg`。它们均为 DML 触发器，`SELECT` 不触发这些触发器。
- 旧列 `product_identities.product_business_key` 不在 `IDENTITY_COLUMNS` 白名单中，源码明确不读取；如果 S1-C-B 采用表级 `SELECT`，数据库层会允许该列读取，这是方案中的待确认残余项（见 `07_dsbit_business_read_role_acl_proposal.md`）。

## 3. 依赖结论

| 依赖类型 | Business Read 是否依赖 | 说明 |
|---|---|---|
| 基表 | 是，且仅五张 | 显式 `SELECT` 五张 `dsbit_admin` 表 |
| 视图 | 否 | 当前库存在 3 个视图（`v_artifact_trace`、`v_document_version_trace`、`v_parser_run_evidence`），均不在 Business Read 读取路径中，也未授权 |
| 函数 | 否 | 当前 `dsbit_admin` 有 3 个触发器函数，均不被 Business Read 调用 |
| sequence | 否 | 当前 `dsbit_admin` 有 0 个 sequence |
| 其他 schema / `product_read` | 否 | `product_read` schema 不存在；Business Read 源码无其他 schema 引用 |

## 4. 对 S1-C-B 的直接含义

1. 最小对象授权范围可以精确限定为：`dsbit_admin` schema 的 `USAGE` + 五张表的 `SELECT`；不需要任何视图、函数、sequence 或其他 schema 授权。
2. 所有查询使用显式列且五张表当前均无 RLS，无需额外 `BYPASSRLS`。
3. 由于存在 3 个默认授予 `PUBLIC EXECUTE` 的触发器函数，一旦向目标角色授予 `dsbit_admin` schema 的 `USAGE`，需显式处理函数执行权限；方案建议在 S1-C-B SQL 草案中 `REVOKE EXECUTE ON ALL FUNCTIONS IN SCHEMA dsbit_admin FROM PUBLIC`，由 Owner 审阅决定（不影响表 SELECT，也不修改任何业务数据）。
