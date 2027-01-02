# OWNER DECISION REGISTER

- 工单：`WO-MORRISHK-DSBIT-P8-A1-RECOVERY-READINESS-REMEDIATION-01`
- 基线：`da11471b312df823d151a5fdbb5109dd897aab5e`
- 说明：以下为本轮技术整改后的建议与授权状态；技术结论不构成 Owner 决策，也不构成实施授权。

## 1. 本轮结论与状态

| 事项 | 状态 | 说明 |
|---|---|---|
| 本轮整改技术结论 | `A1_READINESS_WITH_DISCLOSURE` | 修订脚本与方案已交付；隔离测试 30/30 PASS；真实环境未验证 |
| A1 实际恢复 | `BLOCKED / NOT_GRANTED` | 保持不变；需 Owner 另行决定并授权 |
| P9 | `NOT_GRANTED` | 保持不变 |
| 真实冷备份写入 H: | `NOT_GRANTED` | 本工单未写入；需 Owner 明确授权 |
| 真实 Secret 备份/读取/使用 | `NOT_GRANTED` | 本工单仅用合成 Secret 测试；真实 Secret 未读取 |
| 真实 ACL 修改（F:/H:） | `NOT_GRANTED` | 仅制定方案；需 Owner 授权 |
| F: 实例启停/恢复/配置修改 | `NOT_GRANTED` | 本工单未执行；需 Owner 授权 |
| E: 实例启停/配置/8081 冲突处置 | `NOT_GRANTED` | 需 Owner 决定；不得自动停止 E: |
| Realm/Client/Scope/Mapper/Issuer 变更 | `NOT_GRANTED` | 本工单未执行；禁止用 `-local` 替代基线 |
| `configure-keycloak.py` 执行 | `NOT_GRANTED` | 变更型脚本；A1 恢复流程不使用 |
| 业务仓库修改/commit/push/PR | `NOT_GRANTED` | 仅审核仓库文档与脚本交付 |
| xgPmSys 工作项/Owner 状态修改 | `NOT_GRANTED` | 本工单未修改 |

## 2. 待 Owner 决定事项

| 决策项 | 状态 | 建议/说明 |
|---|---|---|
| 是否接受本轮 `A1_READINESS_WITH_DISCLOSURE` 并进入真实冷备份准备 | `NOT_DECIDED` | 技术建议：可进入下一阶段准备，但需先处理 ACL 与授权 |
| 是否批准 ACL 最小权限方案并在真实 F:/H: 执行 | `NOT_DECIDED` | 真实 ACL 当前未修改；执行前需确认运行账户与 ACL 备份 |
| 是否授权真实完整冷备份写入 H:（含/不含 Secret） | `NOT_DECIDED` | 需明确批次目录、ACL 收口、是否 `-IncludeSecrets` 及 Secret 独立受限目录 |
| 是否授权启动 F: 原始实例进行 A1 恢复验证 | `NOT_DECIDED` | 需 8081 归属/E: 冲突先决决定；启动后需基线验证窗口 |
| 是否授权从完整冷备份恢复/回滚 F: | `NOT_DECIDED` | 需明确恢复源批次、失败回滚窗口、Secret/app 处理 |
| 是否授权 P9 后续验收 | `NOT_DECIDED` | 当前 `NOT_GRANTED` |
| 是否授权使用 `-HardenDestinationAcl` 由备份脚本创建受限目标目录 | `NOT_DECIDED` | 属于真实 ACL 修改，需明确授权 |

## 3. 必须保留的披露

1. 隔离测试通过不等于真实恢复能力通过；真实 Keycloak 26.8.4 启动、真实 H2/Secret/ACL、真实冷备份和真实恢复均为 `NOT_VERIFIED`。
2. 真实 ACL 尚未修改；未收口时备份脚本默认 fail-closed，不能完成真实冷备份。
3. 现有 `keycloak-backup-acceptance.zip` 不是完整冷备份；不得作为 A1 恢复源。
4. 测试专用跳过开关仅用于隔离测试，生产禁用。
5. 恢复脚本不覆盖 Secret、不自动恢复 app；相关操作需另行授权与人工步骤。
6. A1 实际恢复仍为 `BLOCKED / NOT_GRANTED`，P9 为 `NOT_GRANTED`；本工单完成不自动启动恢复。
