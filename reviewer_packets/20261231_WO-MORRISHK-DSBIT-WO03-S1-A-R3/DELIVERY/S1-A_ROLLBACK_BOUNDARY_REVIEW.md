# WO-MORRISHK-DSBIT-WO03-S1-A 回滚边界审查报告（R3）

> R3 说明（2026-12-31）：R2 审核包提交 `3935eb23ddd4a2844283f6ac516c38ccbf6db2e4` 的复核意见 **F-01** 指出 `0004A_s1_pbk_expand.rollback.sql` 与 `0005_s1_version_link_foundation.rollback.sql` 仍包含删除 PBK 不可变/必填触发器、CHECK、唯一索引、unlink 历史触发器、`is_archived` 等受保护结构的语句，违反 S1 授权申请 v1.1 的不可逆回滚边界。本 R3 已重写这两个脚本为无条件 fail-closed，并同步重写本报告结论；先前 R1/R2 报告将旧脚本判定为符合边界的结论撤回、不再有效。

## 1. 审查范围与限制

本报告审查 S1-A 编制的三组回滚 SQL 及手册中的回滚边界：

- `admin/migrations/0004A_s1_pbk_expand.rollback.sql`
- `admin/migrations/0005_s1_version_link_foundation.rollback.sql`
- `admin/migrations/0004B_s1_pbk_enforce.rollback.sql`
- `admin/docs/WO03_S1_RUNBOOK.md` §5 与工单 §7 的不可逆约束

**限制披露**：按 S1-A 授权未连接数据库，三个回滚脚本均 **未执行、未在 PostgreSQL 解析/试跑（`NOT_EXECUTED`）**；本报告为静态代码审阅与 `test_wo03_s1_migration.py`、`test_wo03_s1_product_key.py`、`test_wo03_s1_product_documents.py` 静态检查结论。脚本中的拒绝是软件防线，不替代执行前的隔离备份与 Owner 明确批准。

## 2. 逐脚本回滚边界

### 2.1 `0004A_s1_pbk_expand.rollback.sql`

| 检查/动作 | 行为 | 是否符合边界 |
|---|---|---|
| 回滚策略 | 无条件 `RAISE EXCEPTION 'S1_ROLLBACK_REFUSED_IRREVERSIBLE: 0004-A PBK immutability/required triggers, CHECK/unique constraints and related columns must not be reverted; preserve scene and record FAILED_STOPPED'` | 符合 v1.1 不可逆回滚边界 |
| 是否删除/修改结构 | 不包含任何 `DROP TRIGGER`、`DROP INDEX`、`DROP COLUMN`、`ALTER TABLE`、`DELETE FROM`；除 `BEGIN/COMMIT` 与 `DO $$ ... RAISE EXCEPTION ... END $$` 外无 DDL/DML | 符合：保留 PBK 不可变触发器、INSERT 必填触发器、PBK 格式 CHECK、PBK 部分唯一索引、`data_version` CHECK 与两列 |
| 已分配 PBK/版本/审计证据 | 即使尚无已分配 PBK、`data_version<>1` 或迁移审计证据，也不执行结构回滚；始终拒绝 | 符合：不再以“数据尚不存在”作为绕过不可逆边界的理由 |
| 运维动作 | 脚本失败即保留隔离库现场并记录 `FAILED_STOPPED`，后续处置需 Owner 另行明确授权 | 与运行手册 §5/工单 §7 一致 |

**结论**：R3 脚本静态上符合 v1.1 的 fail-closed 要求；R2 旧脚本中的存在性检查 + DROP 语句属于 **不符合授权边界**，已删除并替换。真实回滚执行 `NOT_EXECUTED`。

### 2.2 `0005_s1_version_link_foundation.rollback.sql`

