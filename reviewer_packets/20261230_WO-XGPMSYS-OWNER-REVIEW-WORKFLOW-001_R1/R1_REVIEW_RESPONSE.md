# WO-XGPMSYS-OWNER-REVIEW-WORKFLOW-001 R1 源码复核整改说明

- 回应上一轮 Reviewer 结论：`REVIEW_CHANGES_REQUIRED`
- 整改范围：仅修复 Reviewer 指出的 P0/P1 源码问题及相应测试；不涉及主库迁移、源仓库 commit/push、部署
- 新测试结果：`26 passed, 1 warning in 314.60s`（日志 `evidence/pytest_owner_review_workflow.txt`）
- 新工作区补丁 SHA-256：`bbc55fe8c7a556813b1b4b528f656be3eedbc67920a2288aa6a378c5381c68b9`
- 源仓库基线仍为 `HEAD=8b6e17e4943f2521aaff36b5ef973b524106bf97`（`main`，未 commit/push）

## 逐项整改

| 编号 | 复核问题 | 整改结果 |
| --- | --- | --- |
| P0-1 | 负数 cutoff 钳制为 0，绕过 fail-closed | `app/services.py::get_owner_review_legacy_cutoff` 改为：配置值转 int 后 `< 0`、空字符串、空白、无法解析等非法值一律返回 `-1`；仅缺失配置且库内无工单时返回 `0`。`scripts/migrate_owner_review_workflow.py` 在 DDL 前校验既有 cutoff，空/负数/非法值抛 `RuntimeError` 停止迁移；迁移结束后读取数据库实际持久化 cutoff 并再次校验，不采用本地预读值。 |
| P0-2 | `init_db.py` 普通启动自动创建新表和 reviewer 角色 | `scripts/init_db.py::main` 改为先检查目标库是否已有任何表：仅**全新空库**执行 `Base.metadata.create_all`、`seed_rbac_and_config(include_reviewer=True)` 并写入 `cutoff=0`；**已有数据库**普通启动跳过 `create_all`，调用 `seed_rbac_and_config(include_reviewer=False)`，不创建 `reviewer` 角色、不写入 cutoff。新表/角色/cutoff 只能由显式迁移脚本创建。 |
| P1-3 | 审核记录会被工单删除级联清除 | `app/models.py` 两张审核表的 `work_order_id` 外键改为 `ON DELETE RESTRICT`，`WorkOrder.reviews/review_history` 移除 `cascade="all, delete-orphan"` 并改为 `passive_deletes=True`；`app/routers/work_orders.py::delete_work_order` 在清理附件前检查审核记录/历史，存在时返回 `409`。迁移脚本 DDL 同步改为 `ON DELETE RESTRICT`，并对已有同名表校验列、索引、外键删除规则，旧 CASCADE 结构会被拒绝而非误判成功。 |
| P1-4 | Reviewer 权限未排除 MCP 账号 | `app/deps.py::require_reviewer` 与 `app/services.py::can_review_work_order` 显式排除 `mcp_reader`、`mcp_writer`；测试创建同时拥有 `reviewer` + `mcp_writer` 的账号，验证 `can_review=false` 且登记审核返回 `403`。 |
| P1-5 | 迁移脚本异常配置与并发执行保护 | 新增 `_parse_cutoff_value` 迁移前校验；迁移完成后从 `system_config` 读取实际持久化 cutoff 作为返回值与 `legacy_work_order_count` 计算依据，覆盖并发 `INSERT IGNORE` 竞争；新增 `_validate_review_schema` 校验两张表实际列集合、关键索引与外键删除规则。 |

## 新增/补强测试（`tests/test_owner_review.py`）

- `test_owner_review_state_machine_legacy_and_rollback`：增加 cutoff 为 `-1`、`-999`、`not-a-number`、空字符串、空白字符串的 fail-closed 回归；每种情况 dashboard cutoff 为 `-1`、历史工单 `owner_review_legacy=true`、提交接口返回 409。
- `test_owner_review_full_flow_and_permissions`：增加 `reviewer` + `mcp_writer` 双角色账号审核返回 403；增加已存在审核记录/历史的工单管理员删除返回 409 且审核记录/历史保留。
- `test_migration_idempotent_and_preserves_legacy_data`：增加同名审核表结构不匹配时迁移报错停止；既有 cutoff 为 `-5`、`bad-cutoff`、空字符串时迁移在 DDL 前报错且不创建新表/角色；迁移完成后 cutoff 被改为负数/非法值时再次迁移报错且不修改数据库值。
- `test_init_db_existing_database_does_not_create_review_schema_or_role`：模拟已有库含工单但无审核表、无 reviewer 角色、无 cutoff，执行 `init_db.main()` 后确认工单保留、审核表未创建、reviewer 角色未创建、cutoff 未写入，服务仍按 fail-closed 返回 `-1`。

## 边界与披露

- 本次仍未执行主库迁移、源仓库 commit/push 或部署；主库 `xgpmsys` 当前仍是“已有两张审核表（旧 CASCADE 结构）和 reviewer 角色，但缺少 cutoff”的部分结构状态，迁移脚本按新校验会拒绝该旧结构，需 Owner 单独决定修复/迁移方案。
- 主库 38 张历史工单、76 条日志、`mcp_sync_enabled=false` 仍未改动。
- 前端仍无浏览器手工点击验收证据。
- `projects.py`、`users.py`、`index.html` 的先前分页/资源版本修改仍保留在工作区补丁中，归属待 Owner 决定。
- 本 R1 修订不构成 Owner 验收或主库迁移授权。