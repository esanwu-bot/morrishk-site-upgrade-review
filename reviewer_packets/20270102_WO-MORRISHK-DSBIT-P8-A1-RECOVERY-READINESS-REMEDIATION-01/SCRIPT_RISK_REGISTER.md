# SCRIPT RISK REGISTER — A1 Recovery Readiness Remediation

- 工单：`WO-MORRISHK-DSBIT-P8-A1-RECOVERY-READINESS-REMEDIATION-01`
- 基线：`da11471b312df823d151a5fdbb5109dd897aab5e`
- 状态口径：`MITIGATED_IN_ISOLATION`（隔离测试通过，真实环境未验证）、`OPEN_OWNER_DECISION`（需 Owner 决定/授权）、`NOT_VERIFIED`（未在真实环境验证）、`DISCLOSED`（已知限制）。

| ID | 原风险/发现 | 整改措施 | 残余风险/披露 | 状态 |
|---|---|---|---|---|
| R-01 | `stop-keycloak.ps1` 优雅关闭硬编码 `pwsh.exe`，当前环境仅有 PowerShell 5.1，可能直接失败并默认强杀 | 使用当前 PowerShell 主机（`powershell.exe`/`pwsh.exe` 自动选择）；不再依赖 PATH 中 `pwsh.exe` | 需当前主机具备控制台附加与定向事件能力；真实 Keycloak 进程组需由修订版启动脚本创建 | `MITIGATED_IN_ISOLATION`；真实环境 `NOT_VERIFIED` |
| R-02 | 默认强制终止可能造成 H2 未刷盘/损坏 | 默认优雅失败返回退出码 2 且不杀进程；仅显式 `-AllowForceFallback` 才强杀，且 PID 必须匹配实例根目录 | 旧方式启动的进程若不在独立进程组，定向事件可能失败并返回 2（不会误杀调用方）；需用修订版启动脚本 | `MITIGATED_IN_ISOLATION`；`DISCLOSED` |
| R-03 | 原优雅关闭向整个控制台广播 Ctrl+C，可能误伤调用方/测试进程 | 启动脚本用 `CREATE_NEW_PROCESS_GROUP` 启动包装器；停止脚本仅向目标进程组发送定向 `CTRL_BREAK_EVENT` | 需要修订版启动脚本启动实例；跨会话/权限受限场景未在真实环境验证 | `MITIGATED_IN_ISOLATION`；`DISCLOSED` |
| R-04 | 原备份仅覆盖 `data\keycloak`，不含 app、交付包、bootstrap、配置元数据；现有 acceptance ZIP 非完整冷备份 | 新 `backup-keycloak.ps1` 覆盖 app、data/keycloak、交付包快照、bootstrap.done、metadata、可选 logs；验证交付包 SHA256SUMS 与 Git HEAD | 真实 F: 全量备份未执行；交付包 Git HEAD 校验在生产需 `.git` 可用；测试使用合成包并跳过 Git 检查 | `MITIGATED_IN_ISOLATION`；真实备份 `NOT_GRANTED` |
| R-05 | Secret 明文可能进入普通归档/清单 | Secret 仅在显式 `-IncludeSecrets` 时复制到独立目录，独立 `secrets_manifest.json`，不进入普通 manifest/SHA256SUMS；输出不打印内容 | 真实 Secret 备份需 Owner 明确授权；目标 Secret 目录 ACL 必须受限 | `MITIGATED_IN_ISOLATION`；真实 Secret `NOT_GRANTED` |
| R-06 | 备份未验证实例停止、H2 锁、并发写入与复制一致性 | 先调用无强制优雅停止并检查无进程；H2 独占锁检测；稳定性复检；复制前后 SHA256 校验；源文件二次校验；备份时间晚于最后 H2 写入 | 真实 H2 未读取/验证；测试为合成 H2 | `MITIGATED_IN_ISOLATION`；真实 `NOT_VERIFIED` |
| R-07 | 备份目标 ACL 宽泛可能导致未授权读取/篡改 | 目标 ACL 含 `Everyone`/`Authenticated Users`/`Users` 时默认 fail-closed；仅显式 `-HardenDestinationAcl` 才设置 SYSTEM+Administrators 受限 ACL | 真实 H:/F: ACL 未修改；H: 根 ACL 仍宽泛，需先按 ACL 方案收口或授权 `-HardenDestinationAcl` | `OPEN_OWNER_DECISION` |
| R-08 | 原启动前检查不足，可能误用被其他实例占用的 8081 或缺失 H2 | `preflight-keycloak.ps1`/`start-keycloak.ps1` 检查版本、kc.bat、conf、H2 存在/非空/可选哈希、Secret 存在/ACL、Java、已有进程、端口占用、基线 Realm/Issuer 不含 `-local` | 真实 F: 未执行；E: 8081 冲突处置需 Owner 决定；端口检查依赖本机 TCP 状态 | `MITIGATED_IN_ISOLATION`；`OPEN_OWNER_DECISION` |
| R-09 | 启动后可能被其他实例/错误 Realm 伪就绪 | 启动后验证监听 PID 归属 Keycloak 进程；验证基线 Discovery issuer 严格等于 `http://127.0.0.1:<port>/realms/dsbit-business-api`；验证 JWKS 至少 2 把 RSA 密钥 | 真实 Keycloak 26.8.4 未启动验证；mock 仅验证逻辑 | `MITIGATED_IN_ISOLATION`；真实 `NOT_VERIFIED` |
| R-10 | 原恢复脚本可能覆盖现场且缺少备份校验 | `restore-keycloak.ps1` 仅接受完整冷备份目录；先校验 manifest/SHA256SUMS/H2；优雅停止；现有 data 移至 `data\keycloak.pre-restore-<stamp>` 保留；恢复后逐文件校验 | 未自动恢复 app/交付包；Secret 不覆盖恢复；真实恢复能力未验证 | `MITIGATED_IN_ISOLATION`；真实恢复 `BLOCKED / NOT_GRANTED` |
| R-11 | 恢复失败可能破坏原始 F: 数据 | 先校验备份；Secret 缺失/ACL 异常在修改前中止；移动而非删除现有 data；失败保留 pre-restore 现场；脚本不删除失败现场 | 真实回滚未执行；若 app/配置需回滚需人工按手册处理 | `MITIGATED_IN_ISOLATION`；`DISCLOSED` |
| R-12 | `configure-keycloak.py` 会修改 Realm/Client/Scope/Mapper | 未修改、未执行；A1 恢复流程明确不使用该脚本 | 脚本仍为变更型工具，误用会改写配置；需 Owner/操作员遵守运行手册禁止项 | `DISCLOSED`；执行 `NOT_GRANTED` |
| R-13 | 测试专用跳过开关被误用于生产 | 开关仅用于隔离合成环境；文档明确生产禁用；ACL fail-closed 测试证明不加开关会拒绝宽泛 ACL | 运行手册需复核实际命令行不含 `-TestSkip*` | `DISCLOSED` |
| R-14 | PowerShell 5.1 对 `List[object]` 转数组存在 `Argument types do not match` 问题 | 使用 `$entries.ToArray()` 规避；30 项隔离测试在 PowerShell 5.1 下通过 | 需继续在 PowerShell 5.1/7 验证；本轮仅 PowerShell 5.1 | `MITIGATED_IN_ISOLATION` |
| R-15 | 真实环境未验证，脚本存在不等于恢复能力已验证 | 明确区分隔离测试与真实执行；所有真实操作留待 Owner 授权 | 真实 Keycloak 启动、真实 H2/Secret/ACL、真实备份恢复均 `NOT_VERIFIED` | `NOT_VERIFIED` |

