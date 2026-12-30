# WO-MORRISHK-DSBIT-WO03-S1-A 回滚边界审查报告

> R2 说明（2026-12-30）：本次 R2 小范围修正未修改任何迁移或回滚 SQL；本报告内容沿用 R1 静态审查结论。三个回滚脚本仍从未执行，全部真实数据库验证保持 `NOT_EXECUTED`。

## 1. 审查范围与限制

本报告审查 S1-A 编制的三组回滚 SQL 及手册中的回滚边界：

- `admin/migrations/0004A_s1_pbk_expand.rollback.sql`
- `admin/migrations/0005_s1_version_link_foundation.rollback.sql`
- `admin/migrations/0004B_s1_pbk_enforce.rollback.sql`
- `admin/docs/WO03_S1_RUNBOOK.md` §5 与工单 §7 的不可逆约束

**限制披露**：按 S1-A 授权未连接数据库，三个回滚脚本均 **未执行、未在 PostgreSQL 解析/试跑（`NOT_EXECUTED`）**；本报告为静态代码审阅 + `test_wo03_s1_migration.py` 静态检查结论。回滚脚本中的门禁是软件防线，不替代执行前的隔离备份与 Owner 明确批准。

## 2. 逐脚本回滚边界

### 2.1 `0004A_s1_pbk_expand.rollback.sql`

| 检查/动作 | 行为 | 是否符合边界 |
|---|---|---|
| 已分配 PBK 检测 | 若存在 `products.product_business_key IS NOT NULL` 即 `RAISE 'S1_ROLLBACK_STOPPED: assigned PBK present; irreversible boundary; preserve scene'`，整个事务回滚 | 符合：不得清除、重置或重用已分配 PBK |
| `data_version` 已推进检测 | 若存在 `data_version <> 1` 即 `RAISE` 停止 | 符合：不把已提交版本状态回退成旧状态 |
| S1 审计证据检测 | 若存在 `audit_events` 中 `object_type='migration' AND reason='WO03_S1_0004A_EXPAND'` 即 `RAISE` 停止 | 符合：不以回滚名义破坏审计证据 |
| 安全可逆结构 | 仅当以上均不存在时，才删除两个 PBK 触发器/函数、格式 CHECK、部分唯一索引、`data_version` 约束与两列 | 符合：仅在未形成不可逆事实时撤销纯结构扩展 |
| 声明一致性 | 不清空/不重生成 PBK、不删除业务数据、不物理删除关联历史 | 符合 |

**静态审查注意事项**：该脚本对 S1 审计证据的检测按 `object_type='migration'` 与特定 reason 精确匹配；若未来迁移流程写入其他形式的审计证据，应在执行前补充检查/人工确认。此限制不影响 S1-A 静态编制结论，但属于 S1-B1 执行前复核项。

### 2.2 `0004B_s1_pbk_enforce.rollback.sql`

| 检查/动作 | 行为 | 是否符合边界 |
|---|---|---|
| 回滚策略 | 无条件 `RAISE EXCEPTION 'S1_ROLLBACK_REFUSED_IRREVERSIBLE: 0004-B NOT NULL / PBK immutability must not be reverted to nullable; preserve scene and record FAILED_STOPPED'` | 符合：`SET NOT NULL` / PBK 不可变在 PBK 已分配/可能暴露后永不回退为可空；安全可逆回滚不适用于该阶段 |
| 数据处理 | 不执行任何 DROP/UPDATE/DELETE | 符合：不破坏已分配 PBK 与审计证据 |
| 运维动作 | 无法安全回滚时保留隔离库现场并记录 `FAILED_STOPPED` | 与运行手册/工单 §7 一致 |

### 2.3 `0005_s1_version_link_foundation.rollback.sql`

| 检查/动作 | 行为 | 是否符合边界 |
|---|---|---|
| unlink 历史检测 | 若存在 `product_documents.unlinked_at IS NOT NULL` 即 `RAISE` 停止，保留现场 | 符合：已解除关联历史不得删除或改写 |
| 归档历史检测 | 若存在 `document_versions.is_archived = true` 即 `RAISE` 停止 | 符合：已形成归档事实不回退丢失 |
| 恢复审计证据检测 | 若存在 `audit_events.reason='S1_ARCHIVED_RESTORE'` 即 `RAISE` 停止 | 符合：不得删除/覆盖恢复审计 |
| 安全可逆结构 | 仅在以上历史均不存在时，删除 unlink 触发器/函数、active 部分唯一索引、unlink CHECK 与三列，重建旧全量三元组唯一约束，切回旧六值 CHECK 并删除 `is_archived` 列 | 符合：撤销纯结构且未形成历史 |
| 保留项 | 不删除复合 FK、不删除/改写既有审计、不删除任何历史关联行；不回退到物理 DELETE 语义 | 符合 F-03/F-07/F-12 |

**静态审查注意事项**：脚本不主动检测是否已存在新五值状态行（如 `SUPERSEDED` 属于旧六值也允许；五值均在旧六值集合内），且仅在 `is_archived=true`/unlink/恢复审计存在时停止；若真实库发生过 `data_version` 更新但无上述历史，回滚不涉及 `data_version` 列（该列在 0004A/回滚单独处理）。执行前应由 S1-B1 根据隔离库实际状态确认。

## 3. 运行手册与工具中的边界落实

- `admin/docs/WO03_S1_RUNBOOK.md` §5 明确：无法安全回滚时保留隔离库并记录 `FAILED_STOPPED`，不得强制恢复迁移前快照覆盖已分配 PBK/审计证据；禁止删除/覆盖 unlink 历史、禁止物理 DELETE。
- `tools/wo03_s1_preflight.py`/`wo03_s1_reconcile_versions.py` 默认 dry-run，不自动修复指针、不猜测归档恢复。
- 静态回归测试断言：S1 SQL 不含 `CREATE ROLE`/`GRANT`/`session_replication_role`，未禁用触发器绕过，回滚脚本存在不可逆停止 `RAISE` 文本。

## 4. 结论

三个回滚脚本静态上满足工单 §7 的不可逆约束：**不删除/重置/覆盖已分配 PBK、不撤销 PBK 不可变/必填约束、不恢复 PBK 可空状态、不破坏审计证据与 unlink/归档历史；无法安全回滚时 `RAISE` 停止并保留现场**。全部回滚实际执行均未进行（`NOT_EXECUTED`），待 `S1-B1`/`S1-B2` 隔离库授权与执行前复核。
