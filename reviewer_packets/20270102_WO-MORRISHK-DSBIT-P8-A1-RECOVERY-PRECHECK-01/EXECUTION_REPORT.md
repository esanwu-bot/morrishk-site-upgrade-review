# EXECUTION REPORT — WO-MORRISHK-DSBIT-P8-A1-RECOVERY-PRECHECK-01

- 工单：`WO-MORRISHK-DSBIT-P8-A1-RECOVERY-PRECHECK-01`
- 执行人：TRAE；执行日期：2027-01-02（Asia/Shanghai）
- Owner 决策：`OWNER_AUTHORIZED`
- 执行范围：`READ_ONLY_STATIC_REVIEW + BACKUP_ROLLBACK_DESIGN`
- 实际恢复实施：`NOT_GRANTED`；P9：`NOT_GRANTED`
- 最终建议：**`BLOCKED`**（A1 技术路线本身仍为首选，但存在必须在实际恢复前修复/验证的 P0 前置；在完成前置并另行授权前，不建议进入 A1 实际恢复）
- 目标 Issuer（严格保持）：`http://127.0.0.1:8081/realms/dsbit-business-api`

## 1. 执行边界与未执行事项

本轮仅做静态文件阅读、元数据核对、权限摘要、哈希校验和方案设计：

- 未执行任何 PowerShell、Python、批处理或 Keycloak 脚本（含 dry-run/只读模拟）；
- 未启动、停止、重启 Keycloak 或其他服务；未执行备份、恢复、解压、导入；
- 未读取 H2 数据库内容、Secret 内容或敏感凭据；未输出 Secret 值；
- 未调用 Keycloak Admin REST；未新增 HTTP/Discovery/JWKS 探测；未做当前端口/进程/服务检查；
- 未修改 F:/E:/H: 任何文件、脚本、配置、ACL、环境变量或数据库；
- 未修改业务代码、测试、API 契约、Schema；未触碰业务仓库；未修改 xgPmSys 或 Owner 状态；
- 历史 PID、端口和服务状态仅作为历史证据引用，未表述为本轮实时状态。

## 2. 输入证据核对结果

### 2.1 原始交付包（Doubao 目录）

- 路径：`C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\DsBit-Keycloak-Local`
- Git HEAD：`abae2188601660bea2aa4eb02db6931755f76ee1`（分支 `review/20261225-keycloak-local-deploy-01`，工作区干净）
- 历史：`6721ff73a2f15245b92777e4eb4b36766c216673`（2026-12-25 13:14:13，原始交付）→ `abae218...`（2026-12-25 13:42:57，KCF-01～KCF-04 整改）
- `SHA256SUMS.txt`：39 条，逐项实测 **39/39 一致，0 缺失/0 不匹配**；覆盖交付包除自身外全部文件。
- 关键脚本 SHA256 与交付清单一致（见 `SCRIPT_STATIC_REVIEW.md`）。
- 已静态阅读：`scripts\common.ps1`、`start-keycloak.ps1`、`stop-keycloak.ps1`、`status-keycloak.ps1`、`backup-keycloak.ps1`、`restore-keycloak.ps1`、`configure-keycloak.py`；`config\keycloak-local-reference.conf`；`README.md`；`docs\deployment.md`、`operations.md`、`oauth2-configuration.md`、`acceptance-report.md`、`sensitive-scan.md`；`evidence\configuration_summary.json`、`KC-14_operations_backup_restore.json`、`KC-10_persistence.json`、`KCF-03_stale_pid_guard.json`、`version_and_download.json`。
- 未逐行审查 `scripts\acceptance-test.py`、`browser-admin-check.*`（非本工单重点恢复脚本；仅核对哈希/元数据）。

### 2.2 F: 原始实例（只读元数据）