## 逐脚本状态（隔离审查/测试）

| 脚本 | 隔离测试 | 真实环境 | 说明 |
|---|---|---|---|
| `common.ps1` | 通过 | `NOT_VERIFIED` | 参数默认保持生产路径/端口/基线 |
| `preflight-keycloak.ps1` | 通过 | `NOT_VERIFIED` | 只读检查；含 ACL fail-closed |
| `stop-keycloak.ps1` | 通过 | `NOT_VERIFIED` | 定向进程组优雅关闭；默认不强制 |
| `launch-keycloak.ps1` | 通过（mock 启动） | `NOT_VERIFIED` | 新进程组包装器；真实 Keycloak 未启动 |
| `start-keycloak.ps1` | 通过（mock 启动/基线校验） | `NOT_VERIFIED` | 真实 26.8.4 未启动 |
| `status-keycloak.ps1` | 通过（mock） | `NOT_VERIFIED` | 真实实例未检查 |
| `backup-keycloak.ps1` | 通过（合成完整冷备份） | `NOT_VERIFIED` / 真实写入 `NOT_GRANTED` | 真实 H2/Secret/ACL 未触碰 |
| `restore-keycloak.ps1` | 通过（合成恢复/篡改中止） | `NOT_VERIFIED` / 真实恢复 `NOT_GRANTED` | 真实 F: 未恢复 |
