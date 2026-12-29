# 数据库状态对比（脱敏）

**数据库：** 隔离库 `morrishk_admin_test`，仅合成产品 10001–10005。  
**说明：** 本文件根据官方日志断言、worker 结果与测试结束后的基线快照整理；不包含凭据、生产数据或完整原始行内容。完整逐项断言见 `logs/R06_R11_recovery.log`、`logs/R12_R15_concurrency.log`；基线字段见 `db_baseline_snapshot.json`。

## 1. 测试结束后的合成数据基线（恢复后）

下表中 revision 为 `ProductRevision::fromRow()` 计算结果；主表与搜索表共享字段（`Mid`）一致：

| 产品 ID | 恢复后 Revision（前 19 位） | 主表 Description | 主表/搜索表共享 Mid |
| --- | --- | --- | --- |
| 10001 | `sha256-7b0abe333f878600...` | 合成测试产品 Alpha 中文描述 | 2 / 2 |
| 10002 | `sha256-5b2d275d8c48c498...` | 合成测试产品 #2 | 3 / 3 |
| 10003 | `sha256-b963b0c8b7c94f77...` | 合成测试产品 #3 | 4 / 4 |
| 10004 | `sha256-73624ff80d9a0c19...` | 合成测试产品 #4 | 5 / 5 |
| 10005 | `sha256-8c358f3bf2942249...` | 合成测试产品 #5 | 1 / 1 |

## 2. 关键场景前后状态对比

| 场景 | 操作前 | 操作/故障 | 操作后 | 证据 |
| --- | --- | --- | --- | --- |
| R11 `lost_after_commit`（产品 10001） | 主表/搜索表为基线 | 事务真实 COMMIT 成功，但调用方收到 `COMMIT_RESULT_UNKNOWN` | DB 实际已变更新值且搜索表一致；审计仅有 `pending_commit`；产品被门禁阻断；恢复后追加 `committed` 并解除门禁；最终恢复基线快照 | `r11_lost_after_commit_worker_result.json`；`R06_R11_recovery.log` 中 `R11_lost_after_commit_db_actually_committed`、`R11_unknown_committed_outcome_reconciled_to_committed`、`R11_synthetic_product_10001_restored_to_snapshot` |
| R11 `lost_before_commit`（产品 10002） | 主表/搜索表为基线 | 事务真实 ROLLBACK，调用方收到 `COMMIT_RESULT_UNKNOWN` | DB 未改变；审计仅有 `pending_commit`；门禁阻断；恢复后追加 `failed` 并解除门禁；最终恢复基线快照 | `r11_lost_before_commit_worker_result.json`；`R11_uncommitted_unknown_db_unchanged`、`R11_unknown_uncommitted_outcome_reconciled_to_failed`、`R11_synthetic_product_10002_restored_to_snapshot` |
| R12 Revision 冲突（产品 10003） | before revision `sha256-b963b0c8b7c94f77...` | Worker A 以该 revision 成功更新；Worker B 携带旧 revision 并发更新 | 仅 Worker A 提交（expected_after `sha256-f9632c2903d7f6cf...`）；Worker B 被拒 40903；DB 保留 A 结果未静默覆盖；仅成功更新有审计；最终恢复基线快照 | `concurrency_r12_a.json`、`concurrency_r12_b.json`；`R12_db_keeps_first_update_no_silent_overwrite`；`db_baseline_snapshot.json` |
| R13 行锁等待 | 合成产品行锁被持有者占用 | 竞争者等待行锁，持有者提交后竞争者再校验 revision | 竞争者等待后因 revision 过期被拒，无丢失更新 | `R13_competing_update_waited_on_row_lock`、`R13_no_lost_update_after_lock_wait`；`concurrency_r13_*.json` |
| R13 锁等待超时 | 合成产品行被长时间锁定，会话 `innodb_lock_wait_timeout` 设为短超时 | 竞争更新等待超 1205 | 报告 `DatabaseLockException`（驱动 1205），DB 保持未改变；超时持有者完成明确失败回滚 | `R13_lock_wait_timeout_safely_reported_1205`、`R13_lock_timeout_leaves_db_unchanged`；`concurrency_r13_timeout_*.json` |
| R13 真实死锁 | 两 worker 按相反顺序对两合成产品行加锁 | InnoDB 检测死锁 1213 | worker 安全处理并以退出码 0 结束，探针未写入任何数据 | `R13_real_deadlock_detected_and_reported_1213`、`R13_deadlock_probe_wrote_no_data`；`concurrency_deadlock_*.json` |
| R14 事务回滚 | 合成产品主表与搜索表为当前一致状态 | 事务内更新主表与搜索表后、写 pending 前注入回滚 | 主表与搜索表均回滚到操作前，无残留 pending 审计 | `R14_main_row_rolled_back`、`R14_search_row_rolled_back`、`R14_no_pending_audit_left_for_pre_pending_failure`；`concurrency_r14.json` |
| R15 搜索索引一致性（产品 10004） | before revision `sha256-73624ff80d9a0c19...`；主表与搜索表共享字段一致 | 事务内同步更新主表与搜索表并提交 | 提交成功（expected_after `sha256-c3cddd26196694ab...`）；共享字段 `PartNumber/BigCat/SmallCat/Mid` 全部一致；另一次事务注入回滚后主表/搜索表仍一致；最终恢复基线快照（10004 revision `sha256-73624ff80d9a0c19...`，Mid 主/搜索=5/5） | `concurrency_r15_update.json`、`concurrency_r15_rollback.json`；`R15_*` 断言；`db_baseline_snapshot.json` |

## 3. 审计持久化状态示例

- R02：`r02_audit_sample.jsonl` 含 2 条记录，`pending_commit` → `committed`，同一 `operation_id=op-r02-a`，顺序保持，各含 `record_id` 与 `record_sha256`。
- R05：`r05_rotated_files.txt` 记录 30 个轮转文件（`audit-000001.jsonl` … `audit-000030.jsonl`）、active `audit.jsonl` 与 `audit.lock`；日志断言 60 条记录跨文件全局顺序保持、无丢失。
- R10：`r10_manual_resolution_audit.jsonl` 含 3 条记录：`pending_commit` → `recovery_unresolved` → `manual_resolution`，原记录保留，人工解除记录含 `operator=readiness-operator`、`reason=synthetic manual verification`、`resolved_as=failed`、`resolved_at`、`record_sha256`。