- 根目录存在：`F:\DsBit-Keycloak`；Keycloak 版本 `26.8.4`（`version.txt` 26 B，SHA256 `c4ef8d2c...`）。
- `app\keycloak-26.8.4`：502 文件 / 190,781,099 B；含 `bin\kc.bat` 等；`conf\keycloak.conf` 1,151 B（SHA256 `c0eafd9c...`）。
- `data\keycloak`（当前活动 H2）：`dsbit_auth.mv.db` 2,072,576 B，mtime 2026-12-25 13:48:29；`dsbit_auth.trace.db` 135,394 B，mtime 2026-12-25 12:50:48。
- `secrets\local-secrets.env`：存在，386 B，mtime 2026-12-25 13:40:32；**内容未读取**；ACL 仅 `NT AUTHORITY\SYSTEM:(F)` 与 `PC-20260409SKMJ\Administrator:(F)`。
- `backups\keycloak-backup-acceptance.zip`：419,289 B，SHA256 `5bb906cb8482496584ba8ff6945ca971d90a42838d576d00527a005f73a650ad`，与 `.sha256` 记录一致；归档仅含 H2/trace + manifest，**不含 secrets/config/app/scripts**；manifest 记录 H2 2,076,672 B（sha256 `136d5784...`），与当前 H2（2,072,576 B，mtime 13:48:29）不是同一状态；备份时间 13:41:18 早于当前 H2 最后写入 13:48:29。
- `F:\DsBit-Keycloak\scripts` 与 `docs` **不存在**；原交付脚本/文档仅在上述 Doubao 交付包中。
- `run\bootstrap.done` 存在（0 B，2026-12-25 12:34:21）；`run\keycloak.pid` 存在（8 B，2026-12-25 13:41:50，历史 PID 文件，未据此判断当前进程）；`run` 另有 5 个辅助 `.py` 及日志（仅元数据，未读内容）。
- 权限摘要：`secrets`、`backups` 为 `SYSTEM + Administrator` 完全控制（无继承）；根目录、`data`、`data\keycloak`、`app`、`logs`、`run` 含 `Authenticated Users:(M)` / `BUILTIN\Users:(RX)`（继承自根）。
- 依赖：`JAVA_HOME=D:\Program Files (x86)\java\jdk-17.0.20.1+1`，`java.exe` 存在（50,296 B）；`pwsh.exe` 不在 PATH，常见安装路径亦未发现（`C:\Program Files\PowerShell\7` 等不存在）；系统仅见 Windows PowerShell 5.1。
- 磁盘：F: 可用约 154.82 GB；H: 可用约 55.18 GB。
- 历史记录：D3 终态记录 2027-01-02 18:21 三服务停止（Owner 确认关闭 TRAE）；本工单未做当前端口/进程检查，当前运行状态 `NOT_VERIFIED`。

### 2.3 历史恢复记录

- 根因 packet `9cfeabc...`（D1/D2/D3）：原始根因、方案、备份与探测历史记录。
- 决策分析 packet `45a44a9`（分支 `review/20270102-wo-morrishk-dsbit-p8-issuer-baseline-recovery-decision-01`）：前序只读决策包，结论为有条件首选 A1、恢复能力 `NOT_VERIFIED`、全部决策 `NOT_DECIDED`。
- 原交付 KC-01～KC-14 验收（`docs/acceptance-report.md`，2026-12-25）：14 PASS/0 FAIL；KC-14 记录历史执行备份（exit 0）与恢复（exit 0），恢复后健康、Realm/Client/Token 正常；KC-10 记录正常停止/重启持久化；KCF-03 记录 stale PID 防护测试。以上均为**历史证据**，本轮未重新执行。

## 3. 关键发现摘要

