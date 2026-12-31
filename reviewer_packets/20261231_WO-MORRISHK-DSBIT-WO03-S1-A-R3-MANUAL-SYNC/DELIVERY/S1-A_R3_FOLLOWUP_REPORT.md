# WO-MORRISHK-DSBIT-WO03-S1-A — R3 后续手册同步说明

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-WO03-S1-A`（仅 S1-A 授权范围） |
| 基线 | 实施基线 `a97fda181a38a502976a3ec544e56c78bbaff1d2`；R1 `a9ed788c1ea46af8f203140715a7cb58eb2de5a9`；R2 `69237f892211a1ed3936ebff4049fc19244018b3`；R3 `d2602650246c0455ad6004159d7d78b5a7b511e4` |
| 本次后续提交 | `35a8e8c6fe96869fb3b886d0abaa67945f903160`（父提交 `d2602650246c0455ad6004159d7d78b5a7b511e4`，分支 `feat/wo-morrishk-dsbit-wo03-s1a`） |
| 本次变更文件 | 仅 `admin/docs/WO03_S1_RUNBOOK.md`，**4 insertions / 4 deletions**，无其他文件改动 |
| 触发意见 | R3 审核提交 `6bb43af78112d535c6e488dd9130abbb958e9a3f` 复核结论 `NEEDS_REVISION`：F-01、F-02 技术问题已 `CLOSED`，但运行手册 §5 仍保留旧的条件回滚说明，与 §8 及实际 fail-closed SQL 冲突 |

## 1. 本次修改内容（仅运行手册 §5）

`admin/docs/WO03_S1_RUNBOOK.md` §5「回滚边界（不可逆约束）」原内容仍写“回滚脚本只撤销安全可逆的结构变更”“`0004B` 检测到已分配 PBK 时停止”“`0005` 回滚检测到 `data_version > 1`、归档/unlink 历史等情况时停止”。本次同步为：

- 明确 `0004A_s1_pbk_expand.rollback.sql`、`0005_s1_version_link_foundation.rollback.sql`、`0004B_s1_pbk_enforce.rollback.sql` **三个回滚脚本均无条件 fail-closed**：事务内直接 `RAISE EXCEPTION 'S1_ROLLBACK_REFUSED_IRREVERSIBLE: ...'`，不执行任何结构回滚，不包含 `DROP TRIGGER`/`DROP INDEX`/`DROP COLUMN`/`ALTER TABLE`/`DELETE FROM`。
- 删除“检测到特定数据条件才停止”的旧描述；明确即使尚未出现 PBK、`data_version > 1`、归档/unlink 历史或恢复审计证据，三个脚本也始终拒绝回滚。
- 保留 PBK 不可变/必填触发器、CHECK、唯一索引、unlink/归档保护结构与 `is_archived` 列等不可逆边界条款。
- 明确调用任一回滚脚本即失败并保留隔离库现场、记录 `FAILED_STOPPED`；不得强制恢复迁移前快照；任何后续恢复方案须另行明确 Owner 授权，不能由脚本自动执行。
- 明确真实回滚执行仍为 `NOT_EXECUTED`；无条件拒绝是静态防线，`S1-B1` 执行前仍需独立数据库备份与 Owner 批准。

## 2. 未变更内容与边界

- 未修改任何源码、forward/rollback SQL、测试或其他文档；R3 已关闭的 F-01/F-02 代码与 SQL 不变。
- 因本次仅文档同步，未新增或重新运行测试；R3 审核包 `6bb43af78112d535c6e488dd9130abbb958e9a3f` 的测试证据保持有效：全量非 PostgreSQL **146 passed / 0 failed / 11 deselected**、S1 专项 **52 passed**、R3 定向 **22 passed**、`compileall` 通过。
- 未连接数据库，未执行任何 DDL/DML/迁移/回滚，未创建/配置 `dsbit_business_read`/ACL，未修改真实配置/Keycloak/OAuth/部署，未向业务源码仓库远程 Push。
- 状态保持不变：`S1-A` 为 `COMPLETED_PENDING_OWNER_REVIEW`，Owner acceptance `PENDING`；`S1-B1`/`S1-B2`/`S1-C`/`S1-D`/`S2～S5` 均 `NOT_GRANTED`；`WO-03` 为 `PROPOSED_NOT_APPROVED`；`C-02` 待确认。
