# EXECUTION REPORT — WO-MORRISHK-DSBIT-P8-A1-RECOVERY-READINESS-REMEDIATION-01

## 1. 工单与基线

- 工单：`WO-MORRISHK-DSBIT-P8-A1-RECOVERY-READINESS-REMEDIATION-01`
- 执行人：TRAE
- 状态：`OWNER_AUTHORIZED`
- 工作类型：恢复准备整改、隔离测试、证据交付
- 基线：A1 预检审核包最终提交 `da11471b312df823d151a5fdbb5109dd897aab5e`
- 审核仓库：`esanwu-bot/morrishk-site-upgrade-review`
- 审核分支：`review/20270102-wo-morrishk-dsbit-p8-a1-recovery-readiness-remediation-01`
- 审核包目录：`reviewer_packets/20270102_WO-MORRISHK-DSBIT-P8-A1-RECOVERY-READINESS-REMEDIATION-01/`

## 2. 最终结论

**`A1_READINESS_WITH_DISCLOSURE`**

说明：在工单授权范围内完成了停止、冷备份、启动前检查、恢复脚本的整改，并在隔离合成环境中通过 30/30 项测试。由于本轮禁止触碰真实 F:/E:/H:、真实 H2、真实 Secret、真实 ACL 和真实服务，真实环境下的脚本执行、Keycloak 26.8.4 实际启动、真实冷备份和真实恢复能力仍为 `NOT_VERIFIED`；真实 ACL 收口、真实冷备份写入、A1 实际恢复和 P9 均需 Owner 另行授权。

- A1 实际恢复：`BLOCKED / NOT_GRANTED`（保持不变）
- P9：`NOT_GRANTED`（保持不变）
- 本结论为技术整改结论，不构成 Owner 决策或实施授权。

## 3. 已完成工作

### 3.1 脚本整改（审核包 `scripts/`）

- `common.ps1`：新增根目录/端口/基线 Realm 参数（默认值保持 `F:\DsBit-Keycloak`、`java.exe`、`8081`、`dsbit-business-api`），统一提供进程匹配、端口监听查询、HTTP/Discovery/JWKS 基线校验、Secret ACL 检查、启动前检查。
- `stop-keycloak.ps1`：移除对缺失 `pwsh.exe` 的依赖，使用当前 PowerShell 主机路径；改用面向独立进程组的定向 `CTRL_BREAK_EVENT`（不再向调用方控制台广播 Ctrl+C）；默认不再强制终止，优雅关闭失败返回退出码 2，仅显式 `-AllowForceFallback` 才强制终止且校验 PID 归属。
- `launch-keycloak.ps1` / `start-keycloak.ps1`：启动前检查端口归属、进程、H2、配置、版本、Java、Secret ACL、基线 Realm/Issuer；使用 `CREATE_NEW_PROCESS_GROUP | CREATE_NEW_CONSOLE` 启动独立进程组包装器，便于定向优雅关闭；启动后验证监听 PID 归属、基线 Discovery issuer 严格匹配、JWKS 至少 2 把 RSA 密钥，拒绝 `-local`。
- `status-keycloak.ps1`：检查进程、端口监听归属、HTTP 就绪、基线 issuer 与 JWKS 校验。
- `preflight-keycloak.ps1`：独立只读启动前检查，输出结构化 JSON。
- `backup-keycloak.ps1`：完整冷备份范围（app、data/keycloak、交付包快照、bootstrap.done、metadata、可选 logs）；先优雅停止并确认无进程；H2 独占锁检测、稳定性复检、备份时间晚于最后 H2 写入；复制前后源/副本 SHA256 校验、源文件二次校验；生成 `backup_manifest.json` 与文件级 `SHA256SUMS.txt`；拒绝覆盖既有批次；Secret 仅在显式 `-IncludeSecrets` 时复制到独立受保护目录，不进入普通清单；目标 ACL 宽泛时默认 fail-closed，显式 `-HardenDestinationAcl` 才设置受限 ACL；默认不自动重启（需 `-RestartAfterBackup`）。
- `restore-keycloak.ps1`：仅接受完整冷备份批次目录；先校验 `backup_manifest.json`、`SHA256SUMS.txt`、H2 哈希；Secret 缺失或 ACL 异常时在修改数据前中止；优雅停止并确认无进程；将现有 data 移动到 `data\keycloak.pre-restore-<stamp>` 保留；恢复 data 并逐文件校验，必要时恢复 `bootstrap.done`；可选启动并验证基线；失败保留 pre-restore 现场。Secret 不由脚本覆盖恢复，必须人工授权处理。

