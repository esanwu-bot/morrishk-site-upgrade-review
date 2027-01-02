# COLD BACKUP PLAN — F: 原始 Keycloak 26.8.4 完整冷备份方案

- 工单：`WO-MORRISHK-DSBIT-P8-A1-RECOVERY-PRECHECK-01`
- 性质：设计文档；**本工单未创建、覆盖或写入任何备份文件**
- 目标目录（仅设计，未写入）：`H:\backup\DsBit-Morrishk-Disaster-Recovery\`
- 源实例：`F:\DsBit-Keycloak`（Keycloak 26.8.4）
- 目标基线：`http://127.0.0.1:8081/realms/dsbit-business-api`

> 现有 `F:\DsBit-Keycloak\backups\keycloak-backup-acceptance.zip` 仅含 H2/trace + manifest（无 secrets/config/app/脚本），且创建时间 2026-12-25 13:41:18 早于当前 H2 mtime 13:48:29，**不得认定为完整冷备份或可恢复备份**，也不得直接用于本次 A1 恢复回滚。

## 1. 备份范围与完整性边界

### 1.1 必须备份的内容（完整冷备份批次）

| 组件 | 源路径 | 说明/边界 |
|---|---|---|
| Keycloak 发行版 | `F:\DsBit-Keycloak\app\keycloak-26.8.4\` | 502 文件 / 190,781,099 B；含 `bin\kc.bat`、`lib`（483 jar）、`conf` 等；或使用经校验的 `downloads\keycloak-26.8.4.zip`（174,090,487 B）重建并核对应用目录哈希；建议直接备份 app 目录 |
| 活动 H2 数据 | `F:\DsBit-Keycloak\data\keycloak\dsbit_auth.mv.db`、`dsbit_auth.trace.db` | 2,072,576 B + 135,394 B；**仅备份 `data\keycloak` 当前活动数据**；Realm/Client/Scope/Mapper/签名密钥/用户均在此 H2 内；历史 `pre-restore-*`、`failed-h2-keyword-*` 不是当前状态，保留原位/另行归档，不混入当前冷备份 |
| Secret 文件 | `F:\DsBit-Keycloak\secrets\local-secrets.env` | 386 B；**独立受限保留，不进入普通归档/普通 manifest**（见 §3） |
| 交付包脚本/文档/配置 | `C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\DsBit-Keycloak-Local`（Git `abae218...`） | 包含 `scripts\*`、`config\keycloak-local-reference.conf`、`docs\*`、`SHA256SUMS.txt`；F: 本身无 scripts/docs；需以固定提交快照（目录副本或 Git bundle）纳入冷备份，并校验 39/39 |
| 启动/运行元数据 | `F:\DsBit-Keycloak\run\bootstrap.done`（0 B） | 标记已 bootstrap；恢复后保留该文件可避免 start 脚本重新要求 bootstrap 凭据；**不备份 stale `run\keycloak.pid`**；不备份 `run` 辅助脚本/日志到普通归档（除非另行扫描/受限） |
| 启动参数/环境/Java 记录 | `scripts\start-keycloak.ps1`、`config\keycloak-local-reference.conf`、`evidence\version_and_download.json`、`configuration_summary.json`、`docs\operations.md` | 记录 `KC_DB=dev-file`、JDBC URL、host/port/hostname、health 参数、`JAVA_HOME`/Java 17.0.20.1、Keycloak 26.8.4、运行用户/ACL 摘要；无需备份整个 JDK，但需记录路径/版本；若要求整机可移植可另行归档 JDK（需授权） |
| 清单/校验文件 | 新批次 `SHA256SUMS.txt`/`backup_manifest.json` | 文件级 SHA256、大小、mtime、来源、批次 ID、生成时间、操作者、校验结果 |

### 1.2 可选/不应混入的内容

- 可选：`logs\keycloak.stdout.log`、`.stderr.log`、`.prev`（仅元数据/日志；可单独受限保存，非恢复必需）；`downloads\keycloak-26.8.4.zip`（可校验后作为安装包来源）；历史备份/`archive-*`/`failed-acceptance-*`/`pre-restore-*`（保留原位，不覆盖；可在单独历史归档中保留，不作为当前恢复点）。
- 不应混入当前冷备份：`run\keycloak.pid`（stale PID）、`run` 下辅助 `.py`/日志（可能含运行信息/凭据引用，未审计；如确需保留须单独审查/受限）、普通归档中的 Secret 明文、未验证的旧 acceptance zip。

### 1.3 完整性边界

- `dsbit_auth.mv.db` 是 Realm/Client/Scope/Mapper/用户/Realm 签名密钥的唯一存储载体；仅 H2 文件不构成完整可运行部署；
- 完整可运行恢复 = `app`（同版本）+ `data\keycloak`（活动 H2/trace）+ `secrets`（独立受限）+ 交付包脚本/配置 + `bootstrap.done` + 正确 Java/启动参数；
- `trace.db` 为诊断日志，不是 Realm 数据；备份保留以保持原样，但恢复时主文件是 `dsbit_auth.mv.db`；
- H2 一致性只能在 Keycloak 已优雅停止、无并发写入时保证；仅文件复制/旧 zip 不能证明可恢复。

## 2. 备份前必须满足的条件（冷备份停机与一致性）

1. **Owner 明确授权**：冷备份写入 `H:`、Secret 独立保留、必要的停止/检查操作均需另行授权；本工单未授权这些执行。
2. **确认当前实例状态**：执行前在授权窗口检查 F: 进程、8081 监听与文件锁（本轮禁止检查，当前 `NOT_VERIFIED`）；记录检查结果。
3. **优雅停止**：
   - 确认 PowerShell 7 `pwsh.exe` 可用（当前缺失，必须先修复/确认，SR-01）；
   - 执行 `stop-keycloak.ps1`，要求输出 `sent_ctrl_c_pid=...`、`closed_launcher_pid=...`，且**不得出现** `graceful_shutdown_incomplete_fallback_force=true` / `send_ctrl_c_failed`；
   - 若出现强制回退：中止冷备份，不得继续复制 H2；恢复实例/排查后重来；
   - 确认 `Get-KeycloakJavaProcesses` 为空、无 F: launcher、8081 无 F: 监听。
4. **文件一致性检查**：
   - 记录停止后 `dsbit_auth.mv.db` 的大小、mtime、SHA256；间隔（如 5–10 秒）复测 mtime/大小稳定；
   - 检查无 `.lock`/文件句柄占用（授权下）；确认无其他进程写入 `data\keycloak`；
   - 确认 H2 主文件存在且非 0 字节；若缺失/异常，停止并上报，不得启动或继续备份。
5. **备份时间晚于最后有效 H2 写入**：备份批次 `created_at` 必须晚于 `dsbit_auth.mv.db` 最后 mtime（当前 2026-12-25 13:48:29）；若源 mtime 在复制过程中变化则中止；记录时间戳与哈希。
6. **空间/路径**：确认 H: 可用空间（当前约 55.18 GB）足够容纳完整批次 + 校验副本；创建唯一时间戳批次目录，拒绝已存在路径。

## 3. Secret 安全保留方案（不暴露凭据）

- 当前事实：`secrets\local-secrets.env` 386 B，ACL 仅 `SYSTEM + PC-20260409SKMJ\Administrator:(F)`；本轮未读取内容；内容/可用性 `NOT_VERIFIED`。
- 保留原则：
  1. **不进入普通归档**：不得将 `local-secrets.env` 加入普通 ZIP/目录 manifest 的普通可读部分；不写入 Git/审核包/日志/报告；不打印任何键值。
  2. **独立受限位置**：在 `H:\backup\DsBit-Morrishk-Disaster-Recovery\` 下创建独立批次子目录（如 `keycloak-secrets-<timestamp>\`），**关闭继承**，仅授予 `NT AUTHORITY\SYSTEM:(OI)(CI)(F)` 与 `PC-20260409SKMJ\Administrator:(OI)(CI)(F)`；复制 `local-secrets.env` 保持字节一致，保留源文件 ACL/只读属性。
  3. **哈希校验不泄露**：可在内存中计算源/副本 SHA256 比对；哈希值只写入受限目录内的 `secrets_manifest.json`（该目录 ACL 受限），不写入普通 manifest/报告/控制台日志。
  4. **可选加密**：如需跨介质保存，使用 DPAPI（本机/域用户）或 AES-256-GCM 加密封装，密钥保存在独立受控位置（不与被加密文件同目录）；解密仅在授权恢复时进行；本轮不执行。
  5. **恢复策略**：若 `F:\...\secrets` 仍完整且 ACL 正常，优先保留原位不覆盖；仅当缺失/损坏且获 Owner 授权时从受限 Secret 备份恢复，恢复后立即验证 ACL；禁止自行重置 Secret/读取输出。
- 当前状态：仅方案设计；未复制、未读取、未输出 Secret。

## 4. Keycloak 版本、Java、配置与证书关联

| 关联项 | 记录/备份内容 |
|---|---|
| Keycloak 版本 | `26.8.4`；`version.txt` SHA256 `c4ef8d2c...`；交付包 `evidence/version_and_download.json` 记录发行包 SHA1/SHA256；app 目录 502 文件/190,781,099 B |
| Java | `JAVA_HOME=D:\Program Files (x86)\java\jdk-17.0.20.1+1`；Temurin 17.0.20.1+1；`java.exe` 存在；备份清单记录路径/版本/哈希；恢复时要求同一 Java 版本；如整机迁移需另行归档 JDK |
| 启动参数 | `start-dev --http-host=127.0.0.1 --http-port=8081 --hostname=http://127.0.0.1:8081 --health-enabled=true --http-management-health-enabled=false`；环境 `KC_DB=dev-file`、`KC_DB_URL=jdbc:h2:file:F:/DsBit-Keycloak/data/keycloak/dsbit_auth;NON_KEYWORDS=VALUE;DB_CLOSE_ON_EXIT=FALSE;WRITE_DELAY=0`、`KC_HTTP_HOST/PORT`、`KC_HOSTNAME`、`KC_HEALTH_ENABLED=true`、`KC_HTTP_MANAGEMENT_HEALTH_ENABLED=false`、`KC_LOG_CONSOLE_COLOR=false`；恢复需保持相同参数（且确认 8081 归属） |
| 配置 | 交付包 `config\keycloak-local-reference.conf` + `scripts\common.ps1`/`start-keycloak.ps1`；F: `app\...\conf\keycloak.conf`（1,151 B，hash `c0eafd9c...`，作为 app 一部分备份） |
| 证书/密钥 | 无外部 TLS 证书（HTTP loopback）；Realm 签名密钥/Client Secret 哈希等存于 H2 数据库；冷备份活动 H2 即保留；Client 明文 Secret 在 `local-secrets.env`（独立受限保留）；备份不额外生成/轮换密钥 |
| 交付包来源 | Git `abae2188601660bea2aa4eb02db6931755f76ee1`，`SHA256SUMS.txt` 39/39；冷备份包含固定提交快照（目录副本或 Git bundle）与哈希清单；执行前复核 HEAD/哈希 |

