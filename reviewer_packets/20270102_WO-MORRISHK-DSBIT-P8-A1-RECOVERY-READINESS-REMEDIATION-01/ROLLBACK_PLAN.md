# ROLLBACK PLAN — A1 Recovery Failure Rollback Design

- 工单：`WO-MORRISHK-DSBIT-P8-A1-RECOVERY-READINESS-REMEDIATION-01`
- 对应脚本：`scripts/restore-keycloak.ps1`、`scripts/stop-keycloak.ps1`、`scripts/start-keycloak.ps1`、`scripts/status-keycloak.ps1`
- 状态：设计完成；真实回滚能力 `NOT_VERIFIED`；真实恢复/回滚实施 `NOT_GRANTED`。

## 1. 回滚原则与授权分层

- **已有文件/历史记录支持**：备份校验逻辑、pre-restore 目录保留、优雅停止、启动前检查、基线 Discovery/JWKS 校验、进程/端口归属检查；已在隔离合成测试中验证。
- **仅有理论设计、尚未验证**：真实 F: Keycloak 26.8.4 启动后回滚、真实 H2 恢复后 Realm/Client 数据验证、真实 Secret/ACL 回滚、真实 8081 冲突处置、真实业务 Token 闭环。
- **必须另行授权才能执行**：F: 启停/恢复、真实冷备份/恢复、真实 Secret 备份/恢复、真实 ACL 修改、Realm/Client/Scope/Mapper 修改、Admin REST 调用、8081/E: 冲突处置、A1 实际恢复、P9。
- 明确声明：脚本存在不等于恢复能力已验证；真实恢复能力保持 `NOT_VERIFIED`。

## 2. 恢复前保护

1. 仅接受完整冷备份批次目录（含 `backup_manifest.json`、`SHA256SUMS.txt`、`data\keycloak`）；拒绝 legacy acceptance ZIP 作为完整恢复源。
2. 恢复前先校验 `SHA256SUMS.txt` 全部文件哈希、`backup_manifest.json`、备份 H2 哈希与 `manifest.h2_sha256` 一致；任一失败立即中止，不停止实例、不移动数据。
3. 检查 Secret 文件存在且 ACL 合规（真实环境不加测试跳过开关）；缺失或 ACL 异常时在修改任何数据前中止。
4. 通过修订版 `stop-keycloak.ps1` 优雅停止实例并确认无匹配进程；默认不允许强制回退。
5. 将现有 `data\keycloak` 移动到 `data\keycloak.pre-restore-<yyyyMMdd-HHmmss>`，不删除、不覆盖；若目标目录已存在则中止。

## 3. 并发写入控制

- 停止后确认 `Get-KeycloakProcesses` 无匹配实例进程；确认 8081 无本实例进程监听。
- 备份阶段使用 H2 独占打开检测、稳定性窗口、复制前后 SHA256 校验；恢复阶段复制后逐文件校验恢复文件哈希。
- 若停止失败（退出码非 0，含默认不强杀退出 2），恢复脚本中止，不移动现有 data。
- 真实环境执行前仍需确认无外部工具/脚本并发写 H2；发现并发写入立即中止并保留现场。

## 4. 失败隔离与现场保留

- 恢复失败不删除现有数据：已移动到 `data\keycloak.pre-restore-*` 的目录保留；失败输出 `pre_restore_preserved=<path>`。
- 新恢复目录若复制失败，保留 `data\keycloak` 与 pre-restore 现场，不自动清理；由 Owner 决定后续。
- 冷备份失败时批次目录若已创建，写入 `FAILED.txt` 并保留，不覆盖其他批次；未创建批次则无残留。
- 失败恢复产生的数据与原始数据目录隔离（独立 pre-restore 目录）；禁止用覆盖方式“重试”同一路径。

## 5. 恢复原始 H2 和配置

- 修订版 `restore-keycloak.ps1` 从已校验批次复制 `data\keycloak` 全部活动文件到 F: 的 `data\keycloak`；逐文件校验哈希；恢复后再次校验 `dsbit_auth.mv.db` 哈希等于 manifest。
- 若 `run\bootstrap.done` 缺失且备份中存在，则从备份恢复该标记。
- **配置/app 恢复**：脚本不自动覆盖 `app\keycloak-26.8.4` 或 `conf`；如失败涉及 app/配置损坏，需在 Owner 授权窗口按冷备份 `app\keycloak-26.8.4` 与 `delivery_package` 人工比对恢复；不得在未授权情况下覆盖 F: 文件。
- **Secret**：恢复脚本不覆盖 Secret；Secret 缺失时中止。若需从独立 Secret 备份恢复，必须另行授权并先确认目标 ACL 受限，仅恢复 `local-secrets.env`，不打印内容。

