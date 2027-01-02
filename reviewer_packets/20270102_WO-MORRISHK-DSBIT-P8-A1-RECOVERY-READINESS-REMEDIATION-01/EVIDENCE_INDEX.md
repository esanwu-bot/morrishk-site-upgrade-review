# EVIDENCE INDEX — WO-MORRISHK-DSBIT-P8-A1-RECOVERY-READINESS-REMEDIATION-01

## 1. 基线与来源

- 工单：`WO-MORRISHK-DSBIT-P8-A1-RECOVERY-READINESS-REMEDIATION-01`
- 基线提交：`da11471b312df823d151a5fdbb5109dd897aab5e`（A1 预检审核包最终提交）
- 审核分支：`review/20270102-wo-morrishk-dsbit-p8-a1-recovery-readiness-remediation-01`
- 前序 A1 预检包：`reviewer_packets/20270102_WO-MORRISHK-DSBIT-P8-A1-RECOVERY-PRECHECK-01/`
- 前序决策包：`reviewer_packets/20270102_WO-MORRISHK-DSBIT-P8-ISSUER-BASELINE-RECOVERY-DECISION-01/`
- 前序根因包：`reviewer_packets/20270102_WO-MORRISHK-DSBIT-P8-ISSUER-ROOT-CAUSE-01/`

## 2. 交付文件

| 文件 | 用途 | 状态/备注 |
|---|---|---|
| `EXECUTION_REPORT.md` | 执行报告与最终结论 | `A1_READINESS_WITH_DISCLOSURE` |
| `SCRIPT_RISK_REGISTER.md` | 风险清单、整改、残余披露 | 真实环境 `NOT_VERIFIED` |
| `ISOLATED_TEST_REPORT.md` | 隔离测试报告 | 30/30 PASS（合成环境） |
| `COLD_BACKUP_PLAN.md` | 完整冷备份方案 | 设计完成；真实写入 `NOT_GRANTED` |
| `ROLLBACK_PLAN.md` | 回滚方案 | 设计完成；真实回滚 `NOT_VERIFIED` / `NOT_GRANTED` |
| `ACL_MINIMUM_PRIVILEGE_PLAN.md` | ACL 最小权限与回滚方案 | 仅设计；真实 ACL 未修改 |
| `OPERATIONS_RUNBOOK.md` | 冷备份/恢复/回滚操作顺序 | 未来授权执行版；本轮未执行 |
| `OWNER_DECISION_REGISTER.md` | Owner 决策与授权登记 | 恢复/P9/备份/ACL 均未授权 |
| `EVIDENCE_INDEX.md` | 本索引 | — |
| `SHA256SUMS.txt` | 文件级校验和 | 覆盖本包除自身外全部文件 |

## 3. 修订脚本（`scripts/`）

- `common.ps1`
- `preflight-keycloak.ps1`
- `stop-keycloak.ps1`
- `launch-keycloak.ps1`
- `start-keycloak.ps1`
- `status-keycloak.ps1`
- `backup-keycloak.ps1`
- `restore-keycloak.ps1`

全部脚本已通过 PowerShell 语法解析检查，并在隔离合成环境回归测试；真实 F:/E:/H: 环境未执行，状态 `NOT_VERIFIED`。

## 4. 测试证据与夹具

- `evidence/isolated_test_results.json`：30 项测试结果（30 PASS / 0 FAIL）。
- `evidence/isolated_test_raw.log`：隔离测试完整原始输出。
- `tests/run_isolated_tests.py`：隔离测试运行脚本（引用工作目录合成沙箱）。
- `tests/fakejava.cs`、`tests/fakejava-stubborn.cs`：合成优雅/顽固进程夹具源码。
- `tests/mock_keycloak.py`：本地 mock Discovery/JWKS 服务。

说明：测试夹具中的 H2/Secret/交付包均为合成数据；未读取真实 H2/Secret，未访问真实 Keycloak Admin REST。

## 5. 证据状态口径

| 事项 | 状态 |
|---|---|
| 隔离脚本测试 | 30/30 PASS（仅隔离合成环境） |
| 真实环境脚本执行/启动/停止/备份/恢复 | `NOT_VERIFIED`（本工单禁止执行） |
| 真实 ACL 状态与修改 | 引用既有预检记录；本轮未检查/未修改；`OPEN_OWNER_DECISION` |
| 真实 H2 / Secret 内容 | 未读取，`NOT_VERIFIED` |
| A1 实际恢复 | `BLOCKED / NOT_GRANTED` |
| P9 | `NOT_GRANTED` |
| 最终技术结论 | `A1_READINESS_WITH_DISCLOSURE` |

## 6. 边界声明

本包仅交付审核仓库文档、修订脚本与隔离测试证据；未修改 F:/E:/H:、业务仓库、业务代码、API 契约或 xgPmSys；未创建真实备份、未恢复、未启动/停止任何真实服务、未调用 Admin REST、未进入 A1 实际恢复或 P9。所有真实操作等待 Owner 明确授权。
