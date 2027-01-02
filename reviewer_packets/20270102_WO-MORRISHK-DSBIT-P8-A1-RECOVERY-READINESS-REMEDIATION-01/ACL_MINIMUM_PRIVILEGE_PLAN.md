# ACL MINIMUM PRIVILEGE PLAN — Keycloak F: / 灾备 H:

- 工单：`WO-MORRISHK-DSBIT-P8-A1-RECOVERY-READINESS-REMEDIATION-01`
- 性质：最小权限 ACL 修复方案与回滚方案（仅设计；本工单禁止修改真实 ACL）
- 依据：A1 预检审核包既有只读盘点记录（`F_INSTANCE_READ_ONLY_INVENTORY.md`、`SCRIPT_RISK_REGISTER.md` 等）；本轮未重新检查或修改 F:/E:/H: 真实 ACL。
- 当前状态：真实 ACL 未修改；目标 ACL 收口 `OPEN_OWNER_DECISION` / `NOT_GRANTED`。

## 1. 既有发现（引用既有证据）

根据 A1 预检阶段只读盘点记录：

- `F:\DsBit-Keycloak` 根目录、`data`、`app`、`logs`、`run` 以及 `H:\backup\DsBit-Morrishk-Disaster-Recovery` 根目录的 ACL 含宽泛主体（如 `Authenticated Users` Modify）；具体以预检审核包记录为准。
- `F:\DsBit-Keycloak\secrets`、`backups` 为较受限目录（SYSTEM/Administrators 方向），但本轮未读取 Secret 内容、未重新验证真实 ACL。
- 本工单隔离测试发现合成 Secret/目标目录继承宽泛 ACL 时，修订版 `preflight-keycloak.ps1` 与 `backup-keycloak.ps1` 默认 fail-closed；真实环境需先收口 ACL 或获得显式授权。

## 2. 最小权限目标设计

采用 SID 表达，避免本地化账户名差异：

- `SYSTEM` = `*S-1-5-18`
- `Administrators` = `*S-1-5-32-544`

| 路径类别 | 建议权限 | 说明 |
|---|---|---|
| `F:\DsBit-Keycloak` 根及 `app`、`data`、`logs`、`run` | 禁用继承；仅 `SYSTEM`、`Administrators` 完全控制（按需为实际运行账户保留最小权限） | 移除 `Authenticated Users`、`Users` 的修改/读取权限；Keycloak 以管理员/授权账户运行 |
| `F:\DsBit-Keycloak\secrets` 与 `local-secrets.env` | 禁用继承；仅 `SYSTEM`、`Administrators` 完全控制 | Secret 不得对普通用户/Authenticated Users 可读；不改变内容 |
| `F:\DsBit-Keycloak\backups` | 仅 `SYSTEM`、`Administrators` | 保留历史验收材料，限制读取/修改 |
| `H:\backup\DsBit-Morrishk-Disaster-Recovery` 根 | 建议仅 `SYSTEM`、`Administrators`，或保留根但仅对新建受限子目录授权 | 避免影响已有批次；若不能改根，则为新批次目录禁用继承并设受限 ACL |
| 新冷备份批次 `keycloak-cold-backup-<label>` | 仅 `SYSTEM`、`Administrators`，禁用继承 | 可由备份脚本显式 `-HardenDestinationAcl` 创建，或预先手工建立受限父目录 |
| 新 Secret 备份目录 `keycloak-secrets-<label>` | 仅 `SYSTEM`、`Administrators`，禁用继承 | 与普通批次分离，不得继承宽泛权限 |

说明：若实际运行 Keycloak 的不是 Administrators 成员，应仅为该专用服务账户添加所需最小权限（读取 app/data、读写 data/logs/run、读取 secrets），不得恢复 `Authenticated Users`/`Users` 的宽泛写权限。执行前必须由 Owner 确认运行账户。

## 3. 建议执行顺序（仅设计，未执行）

1. **只读盘点与备份 ACL**（未来授权窗口）：
   - 对 F: 与 H: 目标路径运行 `icacls <path> /save <acl-backup-file>`，将 ACL 备份保存到受限位置并计算 SHA256；记录当前 ACL 文本/清单。
   - 确认当前 Keycloak 运行账户、Trae/管理员账户仍保留访问，避免收口后无法运维。
2. **停止实例**：使用修订版 `stop-keycloak.ps1` 优雅停止 F:，确认无进程；不得在实例运行时修改数据目录 ACL。
3. **在合成环境演练**：可先对临时测试目录执行 ACL 命令并验证访问/回滚；本工单未对真实 ACL 执行。
4. **最小权限应用（示例命令，未执行）**：
   - 目录：`icacls "F:\DsBit-Keycloak\secrets" /inheritance:r /grant:r "*S-1-5-18:(OI)(CI)F" "*S-1-5-32-544:(OI)(CI)F"`
   - 文件：`icacls "F:\DsBit-Keycloak\secrets\local-secrets.env" /inheritance:r /grant:r "*S-1-5-18:F" "*S-1-5-32-544:F"`
   - 新批次/Secret 目录：由 `backup-keycloak.ps1 -HardenDestinationAcl` 设置，或按同模式预先建立受限父目录。
   - 对 F: 根/data/app/logs/run 逐路径应用；避免无差别递归修改 H: 根破坏历史批次。
5. **验证**：使用 `Get-Acl`/`icacls` 检查不存在 `Everyone`/`Authenticated Users`/`Users` 的 Allow 权限；验证 `SYSTEM`/`Administrators` 及授权服务账户可访问；运行 `preflight-keycloak.ps1`（不加测试跳过开关）确认 Secret ACL 检查通过。
6. **后续**：ACL 收口后再执行真实冷备份与 A1 恢复；本工单不执行。

## 4. ACL 回滚方案

1. 触发条件：收口后 Keycloak 无法启动/读取 data 或 Secret、管理员无法运维、备份脚本 ACL 检查异常、业务验收失败。
2. 回滚前：停止实例（优雅停止；失败不默认强杀），确认无并发写入；保留当前 ACL 清单与变更记录。
3. 回滚命令（示例，未执行）：对每个路径执行 `icacls <path> /restore <acl-backup-file>`；或按备份的 ACL 清单逐路径恢复继承与授权。
4. 验证：`Get-Acl` 与备份 ACL 对比；确认运行账户可访问；重新运行预检；启动实例并验证基线 issuer/JWKS。
5. 若 ACL 回滚失败：停止后续恢复操作，保留现场与 ACL 备份文件，报告 Owner；不得通过扩大权限到 `Everyone` 临时绕过。
6. ACL 回滚不影响 H2/Secret 内容；不得删除备份或 Secret 文件。

## 5. 风险与披露

- 本轮未修改真实 ACL，未读取真实 Secret/H2；上述命令仅为方案，不得视为已执行。
- 真实 F:/H: ACL 当前状态引用既有预检记录，本轮未重新检查；执行前须重新只读确认。
- 真实 ACL 收口需 Owner 明确授权；若未收口，修订版备份脚本默认 fail-closed，不会写入宽泛目标。
- 测试环境合成目录 ACL 宽泛，测试使用 `-TestSkipSecretAclCheck`/`-TestSkipDestinationAclCheck`；生产禁止使用这些测试开关。
