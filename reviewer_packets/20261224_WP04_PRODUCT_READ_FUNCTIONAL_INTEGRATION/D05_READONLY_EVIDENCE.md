# D05 只读性与数据一致性证据

固定提交：`96ec641547880910ec3989c3f797d666291e0067`；脚本：`tools/wp04_business_integration.py`；测试：`tests/integration/test_product_read_wp04_mapping.py`；原始快照：`runtime_evidence/wp04_runner_output/wp04_readonly_snapshot.json`。

## 读取前后整表快照

在全部映射读取、12 个主服务真实 HTTP 场景、3 个边界服务场景及客户端检查前后，对三张合成表执行确定性整行快照（按主键排序，序列化全部列后计算 SHA-256），不仅比较行数。

| 表 | 读取前行数 | 读取后行数 | 读取前 SHA-256 | 读取后 SHA-256 | 一致 |
|---|---:|---:|---|---|---|
| `product_identities` | 3 | 3 | `93f5ba5e7efc25283ce85b543914314a1ba96501b2159ca49824aceb0061fcb1` | `93f5ba5e7efc25283ce85b543914314a1ba96501b2159ca49824aceb0061fcb1` | YES |
| `product_documents` | 4 | 4 | `c51bfc4670dc4d4e86e0e64f847522b0b420daee3ae27426de693dc4f90e56f6` | `c51bfc4670dc4d4e86e0e64f847522b0b420daee3ae27426de693dc4f90e56f6` | YES |
| `pending_product_records` | 4 | 4 | `0f4d88117afed4dff59ef04a5810703323a0d62ef2bee9552f2a9cbb5faaf7ee` | `0f4d88117afed4dff59ef04a5810703323a0d62ef2bee9552f2a9cbb5faaf7ee` | YES |

- 读取前组合 SHA-256：`fb3de55a0e1e8ec4393eb03af5991baf972437fbf4c8e341e52144818453c811`
- 读取后组合 SHA-256：`fb3de55a0e1e8ec4393eb03af5991baf972437fbf4c8e341e52144818453c811`
- 行内容不变：`rows_unchanged=true`

## 只读事务写探针（业务表）

在与本工单业务数据相关的 `pending_product_records` 上，于 `SET TRANSACTION READ ONLY` 事务内执行写探针：

- `transaction_read_only`：`on`
- 写操作被阻止：`true`（SQLSTATE `25006`，异常 `ReadOnlySqlTransaction`）
- 探针前后 `pending_product_records` 行数：4 → 4
- `write_probe_pass=true`

## 结论

- 读取路径未新增写入语句、未修改身份状态、未改变既有记录、未通过读取触发业务状态更新；
- `tests/integration/test_product_read_wp04_mapping.py::test_wp04_reads_do_not_modify_data_and_read_only_transaction_blocks_write` 通过；
- 仓库查询仍使用 `SET TRANSACTION READ ONLY`；PostgreSQL Repository 只暴露 `get_by_document_id` 读取方法。
