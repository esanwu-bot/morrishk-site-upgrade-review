# 脱敏证据目录说明

所有证据均来自隔离库 `morrishk_admin_test` 合成数据、官方运行目录 `runtime\admin-api\readiness\official-20261229\` 或由该运行结果整理；不含密码、密钥、访问令牌或生产配置。

| 文件 | 来源 | 说明 |
| --- | --- | --- |
| `r02_audit_sample.jsonl` | `official-20261229\persistence\r02_audit\audit.jsonl` | R02 两条合成审计记录（`pending_commit`、`committed`），用于核对字段、顺序与 `record_sha256` |
| `r05_rotated_files.txt` | `official-20261229\persistence\r05_audit\` | R05 并发轮转后 30 个轮转文件 + active + 锁文件清单 |
| `r10_manual_resolution_audit.jsonl` | `official-20261229\recovery\r10_audit\audit.jsonl` | R10 人工解除完整链条：`pending_commit` → `recovery_unresolved` → `manual_resolution`（含 operator/reason/resolved_as） |
| `r11_lost_after_commit_worker_result.json` | `official-20261229\recovery\r11_lost_after_commit_result.json` | R11 COMMIT 已提交但响应丢失的 worker 结果（`COMMIT_RESULT_UNKNOWN`） |
| `r11_lost_before_commit_worker_result.json` | `official-20261229\recovery\r11_lost_before_commit_result.json` | R11 驱动无响应且未提交的 worker 结果（`COMMIT_RESULT_UNKNOWN`） |
| `concurrency_r12_a.json` / `concurrency_r12_b.json` | `official-20261229\concurrency\` | R12 第一次成功更新（含 before/expected_after revision）与旧 revision 拒绝结果 |
| `concurrency_r13_*.json` / `concurrency_deadlock_*.json` | 同上 | R13 行锁等待、锁超时 1205 与真实死锁 1213 worker 结果 |
| `concurrency_r14.json` | 同上 | R14 事务注入失败 worker 结果（`INJECTED_TRANSACTION_FAILURE`） |
| `concurrency_r15_update.json` / `concurrency_r15_rollback.json` | 同上 | R15 主表与搜索表一致提交及注入回滚 worker 结果 |
| `db_baseline_snapshot.json` | 测试结束后对 10001–10005 合成行的查询 | 主表恢复后字段、搜索表共享字段、revision，用于证明合成数据已恢复基线 |
| `DB_STATE_COMPARISON.md` | 根据上述日志/结果整理 | 脱敏前后状态对比说明 |

说明：`r11_*` 与 `concurrency_*` worker 结果文件仅反映 worker 返回层（成功响应或异常类/错误码），数据库实际提交/回滚与门禁状态由官方日志中的 PASS 断言记录，见 `logs/R06_R11_recovery.log` 与 `logs/R12_R15_concurrency.log`。