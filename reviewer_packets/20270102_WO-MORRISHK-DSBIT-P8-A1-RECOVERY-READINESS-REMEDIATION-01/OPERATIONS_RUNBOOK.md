# OPERATIONS RUNBOOK — 完整冷备份、恢复与回滚顺序（未来授权执行版）

- 工单：`WO-MORRISHK-DSBIT-P8-A1-RECOVERY-READINESS-REMEDIATION-01`
- 适用范围：后续 Owner 授权后的真实冷备份与 A1 恢复准备；本工单未执行以下真实操作。
- 基线：`http://127.0.0.1:8081/realms/dsbit-business-api`（`dsbit-business-api`）；不得用 `-local` 替代。
- 当前状态：A1 实际恢复 `BLOCKED / NOT_GRANTED`；P9 `NOT_GRANTED`；真实冷备份 `NOT_GRANTED`；真实 ACL 修改 `NOT_GRANTED`。

## 0. 执行前授权与检查

1. Owner 明确授权本轮执行阶段（ACL 收口、真实冷备份、A1 启动/恢复、P9 分别授权）。
2. 确认不包含任何 `-TestSkip*` 测试开关。
3. 确认修订版脚本来自本审核包，且脚本 SHA256 与 `SHA256SUMS.txt` 一致。
4. 确认目标目录/端口/进程检查结果；不得触碰 E: 实例或修改其配置；8081 归属由 Owner 决定。

## 1. 阶段 A：只读预检

执行（仅检查，不启动）：

```powershell
powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\preflight-keycloak.ps1 `
  -Root 'F:\DsBit-Keycloak' -ProcessName 'java.exe' -Port 8081 -BaselineRealm 'dsbit-business-api'
```

通过条件：`ok=true`；版本 26.8.4、kc.bat/conf/H2/Secret/Java 正常；无匹配进程；8081 未被占用；基线 Realm 不含 `-local`。
失败处理：停止，不启动；若 8081 被 E: 或其他进程占用，报告 Owner，不自动结束进程。

## 2. 阶段 B：完整冷备份（写入 H: 需单独授权）

1. 确认 F: 实例处于停止状态；若运行中，先执行阶段 D 的优雅停止步骤（默认不强杀）。
2. 确认目标 ACL 已按 `ACL_MINIMUM_PRIVILEGE_PLAN.md` 收口，或 Owner 已授权 `-HardenDestinationAcl`。
3. 执行（示例；`Label` 使用时间戳；Secret 备份需明确授权）：

```powershell
powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\backup-keycloak.ps1 `
  -Root 'F:\DsBit-Keycloak' `
  -BackupRoot 'H:\backup\DsBit-Morrishk-Disaster-Recovery' `
  -DeliveryPackage 'C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\DsBit-Keycloak-Local' `
  -Label (Get-Date -Format 'yyyyMMdd-HHmmss') `
  -ProcessName 'java.exe' -Port 8081 -BaselineRealm 'dsbit-business-api' `
  -IncludeSecrets -SecretsSource 'F:\DsBit-Keycloak\secrets\local-secrets.env'
```

4. 通过条件：退出码 0；输出 `backup_verified=true`、`backup_after_last_h2_write=true`、`stop_graceful=true`；批次目录包含 `backup_manifest.json`、`SHA256SUMS.txt`、app/data/delivery_package/run/metadata；Secret 位于独立目录。
5. 记录批次路径、`backup_manifest_sha256`、Secret 目录与文件哈希（不打印 Secret 内容）。
6. 失败处理：中止；保留失败批次/FAILED 标记，不覆盖历史备份；检查 ACL、H2 锁、进程、交付包哈希。

## 3. 阶段 C：启动 F: 并验证基线

仅在 Owner 授权启动 F: 后执行：

```powershell
powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\start-keycloak.ps1 `
  -Root 'F:\DsBit-Keycloak' -ProcessName 'java.exe' -Port 8081 -BaselineRealm 'dsbit-business-api' -TimeoutSeconds 180
```

通过条件：退出码 0；`baseline_verified=true`；`baseline_issuer=http://127.0.0.1:8081/realms/dsbit-business-api`；`baseline_jwks_keys` 至少 2 且均为 RSA；监听 8081 的 PID 属于 F: 实例。

状态复核：

```powershell
powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\status-keycloak.ps1 `
  -Root 'F:\DsBit-Keycloak' -ProcessName 'java.exe' -Port 8081 -BaselineRealm 'dsbit-business-api'
```

若失败：不修改基线预期消除差异；停止并保留现场；按阶段 E 处理。

## 4. 阶段 D：优雅停止

```powershell
powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\stop-keycloak.ps1 `
  -Root 'F:\DsBit-Keycloak' -ProcessName 'java.exe' -Port 8081 -BaselineRealm 'dsbit-business-api' -TimeoutSeconds 60
```

- 退出码 0：优雅停止成功。
- 退出码 2：优雅关闭未完成且未强制终止；保留进程与数据，报告 Owner；不得默认改为强杀。
- 仅 Owner 明确批准时才可考虑 `-AllowForceFallback`，并记录强制终止原因。

## 5. 阶段 E：恢复与回滚（需单独授权）

### 5.1 从完整冷备份恢复 data

```powershell
powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\restore-keycloak.ps1 `
  -Root 'F:\DsBit-Keycloak' `
  -BackupDir 'H:\backup\DsBit-Morrishk-Disaster-Recovery\keycloak-cold-backup-<label>' `
  -ProcessName 'java.exe' -Port 8081 -BaselineRealm 'dsbit-business-api' -TestSkipStop:$false
```

脚本行为：先校验备份全部哈希与 H2 哈希 → 校验 Secret 存在/ACL → 优雅停止 → 将现有 `data\keycloak` 移至 `data\keycloak.pre-restore-<stamp>` → 恢复 data 并校验 → 可选 `-StartAfterRestore` 启动并验证基线。Secret 不由脚本覆盖恢复；app/交付包恢复需按授权人工处理。

### 5.2 恢复失败回滚

1. 若恢复启动失败：记录 `pre_restore_dir`；停止实例（优雅优先，失败不强杀）。
2. 保留失败恢复数据：将 `data\keycloak` 改名为 `data\keycloak.failed-restore-<stamp>`。
3. 将 `data\keycloak.pre-restore-<stamp>` 移回 `data\keycloak`。
4. 校验 H2 哈希与恢复前一致；按需恢复 `bootstrap.done`、app/配置（授权后）。
5. 启动并验证基线 issuer/JWKS；若仍失败，保留现场并停止，报告 Owner。

## 6. 后续独立验证（另行授权）

- Client、Scope、Audience Mapper、Client Secret、业务 Token 闭环需要 Admin REST/业务链路验证，本工单禁止，当前 `NOT_VERIFIED`。
- P9 验收、BFF/Ds Bit issuer 切换、真实冷备份写入、ACL 修改均需 Owner 分别授权。

## 7. 禁止事项清单（执行全程）

禁止使用 `-TestSkipSecretAclCheck`、`-TestSkipDestinationAclCheck`、`-TestSkipDeliveryGitCheck` 于生产；禁止运行 `configure-keycloak.py` 修改配置；禁止修改基线预期为 `-local`；禁止覆盖历史备份；禁止未授权启停 E:、修改 F:/E:/H:、读取真实 Secret/H2 内容或调用 Admin REST。
