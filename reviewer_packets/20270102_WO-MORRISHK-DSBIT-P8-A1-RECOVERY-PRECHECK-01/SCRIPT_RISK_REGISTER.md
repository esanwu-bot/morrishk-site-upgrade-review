# SCRIPT RISK REGISTER

- 工单：`WO-MORRISHK-DSBIT-P8-A1-RECOVERY-PRECHECK-01`
- 依据：静态审查交付包 `abae218...`、F: 只读元数据、历史验收证据（未执行脚本/未实时探测）
- 状态标签：`OPEN` / `BLOCKED` / `MITIGATION_REQUIRED_BEFORE_A1`

| ID | 级别 | 风险 | 证据 | 影响 | 必须动作/前置 | 当前状态 |
|---|---|---|---|---|---|---|
| SR-01 | **P0** | `stop-keycloak.ps1` 优雅关闭依赖 `pwsh.exe`，当前 PATH/常见路径缺失 | `stop-keycloak.ps1` L36-45 调用 `pwsh.exe`；本轮 `shutil.which('pwsh.exe')=None`，`C:\Program Files\PowerShell\7\pwsh.exe` 不存在；历史 KC-14 曾成功（当时环境可用） | 停止/备份/恢复时优雅关闭失败 → `graceful_shutdown_incomplete_fallback_force=true` → 强制杀 Java，H2 最近提交可能未刷盘（交付文档记录过该历史故障） | 安装/确认 PowerShell 7 可用，或修改 stop 脚本使用可用 PowerShell 并验证优雅关闭；在 A1 前验证输出含 `sent_ctrl_c_pid` 且无强制回退 | `BLOCKED` |
| SR-02 | **P0** | 现有 `backup-keycloak.ps1` 不是完整冷备份；acceptance zip 不完整且早于当前 H2 | 脚本只复制 `data\keycloak`；manifest 注明 secrets 不复制；zip 419,289 B 仅 H2/trace+manifest；备份 13:41:18 早于当前 H2 mtime 13:48:29，H2 大小不同（2,076,672 vs 2,072,576） | 不能恢复完整可运行部署；旧备份回滚会丢失 13:41–13:48 状态；缺 secrets 无法登录/取 Token；缺 app/脚本/config | 按 `COLD_BACKUP_PLAN.md` 创建完整冷备份（app+活动 H2+交付包+启动参数+Java 记录+独立 Secret 保留+受限 H: 子目录）；旧 zip 不当作完整备份 | `MITIGATION_REQUIRED_BEFORE_A1` |
| SR-03 | **P0** | 备份脚本不校验优雅停止结果、不校验源/副本一致、无并发写入检查 | `backup-keycloak.ps1` L12-13 调用 stop 后只检查 Java 进程；未检查 stop 退出码/`graceful_shutdown_incomplete_fallback_force`；L18-35 只对 stage 副本算哈希，未算源哈希；无锁/mtime 稳定性检查 | 强制终止后仍可能生成不一致 H2 备份；副本与源不一致无法发现；并发写入风险 | 冷备份前检查 stop 输出/退出码、无 Java 进程、无文件锁、H2 mtime 稳定；源/副本双哈希比对；备份时间晚于最后 H2 写入；验证后记录 | `MITIGATION_REQUIRED_BEFORE_A1` |
| SR-04 | **P0** | 启动脚本不检查 8081 占用/归属；`Wait-KeycloakHttpReady` 可能误报 ready | `start-keycloak.ps1` 只查 F: home Java 进程（L9-13），未查 8081 监听；`common.ps1` L46-51 只 GET master Discovery 200；若 E:/其他 Keycloak 占 8081 可能返回 200 | F: 子进程绑定失败退出，脚本误报 ready；后续验收可能误打 E: `-local` 实例；基线错误 | A1 前先验证 8081 空闲/归属；启动后验证 F: Java PID 命令行含 F: home、监听 PID 属于 F:、baseline Realm Discovery issuer 逐字符匹配；处理 E: 实例需 Owner 授权 | `MITIGATION_REQUIRED_BEFORE_A1` |
| SR-05 | **P0** | 启动脚本不检查活动 H2 是否存在/可读/完整；`dev-file` 缺失可能新建空库 | `start-keycloak.ps1` 只创建 `data` 父目录（L17），未检查 `data\keycloak\dsbit_auth.mv.db`；`start-dev` + H2 file | H2 缺失/损坏时可能初始化空库或失败；若误以空库启动会破坏“原 Realm 恢复”目标；启动可能触发内嵌 Schema 迁移 | 启动前检查 H2 存在、大小、mtime、与冷备份哈希一致；无冷备份不得启动；启动前后记录哈希/mtime；如启动产生 Schema 迁移需记录披露 | `MITIGATION_REQUIRED_BEFORE_A1` |
| SR-06 | P1 | start/status 只验证 master Discovery/健康，不验证基线 Realm `dsbit-business-api` 与 issuer | `common.ps1` L49、`status-keycloak.ps1` L15 均用 master Discovery；未查 `/realms/dsbit-business-api/...` | 无法证明 P8 冻结基线已恢复；可能重演 P8 误判；P8 仍 `BLOCKED/PENDING` | 恢复后必须单独执行获准的基线 Discovery issuer 逐字符校验、JWKS 结构校验、Realm/Client/Scope/Audience 校验（另行授权）；不得以 master ready 代替 | `MITIGATION_REQUIRED_BEFORE_A1` |
| SR-07 | P1 | `restore-keycloak.ps1` 仅恢复 H2 数据；无完整回滚/自动回滚/恢复后校验；忽略 stop 回退 | 脚本 L15-34；只校验 zip 外层 sha；不恢复 secrets/config/app/scripts；不验证 manifest 内部哈希；不验证基线；start 失败不回滚 | 失败恢复可能留下不完整部署；secrets 缺失无法登录；恢复后错误不可自动发现；历史 KC-14 成功不代表当前失败路径可靠 | 按 `ROLLBACK_PLAN.md` 补全：完整冷备份、pre-restore 保留、恢复后校验、失败隔离/手工回滚步骤、Secret 恢复策略；在授权窗口演练验证 | `MITIGATION_REQUIRED_BEFORE_A1` |
| SR-08 | P1 | `configure-keycloak.py` 会修改已有 Realm/Client/Scope/Mapper 并写交付包 evidence | 脚本 L61-148、L160-218、L253-255；PUT Realm/Scope/Client、删除 scope 绑定、upsert Mapper、写 summary；无 dry-run/事务 | 误运行会变更基线配置/删除 synthetic client 多余 scope 绑定/弄脏交付包；中途失败留部分状态；A1 恢复无需运行 | A1 期间禁用 configure-keycloak.py；如确需配置修复须 Owner 单独授权、先备份、审阅差异并接受非事务风险 | `MITIGATION_REQUIRED_BEFORE_A1` |
| SR-09 | P1 | F: 根/data/app/logs/run 与 H: 灾难恢复根目录 ACL 过宽 | 本轮 `icacls`：`Authenticated Users:(I)(M)`、`BUILTIN\Users:(I)(RX)` 出现在 F: 根、data、app、logs、run 及 H:\backup\DsBit-Morrishk-Disaster-Recovery；仅 secrets/backups 限制为 SYSTEM+Administrator | H2 认证数据/日志可被本机其他已认证用户修改；冷备份若直接放 H: 根会继承宽权限，扩大泄露/篡改面 | 在 H: 下创建关闭继承的受限子目录（SYSTEM+Administrator F）存放冷备份；评估 F: data/app/run 权限收口（需 Owner 授权/变更窗口）；Secret 保持独立受限 | `MITIGATION_REQUIRED_BEFORE_A1` |
| SR-10 | P1 | F: 部署目录不含 `scripts`/`docs`，恢复依赖 Doubao 交付包路径 | 本轮 `F:\DsBit-Keycloak\scripts`/`docs` 不存在；交付包位于 `C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\DsBit-Keycloak-Local`；Git HEAD `abae218` | 若 Doubao 目录不可用/被改动，A1 无受信脚本；脚本与 F: 的版本绑定可能漂移 | 冷备份必须包含固定提交 `abae218` 交付包快照与 SHA256SUMS；执行前复核 HEAD、39/39 校验、脚本哈希；考虑将受信包复制到受控运维目录（需授权） | `MITIGATION_REQUIRED_BEFORE_A1` |
| SR-11 | P2 | 本地 dev 模式/H2 单节点，无 HA/生产级备份；启动可能自动迁移 | `start-dev`、`dev-file`、H2；交付文档明确 local only；版本 26.8.4 与 H2 同版本，但未启动验证无迁移 | 仅适合本地开发；启动失败/迁移风险；不可作为生产方案 | 接受本地开发定位；启动前冷备份；记录启动日志与 Schema 状态；不得将此部署推广生产 | `DISCLOSED` |
| SR-12 | P2 | 旧备份/restore 副本累积；F: 存在历史 stale PID 文件 | `F:\...\backups` 及 `data\keycloak.pre-restore-*` 多份历史；`run\keycloak.pid` 8 B mtime 13:41:50；历史 D3 记录 18:21 服务停止 | 恢复时若误选旧 zip/旧 pre-restore 会回退错误状态；stale PID 文件可能触发清理逻辑（已有归属校验）；H2 副本多份增加敏感数据面 | 冷备份使用新时间戳批次；禁止用旧 acceptance zip 替代当前冷备份；不恢复 stale PID 文件；历史目录保留但标注非当前；实际执行前在授权下确认当前无 F: 进程 | `DISCLOSED` |
| SR-13 | P2 | Secret 内容/可用性未读取验证 | `secrets\local-secrets.env` 386 B、ACL 仅 SYSTEM+Administrator；本轮禁止读取内容 | 若 Secret 缺失/损坏/内容与 H2 不匹配，启动后 Admin 登录/Token 可能失败；无法在恢复前静态证明 | 冷备份独立安全保留；实际恢复前在授权下仅验证存在/ACL/大小/哈希一致性（不输出值）；若损坏按 Owner 授权恢复/重置策略处理，不自行读改 | `NOT_VERIFIED` |
| SR-14 | P2 | 次要脚本健壮性/可维护性问题 | `Assert-KeycloakSecretAcl` 依赖英文 ACL 名称；`common.ps1` `$KeycloakLog` 与实际日志路径不一致；`stop` 临时 helper 写入 `%TEMP%`；`backup/restore` 忽略 stop 退出码；`start` 未清理父进程残留 `KC_*` 环境变量 | 本地化 OS 误判 ACL；日志排查混淆；并发/临时文件风险；强制回退被忽略；环境变量污染 | 在恢复运行手册中显式校验 ACL 输出/stop 输出；执行前清理/隔离环境变量；脚本修复需另行授权并复验 | `DISCLOSED` |
| SR-15 | P2 | 历史证据不等于当前能力 | KC-01～14、KC-10、KC-14、KCF-03 均为 2026-12-25 历史执行；本轮未执行/未探测 | 若直接把历史 PASS 当当前恢复能力，会重演“以历史记录代替验证”的问题 | 报告与验收中明确 `EXISTING_RECORDED_EVIDENCE` / `NOT_VERIFIED`；实际恢复验证需新授权窗口并重新取证 | `DISCLOSED` |

## 必须由 Owner 决定的事项

1. 是否授权安装/确认 PowerShell 7 或修改 `stop-keycloak.ps1`（修复 SR-01）。
2. 是否授权创建完整冷备份到 `H:\backup\DsBit-Morrishk-Disaster-Recovery\`（新时间戳子目录、受限 ACL、独立 Secret 保留）（SR-02/03/09）。
3. 是否接受/收口 F: data/app/logs/run ACL 与 H: 备份根 ACL（SR-09）。
4. 8081 端口归属与 E: 实例处置（SR-04）。
5. 是否授权启动 F: 实例、基线验证（Discovery/JWKS/Realm）与后续 P9（SR-04/06）。
6. 是否授权任何 configure-keycloak.py 使用、Admin REST 调用或 Secret 操作（SR-08/13）。
7. 是否要求先完成脚本修复/回滚演练，再进入 A1 实施（当前建议 `BLOCKED`）。