## 5. 目标目录、隔离与防覆盖

- 目标根：`H:\backup\DsBit-Morrishk-Disaster-Recovery\`（已批准 DR 目录；当前根 ACL 含 `Authenticated Users:(M)`，**不得直接把敏感冷备份放在根或继承根 ACL**）。
- 新批次命名建议：`keycloak-cold-backup-<YYYYMMDD-HHMMSS>\`（普通内容）+ `keycloak-secrets-<YYYYMMDD-HHMMSS>\`（独立受限 Secret）；批次 ID 写入 manifest。
- 创建前断言目标路径不存在；绝不覆盖/移动/删除既有 `batch_20270102_155500`、既有 `F:\...\backups\keycloak-backup-acceptance*`、历史 restore 目录。
- 目标子目录 ACL：关闭继承（`icacls <dir> /inheritance:r`），仅 `SYSTEM:(OI)(CI)(F)` 与 `Administrator:(OI)(CI)(F)`；普通冷备份目录也应限制（H2 认证数据属于敏感数据）；执行 ACL 变更需 Owner 授权。
- 源/目标隔离：复制只读源 → 暂存目录 → 校验 → 完成标记；不在源目录内写清单/临时文件；不把源挂载为可写目标；历史备份只读保留。
- 防覆盖：时间戳唯一 + 存在即拒绝；可写 `READONLY` 标记/批次完成标记；保留策略由 Owner 决定（不在本工单删除任何历史备份）。

## 6. 文件级 SHA256 清单与验证方法

### 6.1 清单内容

每个备份文件记录：`relative_path`、`size_bytes`、`mtime`、`sha256`、`source_path`、`component`（app/data/package/run-marker/config）；批次级记录：`batch_id`、`created_at`、`source_host`、`keycloak_version`、`java_version`、`package_git_head`、`h2_source_mtime/size/sha256`、`backup_after_last_h2_write=true/false`、`stop_graceful=true/false`、`operator`、`manifest_sha256`。

### 6.2 生成与校验步骤（设计）

1. 停止并确认无 F: Java/launcher/写入（§2）；
2. 复制前对源文件计算 SHA256/大小/mtime（`data\keycloak` 两个文件 + app + package + bootstrap.done；Secret 仅在受限区处理）；
3. 复制到新批次暂存目录（保留目录结构；长路径使用 `\\?\` 前缀）；复制后对副本计算 SHA256/大小，逐文件与源比对；源哈希再测一次确认复制期间源未变；
4. 生成普通 `backup_manifest.json` + `SHA256SUMS.txt`（不含 Secret 内容/哈希）；Secret 目录单独生成受限 `secrets_manifest.json`；
5. 独立复核：重新计算清单中所有文件哈希，验证与清单一致；校验总文件数/总字节；验证 app/版本/交付包 SHA256SUMS 39/39；
6. 记录 `backup_after_last_h2_write`（`created_at > h2_mtime` 且复制期间 mtime 未变）；记录 `stop_graceful=true`；
7. 不自动启动 F:；是否重启、是否做恢复演练、是否写入 DR 目录均需 Owner 另行授权。

### 6.3 验证源与副本一致

- 源/副本逐文件 SHA256 必须完全一致；源在复制前后哈希一致；若任一不一致，批次标记失败、隔离暂存目录、不得作为回滚点。
- 对 zip/tar 封装（如使用）：生成后记录归档 SHA256，并通过只读列举/解压到隔离临时目录验证内容哈希与清单一致（不得覆盖源/生产目录；需授权）。

## 7. 备份时间晚于最后有效 H2 写入的确认

- 当前事实：活动 H2 mtime 2026-12-25 13:48:29；旧 acceptance zip `created_at` 13:41:18，**早于**最后写入，不符合；
- 新冷备份要求：先优雅停止 → 记录并等待 H2 mtime 稳定 → 复制 → 记录批次 `created_at`；断言 `created_at > dsbit_auth.mv.db mtime` 且复制期间 mtime 未变；若实例在备份后被重新启动并产生新写入，该批次仅代表启动前状态，后续写入需重新备份（或明确回滚点）；
- 不修改 H2 mtime；不依赖旧 zip 的 manifest 时间作为当前备份时间。

## 8. 与现有 `backup-keycloak.ps1` 的关系

- 现有脚本只做 H2 数据快照（`data\keycloak` → `F:\...\backups\keycloak-backup-<label>.zip`），且依赖 stop 脚本、无源/副本哈希比对、无端口/H2 前置校验，不写 H:、不含 Secret/配置/脚本；**不满足本方案完整冷备份要求**；
- 本方案为另行授权的完整冷备份流程；是否复用/修改现有脚本由 Owner 决定；在修复 SR-01/SR-03 前不得用现有脚本作为唯一冷备份手段。

## 9. 本工单未执行/未授权事项

- 未创建任何 H:/F: 备份目录或文件；未写入 `H:\backup\DsBit-Morrishk-Disaster-Recovery\`；
- 未复制/读取/哈希 Secret 文件；未解压/验证旧 zip 内容（仅元数据/外层哈希已有记录）；
- 未启动/停止 Keycloak；未做当前端口/进程检查；
- 冷备份执行、Secret 复制、ACL 修改、恢复演练均需 Owner 另行明确授权。