### 3.2 方案文档

- `SCRIPT_RISK_REGISTER.md`：逐项风险、整改、残余披露与状态。
- `ISOLATED_TEST_REPORT.md`：隔离测试环境、30 项测试结果、测试限制。
- `COLD_BACKUP_PLAN.md`：完整冷备份方案、范围、一致性边界、Secret 隔离、防覆盖与校验。
- `ROLLBACK_PLAN.md`：恢复前保护、并发控制、失败隔离、回滚与验证、授权分层。
- `ACL_MINIMUM_PRIVILEGE_PLAN.md`：最小权限 ACL 方案及回滚方案（仅设计，未修改真实 ACL）。
- `OPERATIONS_RUNBOOK.md`：完整冷备份、恢复和回滚操作顺序。
- `OWNER_DECISION_REGISTER.md`：Owner 决策与授权边界登记。
- `EVIDENCE_INDEX.md`、`SHA256SUMS.txt`：交付索引与校验和。

### 3.3 隔离测试结果

- 环境：工作目录下合成沙箱，Windows PowerShell 5.1，合成 H2/Secret/交付包/应用目录，编译的合成测试进程与本地 mock HTTP 服务。
- 结果：**30/30 PASS**（详见 `evidence/isolated_test_results.json` 与 `evidence/isolated_test_raw.log`）。
- 覆盖：preflight 缺 H2/端口占用/合法基线/拒绝 `-local`/Secret ACL fail-closed；停止优雅关闭、默认不强制、显式强制；基线 Discovery/JWKS 正反例；mock 启动/状态/停止闭环；完整冷备份、Secret 隔离、拒绝覆盖、目标 ACL fail-closed、停止失败中止、H2 锁中止、交付包篡改中止；恢复校验、pre-restore 保留、备份篡改中止、Secret 缺失中止。

## 4. 本轮未执行事项（授权边界）

- 未对 F: 原始 Keycloak 实例执行启动、停止、恢复或配置修改。
- 未读取真实 H2、真实 Secret，未使用或输出任何真实凭据。
- 未写入 H: 灾备目录，未创建真实冷备份或 Secret 备份。
- 未修改 F:/E:/H: 的真实 ACL、文件、配置或数据库。
- 未创建/修改 Realm、Client、Scope、Mapper、Issuer。
- 未调用 Keycloak Admin REST，未进行真实环境 HTTP/Discovery/JWKS 探测，未检查真实端口/进程状态。
- 未修改业务仓库、业务代码、API 契约或 xgPmSys。
- 未进入 A1 实际恢复或 P9。

## 5. 主要披露

1. 真实环境脚本验证为 `NOT_VERIFIED`：隔离测试使用合成 H2/Secret 与 mock HTTP，不代表真实 Keycloak 26.8.4 启动、真实 H2 一致性或真实恢复能力已通过验证。
2. 真实 ACL 尚未修改：F:/H: 现有宽泛 ACL 依据 A1 预检记录（既有证据），本轮未重新检查或修改；真实冷备份前必须先按 ACL 方案收口目标 ACL，否则备份脚本默认 fail-closed。
3. Secret 备份需显式授权：`backup-keycloak.ps1` 默认不包含 Secret；完整冷备份需显式 `-IncludeSecrets` 并授权，Secret 必须进入独立受限目录。
4. 恢复脚本不覆盖 Secret、不自动恢复 app：`restore-keycloak.ps1` 恢复 data/keycloak 与必要 bootstrap.done；Secret 缺失时中止；app/交付包恢复需按操作手册在授权窗口人工处理。
5. 测试专用开关：`-TestSkipSecretAclCheck`、`-TestSkipDestinationAclCheck`、`-TestSkipDeliveryGitCheck` 仅用于隔离测试，生产执行禁止使用。
6. 现有 `keycloak-backup-acceptance.zip` 不是完整冷备份：仅含 H2/trace/manifest，不含 Secret/app/交付包/bootstrap 等；本工单未将其认定为可恢复备份。
7. 真实恢复能力仍为 `NOT_VERIFIED`，A1 仍为 `BLOCKED / NOT_GRANTED`，P9 为 `NOT_GRANTED`。

## 6. 停止条件

已完成本轮整改、隔离测试与证据交付；停止并等待 Owner 决定是否进入真实冷备份和 A1 恢复阶段。本工单不包含 A1 实际恢复、真实备份写入、真实服务启动或 P9 授权。