| 检查/动作 | 行为 | 是否符合边界 |
|---|---|---|
| 回滚策略 | 无条件 `RAISE EXCEPTION 'S1_ROLLBACK_REFUSED_IRREVERSIBLE: 0005 unlink immutability trigger, active unique indexes, unlink CHECK, archival protection and related columns must not be reverted; preserve scene and record FAILED_STOPPED'` | 符合 v1.1 不可逆回滚边界 |
| 是否删除/修改结构 | 不包含任何 `DROP TRIGGER`、`DROP INDEX`、`DROP COLUMN`、`ALTER TABLE`、`DELETE FROM`；不重建旧全量三元组唯一约束、不切回旧六值 CHECK | 符合：保留 unlink 历史不可变触发器、active 唯一索引、unlink 三字段 CHECK/列、归档保护与 `is_archived` 列 |
| 历史关联/归档事实 | 即使尚无 `unlinked_at`、`is_archived=true` 或 `S1_ARCHIVED_RESTORE` 审计证据，也不执行结构回滚；始终拒绝 | 符合：不再以历史当前为空作为放宽不可逆边界的依据 |
| 运维动作 | 脚本失败即保留隔离库现场并记录 `FAILED_STOPPED`，后续处置需 Owner 另行明确授权 | 与运行手册 §5/工单 §7 一致 |

**结论**：R3 脚本静态上符合 v1.1 的 fail-closed 要求；R2 旧脚本中的条件性 DROP/ALTER 语句属于 **不符合授权边界**，已删除并替换。真实回滚执行 `NOT_EXECUTED`。

### 2.3 `0004B_s1_pbk_enforce.rollback.sql`

| 检查/动作 | 行为 | 是否符合边界 |
|---|---|---|
| 回滚策略 | 无条件 `RAISE EXCEPTION 'S1_ROLLBACK_REFUSED_IRREVERSIBLE: 0004-B NOT NULL / PBK immutability must not be reverted to nullable; preserve scene and record FAILED_STOPPED'` | 符合：`SET NOT NULL` / PBK 不可变永不回退为可空 |
| 数据处理 | 不执行任何 DROP/UPDATE/DELETE/ALTER | 符合：不破坏已分配 PBK 与审计证据 |
| 运维动作 | 无法安全回滚时保留隔离库现场并记录 `FAILED_STOPPED` | 与运行手册/工单 §7 一致 |

## 3. 运行手册与自动化检查中的边界落实

- `admin/docs/WO03_S1_RUNBOOK.md` §8 已更新：明确三个回滚脚本均 fail-closed、无条件拒绝结构回滚、保留现场并记录 `FAILED_STOPPED`。
- `admin/docs/WO03_S1_RUNBOOK.md` §5 保留不可逆约束：不得以迁移前快照强制覆盖已分配 PBK/审计证据；禁止删除/覆盖 unlink 历史、禁止物理 DELETE。
- 静态回归测试已更新：`test_wo03_s1_migration.py` 对三个回滚脚本断言包含 `S1_ROLLBACK_REFUSED_IRREVERSIBLE` 与 `RAISE EXCEPTION`，且不包含 `DROP TRIGGER`/`DROP INDEX`/`DROP COLUMN`/`ALTER TABLE`、`DELETE FROM`；`test_wo03_s1_product_key.py` 与 `test_wo03_s1_product_documents.py` 的旧 DROP 期望已改为 fail-closed 断言。
- `tools/wo03_s1_preflight.py`/`wo03_s1_reconcile_versions.py` 默认 dry-run，不自动修复指针、不猜测归档恢复。

## 4. 结论

三个回滚脚本静态上均满足 v1.1 不可逆回滚边界：**不删除/重置/覆盖已分配 PBK、不撤销 PBK 不可变/必填触发器、CHECK 和唯一索引、不恢复 PBK 可空状态、不删除/修改 unlink 历史保护结构、不删除 `is_archived` 或归档保护、不破坏审计证据；任何回滚调用均无条件 `RAISE` 拒绝并保留现场**。全部回滚实际执行均未进行（`NOT_EXECUTED`），待 `S1-B1`/`S1-B2` 隔离库授权与执行前复核；本报告不构成后续授权。