1. **脚本与 F: 匹配度**：`common.ps1` 固定根目录 `F:\DsBit-Keycloak`、版本 `26.8.4`、H2 数据目录、Secret 路径、端口 8081 与交付包一致；`configure-keycloak.py` 目标 Realm `dsbit-business-api`、Client `dsbit-local-synthetic-client`、Scope/Mapper 与配置摘要一致；`SHA256SUMS` 39/39 校验通过；Git HEAD 与输入一致且工作区干净。
2. **P0 阻塞项——优雅停止依赖缺失**：`stop-keycloak.ps1` 通过临时 helper 调用 `pwsh.exe` 发送 Ctrl+C；当前环境 PATH 与常见安装路径未发现 `pwsh.exe`。若在此环境执行，优雅关闭路径将失败并回退 `Stop-Process -Force`，存在 H2 最近提交未落盘/数据回退风险（原交付记录已披露该历史故障）。在实际恢复前必须安装/确认 PowerShell 7 或修复停止脚本并验证，否则任何 stop/backup/restore/rollback 都不可靠。
3. **现有备份不是完整冷备份**：`backup-keycloak.ps1` 仅复制 `data\keycloak` 到 `F:\...\backups` 并打包，不包含 `secrets`、`app`、交付包脚本/文档/配置、`run\bootstrap.done`、Java/启动参数记录；不向 `H:\backup\DsBit-Morrishk-Disaster-Recovery\` 写入；不校验源/副本哈希一致、不检查优雅停止是否成功、不校验 H2 锁/并发写入；现有 `keycloak-backup-acceptance.zip` 仅 2 个数据文件 + manifest，且早于当前 H2 最后写入，不能认定为完整冷备份或可恢复备份。
4. **启动脚本缺少恢复关键前置校验**：`start-keycloak.ps1` 只检查 F: home 的 Java 进程，不检查 8081 是否被 E:/其他服务占用；`Wait-KeycloakHttpReady` 仅探测 master Discovery，若 8081 由其他 Keycloak 占用可能误报 ready；不检查活动 H2 是否存在/可读，不校验基线 Realm `dsbit-business-api` 或 issuer 是否逐字符等于 Owner 基线。
5. **恢复脚本仅为数据级恢复**：`restore-keycloak.ps1` 校验 ZIP 外层 SHA256，保留 `data\keycloak.pre-restore-<ts>` 并恢复 `data\keycloak`，但不恢复 secrets/config/app/脚本，不验证 manifest 内部逐文件哈希，不做恢复后基线 Realm/issuer/JWKS 校验，失败时不自动回滚；历史 KC-14 成功不等同于当前恢复能力已验证。
6. **配置脚本是变更型工具**：`configure-keycloak.py` 会创建/更新 Realm、Scope、Client、删除 synthetic client 的多余 default/optional scope 绑定、upsert Audience Mapper，并写入 `evidence/configuration_summary.json`；非事务性、无 dry-run；A1 恢复不应运行它（除非另行授权且确认配置缺失）。
7. **权限与路径风险**：F: 根/data/app/logs/run 及 H: 灾难恢复根目录含 `Authenticated Users:(M)`；`secrets`/`backups` 已限制为 SYSTEM+Administrator。冷备份目标必须在 H: 下创建关闭继承的受限子目录，避免 H2/敏感材料暴露；Secret 必须独立安全保留，不进入普通归档。
8. **脚本位置风险**：F: 部署目录不含 `scripts`/`docs`，恢复依赖 Doubao 交付包路径；冷备份必须包含该交付包固定提交快照与 SHA256SUMS，实际执行前必须再次校验 HEAD 与哈希清单。

## 4. 最终决策输出（逐项回答工单 §9）

| # | 问题 | 回答 |
|---|---|---|
| 1 | 原始交付脚本是否可信、是否与 F: 实例匹配？ | **基本可信且匹配，但非无条件通过**：脚本路径/版本/端口/数据目录/Secret 路径与 F: 一致；Git HEAD `abae218` 干净、SHA256SUMS 39/39 通过；F: 实际部署目录不含脚本/文档，脚本仅位于 Doubao 交付包；停止脚本的 `pwsh.exe` 依赖在当前环境缺失；启动/备份/恢复脚本存在下述必须控制的缺口。综合：`PASS_WITH_DISCLOSURE`（停止脚本与冷备份用途 `BLOCKED`）。 |
| 2 | 是否存在必须先修复的脚本风险？ | **是**。P0：① `stop-keycloak.ps1` 优雅关闭依赖 `pwsh.exe` 当前缺失；② 现有备份脚本不是完整冷备份且不验证优雅停止/源副本一致性；③ 启动脚本无 8081 占用/归属校验，可能被 E:/其他服务伪 ready；④ 启动脚本无 H2 存在性/完整性校验；⑤ 备份/恢复未校验 stop 退出码/强制回退标志，恢复无恢复后校验/自动回滚；⑥ F:/H: 权限过宽需在备份目标收口。 |
| 3 | F: 当前数据和依赖是否具备完整冷备份条件？ | **具备数据/依赖基础，但须满足前置后执行**：app 26.8.4（502 文件/190.8 MB）、活动 H2 2 个文件、secrets 386 B、交付包 `abae218`、Java 17.0.20.1、H: 55.18 GB 可用均存在；但必须确认无 F: Java 写入、修复/验证优雅停止、创建受限 H: 子目录并执行完整备份与哈希验证。当前**尚未创建**完整冷备份；旧 acceptance zip 不符合。 |
| 4 | Secret 依赖能否在不暴露凭据的情况下安全保留？ | **可以（仅设计，未执行）**：`secrets` 目录与文件 ACL 已限定 SYSTEM+Administrator；方案为将 `local-secrets.env` 字节级复制到独立受限目录/加密容器，不进入普通归档与普通 manifest，不读取/打印内容；仅记录存在性、大小、mtime、ACL，哈希仅在受限清单内校验；内容可用性本轮 `NOT_VERIFIED`（未读取）。 |
| 5 | 现有回滚路径是否完整？ | **不完整**。现有 `restore-keycloak.ps1` 仅恢复 H2 数据并保留 pre-restore 目录，缺少 secrets/config/app/脚本的完整备份、恢复后基线验证、失败自动回滚、端口/进程冲突处理；历史 KC-14 是过去执行证据，当前恢复能力 `NOT_VERIFIED`。需按 `COLD_BACKUP_PLAN.md` 与 `ROLLBACK_PLAN.md` 补全并经单独授权验证。 |
| 6 | 是否建议进入 A1 恢复实施？ | **否，当前 `BLOCKED`**。A1 技术路线仍为首选，但在 P0 前置（pwsh/优雅停止验证、完整冷备份执行与验证、ACL 收口、端口/H2/基线校验、回滚路径确认）完成并获 Owner 明确实施授权前，不得进入 A1 实际恢复。 |
| 7 | 哪些风险必须由 Owner 决定？ | 见 `OWNER_DECISION_REGISTER.md`：是否授权修复/安装 PowerShell 7 或修改脚本；是否授权创建完整冷备份到 H:（含独立 Secret 备份）；是否接受/收口 F:/H: ACL；8081 与 E: 实例处置；是否授权启动 F: 与后续基线验证；是否授权任何 configure/Admin REST/Secret 操作；恢复实施与 P9 授权。全部当前 `NOT_DECIDED` / `NOT_GRANTED`。 |

## 5. 最终建议

**`BLOCKED`**

- 不是否定 A1 技术路线：脚本与 F: 实例匹配、数据/依赖在盘、原 Realm 仍是唯一直接基线来源；
- 但存在必须先解决的 P0 脚本/环境/备份/权限前置，且本轮未执行任何恢复、备份写入或实时探测；
- 解除 `BLOCKED` 的最小条件：① 确认/安装 PowerShell 7 并验证 `stop-keycloak.ps1` 优雅关闭成功（无 `graceful_shutdown_incomplete_fallback_force=true`）；② 按 `COLD_BACKUP_PLAN.md` 完成并校验完整冷备份（含独立 Secret 保留与 H: 受限子目录）；③ 修复/确认启动前端口、H2、基线 Realm/Issuer 校验及回滚步骤；④ Owner 明确授权下一阶段（启动/恢复/验证/P9 分别授权）。
- 本轮到此停止，等待 Owner 对下一阶段作出明确决定；不自动启动 A1 恢复、不写备份、不启停服务、不进入 P9。

## 6. 补充证据引用（Doubao SHA256 核验口径说明）

- 归档工单：`WO-MORRISHK-DSBIT-P8-A1-PRECHECK-DOUBAO-CLARIFICATION-ARCHIVE-01`；新增补充说明：`DOUBAO_SHA256_VERIFICATION_SCOPE_CLARIFICATION.md`。
- 口径补充：同一交付包目录、同一 Git HEAD `abae218...`、同一份 39 项 `SHA256SUMS.txt` 下，Doubao 此前实际复算 26 项，结果 `CONFIRMED / 26_OF_26_MATCH`；其余 13 项均属清单条目，此前未读取、未计算 SHA-256，其独立哈希及处理方式 `NOT_VERIFIED`；TRAE 报告的 39/39 属执行方报告结果，状态 `REPORTED`；两次核验差异源于核验策略；F: `secrets\local-secrets.env` 与 H2 数据文件不属于这 39 项且未重新读取（`NOT_VERIFIED`）。
- 本节仅为补充证据引用，不改写原始执行结果，不改变 A1 `BLOCKED` 结论，不构成恢复实施或 P9 授权。
