# OWNER DECISION REGISTER — WO-MORRISHK-DSBIT-P8-A1-RECOVERY-PRECHECK-01

- 工单：`WO-MORRISHK-DSBIT-P8-A1-RECOVERY-PRECHECK-01`
- Owner 决策：`OWNER_AUTHORIZED`（仅本只读前置核验 + 方案设计）
- 实际恢复实施：`NOT_GRANTED`；P9：`NOT_GRANTED`
- 本轮最终建议：`BLOCKED`（A1 技术路线仍为首选，但 P0 前置未满足前不建议进入实施）
- 技术建议不构成 Owner 决策或实施授权；以下全部决策项当前 `NOT_DECIDED` / `NOT_GRANTED`。

## 1. 待 Owner 决策事项

| 编号 | 决策项 | 选项/建议 | 当前状态 |
|---|---|---|---|
| D1 | 是否解除 A1 前置阻塞并进入 A1 恢复实施 | 暂不进入（当前建议 `BLOCKED`）/ 完成前置后另行授权 / 其他 | **`NOT_DECIDED`** |
| D2 | 修复 SR-01：PowerShell 7 缺失 | 安装/确认 `pwsh.exe` 可用；或授权修改 `stop-keycloak.ps1` 使用可用 PowerShell；或暂缓 | **`NOT_DECIDED` / `NOT_GRANTED`** |
| D3 | 是否授权创建完整冷备份到 `H:\backup\DsBit-Morrishk-Disaster-Recovery\` | 授权新时间戳批次（含 app+活动 H2+交付包+bootstrap.done+受限 ACL）/ 不授权 / 仅设计 | **`NOT_GRANTED`** |
| D4 | 是否授权 Secret 独立安全保留（复制 `local-secrets.env` 到受限目录或加密容器） | 授权受限副本 / 不复制仅保留原位 / 其他 | **`NOT_GRANTED`** |
| D5 | 是否接受/收口 F: data/app/logs/run 与 H: 备份根 ACL | 授权收口（关闭继承、限定 SYSTEM+Administrator）/ 维持并披露 | **`NOT_DECIDED`** |
| D6 | 8081 端口与 E: 实例处置 | F: 接管 8081；E: 保持停止或另排实例/端口（需另审 E: 停止方式）/ 其他 | **`NOT_DECIDED`** |
| D7 | 是否授权启动 F: 原实例及启动前检查（端口/进程/H2/ACL） | 另行明确授权（时间窗、检查项、执行人）/ 不授权 | **`NOT_GRANTED`** |
| D8 | 是否授权恢复后基线验证（Discovery/Issuer/JWKS/Realm/Client/Scope/Audience/Token） | 另行授权只读/受控验证窗口 / 暂不授权 | **`NOT_GRANTED`** |
| D9 | 是否授权使用/修改脚本（start/stop/backup/restore/common） | 授权修复并复验 / 不修改仅按运行手册控制 / 其他 | **`NOT_DECIDED`** |
| D10 | 是否授权运行 `configure-keycloak.py` | 否（A1 默认禁用）/ 仅配置缺失且另行授权（需先备份、审阅变更）/ 其他 | **`NOT_DECIDED`** |
| D11 | 是否授权 Admin REST / Secret 读取或重置 | 否 / 另行严格授权（最小范围、脱敏）/ 其他 | **`NOT_GRANTED`** |
| D12 | 是否授权回滚演练/恢复验证（隔离环境或受控窗口） | 另行授权演练 / 暂不演练（恢复能力保持 `NOT_VERIFIED`）/ 其他 | **`NOT_GRANTED`** |
| D13 | 历史验收与偏差处置（TTL 270s、Full scope allowed 等） | 维持并披露 / 另行裁定修复 / 其他 | **`NOT_DECIDED`** |
| D14 | P9 授权 | 否 / 另行明确授权 | **`NOT_GRANTED`** |
| D15 | 是否接受本工单最终建议 `BLOCKED` 及解除条件 | 接受 / 要求补充 / 其他 | **`NOT_DECIDED`** |

## 2. 进入 A1 实施前必须满足的最小条件（建议）

1. **SR-01**：确认 PowerShell 7 `pwsh.exe` 可用或修复 stop 脚本；在授权窗口验证 `stop-keycloak.ps1` 优雅关闭成功，无强制回退。
2. **完整冷备份**：按 `COLD_BACKUP_PLAN.md` 创建并校验完整冷备份（app + 活动 H2/trace + 交付包 `abae218` + `bootstrap.done` + 启动参数/Java 记录；Secret 独立受限保留；H: 受限子目录；源/副本 SHA256 一致；批次时间晚于 H2 最后写入）；旧 acceptance zip 不作完整备份。
3. **前置校验/运行手册**：确认 8081 空闲/归属；确认活动 H2 存在/哈希一致；启动后验证 F: PID/监听归属；验证基线 Discovery `issuer` 逐字符匹配、JWKS 结构、Realm/Client/Scope/Audience（需授权）。
4. **回滚路径**：确认失败隔离、pre-restore/冷备份恢复、Secret/ACL 异常处理、E:/8081 冲突处理；恢复能力仍为 `NOT_VERIFIED`，如需演练另行授权。
5. **Owner 授权**：A1 实际启动/恢复、任何 Secret/ACL/脚本修改、验证窗口、P9 均需 Owner 逐项明确授权；本工单不自动进入实施。

## 3. 当前保持不变的边界

- 目标 Issuer 严格保持 `http://127.0.0.1:8081/realms/dsbit-business-api`；`dsbit-business-api-local` 不视为替代基线。
- P8 执行事实及披露 `OWNER_ACCEPTED_WITH_DISCLOSURE`；P8 独立复核/最终验收 `BLOCKED / PENDING`；Issuer 根因只读交付 `OWNER_ACCEPTED_WITH_DISCLOSURE`。
- A1/A2/B/C1/C2 决策仍为 `NOT_DECIDED`；恢复实施 `NOT_GRANTED`；P9 `NOT_GRANTED`。
- 本工单完成后 TRAE 停止并等待 Owner 决定；不自行启动 A1 恢复、不写备份、不启停服务、不进入 P9。