## 6. 恢复后启动与数据/Realm 验证

1. 可选 `-StartAfterRestore` 调用修订版 `start-keycloak.ps1`；或人工在授权窗口启动。
2. 启动前检查：版本 26.8.4、kc.bat/conf、H2 存在非空、Secret 存在/ACL、Java、无已有进程、端口 8081 空闲/归属、基线 Realm 非 `-local`。
3. 启动后验证：
   - master Discovery HTTP 200；
   - 进程/监听归属：监听 8081 的 PID 必须属于 F: 实例进程；
   - 基线 Discovery：`http://127.0.0.1:8081/realms/dsbit-business-api/.well-known/openid-configuration` HTTP 200，`issuer` **逐字符等于** `http://127.0.0.1:8081/realms/dsbit-business-api`，拒绝 `-local`；
   - JWKS：`.../protocol/openid-connect/certs` HTTP 200，至少 2 把 RSA 密钥且含 `kid`。
4. Client、Scope、Audience Mapper、Client Secret、业务 Token 闭环：需要调用 Admin REST 或业务链路，本工单不授权；真实执行时另行授权验证。当前状态 `NOT_VERIFIED`。
5. 真实数据内容（Realm/Client 清单）未在本轮读取；只能通过后续授权验证，不能仅凭文件哈希宣称 Realm 内容正确。

## 7. 8081 端口占用与 E: 冲突处理

- 启动前检查发现 8081 被占用时，`preflight-keycloak.ps1`/`start-keycloak.ps1` 直接阻断并列出占用 PID，不自动停止占用进程。
- E: `E:\workspace\keycloak-local` 的 `dsbit-business-api-local` 不得视为替代基线；不得自动停止 E: 或修改其配置；8081 归属/切换必须由 Owner 明确决定并另行授权。
- 若真实恢复后 8081 冲突，停止操作并保留 F: 数据与 pre-restore 现场；不强制结束非本实例进程。

## 8. Secret 缺失、ACL 异常与启动失败

- Secret 缺失：`restore-keycloak.ps1` 在停止/移动数据前中止（隔离测试 T10c 通过）。
- Secret ACL 异常：默认 fail-closed，拒绝继续；不得用测试跳过开关绕过生产检查。
- 启动失败：`restore-keycloak.ps1 -StartAfterRestore` 输出 `restore_start_failed=true` 与 `manual_rollback_pre_restore_dir`；保留 pre-restore，不自动删除恢复数据。
- 启动后基线校验失败：启动脚本返回非 0；应停止实例（优雅停止失败则不强制，报告 Owner），保留现场并调查，不修改基线预期消除差异。

## 9. 人工回滚到 pre-restore 的步骤（仅设计，需授权）

1. 确认无 F: 实例进程且端口未被本实例占用；必要时使用修订版停止脚本优雅停止。
2. 将失败恢复的 `data\keycloak` 改名为 `data\keycloak.failed-restore-<stamp>` 保留（不删除）。
3. 将 `data\keycloak.pre-restore-<stamp>` 移回 `data\keycloak`。
4. 核对 H2 哈希与恢复前记录一致；如涉及 `bootstrap.done`/Secret/app，按备份与授权逐项恢复。
5. 启动并验证基线 issuer/JWKS；失败则再次停止并保留现场，等待 Owner 决定。
6. 以上步骤均需 Owner 授权后执行；本轮未执行。

## 10. 失败时不破坏原始 F: 数据的保证与限制

- 设计保证：备份先校验后操作；停止不默认强杀；现有 data 移动而非删除；恢复复制后校验；失败保留 pre-restore；Secret 缺失/备份篡改在修改前中止；目标/源分离。隔离测试 T10/T10b/T10c 已验证这些保护逻辑。
- 限制：真实 F: 上未执行恢复；真实 H2 一致性、真实 Keycloak 启动、真实 Secret/ACL、真实 app/配置恢复均 `NOT_VERIFIED`；不能将隔离测试通过表述为真实恢复能力 PASS。
