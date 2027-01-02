# F_INSTANCE_READ_ONLY_INVENTORY

- 工单：`WO-MORRISHK-DSBIT-P8-A1-RECOVERY-PRECHECK-01`
- 对象：`F:\DsBit-Keycloak`（Keycloak 26.8.4 原部署）
- 方式：只读目录/文件元数据、权限摘要、非敏感哈希；**未读取 H2 内容、Secret 内容、日志/辅助脚本内容；未做端口/进程/服务检查**
- 时间：2027-01-02（本轮只读核对）

## 1. 顶层目录

| 目录 | 文件数 | 子目录数 | 总字节 | 最后修改（目录） | 说明 |
|---|---:|---:|---:|---|---|
| `app` | 502 | 19 | 190,781,099 | 2026-12-25 12:07:57 | Keycloak 26.8.4 发行版（含 483 个 `.jar`） |
| `data` | 12 | 6 | 11,557,238 | 2026-12-25 13:41:50 | 活动 H2 + 4 组 pre-restore + 1 组 failed-h2-keyword |
| `secrets` | 1 | 0 | 386 | 2026-12-25 11:51:16 | `local-secrets.env`（内容未读） |
| `backups` | 8 | 4 | 4,845,023 | 2026-12-25 13:41:49 | acceptance 备份 + restore 副本（ACL 受限） |
| `logs` | 4 | 0 | 4,537 | 2026-12-25 13:41:50 | stdout/stderr + .prev（仅元数据） |
| `run` | 15 | 1 | 10,571 | 2026-12-25 13:41:50 | bootstrap.done、stale pid、辅助脚本/日志 |
| `downloads` | 89 | 1 | 349,968,005 | 2026-12-25 12:07:26 | Keycloak ZIP 174,090,487 B + 下载分片等 |
| `archive-r0-acceptance-20261225` | 8 | 4 | 4,801,127 | 2026-12-25 13:29:48 | 历史验收归档 |
| `archive-r1-attempt1-20261225` | 8 | 4 | 4,836,726 | 2026-12-25 13:34:53 | 历史验收归档 |
| `archive-r1-attempt2-20261225` | 8 | 4 | 4,880,071 | 2026-12-25 13:40:18 | 历史验收归档 |
| `failed-acceptance-archive-20261225` | 10 | 5 | 3,979,283 | 2026-12-25 12:55:49 | 历史失败归档 |
| `failed-acceptance-archive-20261225-run2` | 10 | 5 | 6,955,263 | 2026-12-25 13:01:07 | 历史失败归档 |
| `failed-acceptance-archive-20261225-run3` | 10 | 5 | 6,788,840 | 2026-12-25 13:04:47 | 历史失败归档 |
| `failed-acceptance-archive-20261225-run4` | 10 | 5 | 6,840,096 | 2026-12-25 13:07:48 | 历史失败归档 |
| `failed-acceptance-archive-20261225-run5` | 10 | 5 | 6,874,359 | 2026-12-25 13:11:02 | 历史失败归档 |

> `F:\DsBit-Keycloak\scripts` 与 `F:\DsBit-Keycloak\docs` **不存在**；原始运维脚本/文档仅位于交付包 `C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\DsBit-Keycloak-Local`（Git HEAD `abae218...`）。

## 2. 活动数据（`data\keycloak`）

| 文件 | 大小 | mtime |
|---|---:|---|
| `data\keycloak\dsbit_auth.mv.db` | 2,072,576 B | 2026-12-25 13:48:29 |
| `data\keycloak\dsbit_auth.trace.db` | 135,394 B | 2026-12-25 12:50:48 |

- 当前活动 H2 最后写入 mtime **13:48:29**，晚于现有 acceptance 备份创建时间 **13:41:18**。
- `data\` 下另有 4 组 `keycloak.pre-restore-20261225-131237/133250/133628/134149`（H2 大小 2,007,040 / 2,023,424 / 2,048,000 / 2,035,712 B）及 `keycloak.failed-h2-keyword-20261225T1215`（692,224 B），均为历史快照，**不是当前活动数据**；本轮未读取内容。

## 3. 备份现状（`backups`）

| 文件 | 大小 | mtime |
|---|---:|---|
| `backups\keycloak-backup-acceptance.zip` | 419,289 B | 2026-12-25 13:41:18 |
| `backups\keycloak-backup-acceptance.zip.sha256` | 98 B | 2026-12-25 13:41:19 |
| `backups\keycloak-backup-acceptance\backup_manifest.json` | 752 B | 2026-12-25 13:41:18 |
| `backups\keycloak-backup-acceptance\keycloak\dsbit_auth.mv.db` | 2,076,672 B | 2026-12-25 13:41:17 |
| `backups\keycloak-backup-acceptance\keycloak\dsbit_auth.trace.db` | 135,394 B | 2026-12-25 12:50:48 |
| `backups\restore-20261225-134149\backup_manifest.json` | 752 B | 2026-12-25 13:41:18 |
| `backups\restore-20261225-134149\keycloak\dsbit_auth.mv.db` | 2,076,672 B | 2026-12-25 13:41:16 |
| `backups\restore-20261225-134149\keycloak\dsbit_auth.trace.db` | 135,394 B | 2026-12-25 12:50:48 |

- 实测 SHA256：`5bb906cb8482496584ba8ff6945ca971d90a42838d576d00527a005f73a650ad`，与 `.sha256` 声明一致。
- manifest（历史记录）注明：Auth database backup only; secrets kept separately under `F:\DsBit-Keycloak\secrets` and not copied into archive；备份 H2 记录 2,076,672 B / sha256 `136d5784...`。
- **边界**：该 ZIP 仅包含 H2/trace + manifest，不含 secrets、app、交付包脚本/配置、`bootstrap.done`；且早于当前 H2 最后写入；**不能认定为完整冷备份或可恢复备份**。

## 4. Secrets（只读元数据/ACL，未读内容）

| 项 | 值 |
|---|---|
| 路径 | `F:\DsBit-Keycloak\secrets\local-secrets.env` |
| 大小 | 386 B |
| mtime | 2026-12-25 13:40:32 |
| SHA256 | 未计算（敏感文件，避免读取内容） |
| 目录 ACL | `NT AUTHORITY\SYSTEM:(OI)(CI)(F)`；`PC-20260409SKMJ\Administrator:(OI)(CI)(F)`（无继承宽主体） |
| 文件 ACL | `NT AUTHORITY\SYSTEM:(F)`；`PC-20260409SKMJ\Administrator:(F)` |
| 内容/可用性 | `NOT_VERIFIED`（本轮禁止读取） |

## 5. App / 配置 / 依赖

| 项 | 元数据/结论 |
|---|---|
| Keycloak 版本 | `app\keycloak-26.8.4\version.txt` 26 B，SHA256 `c4ef8d2c660040882a5bceae46b482f742d98e486c33b4f1e82cc12a0ec04eab`；历史证据内容 `Keycloak - Version 26.8.4` |
| Keycloak 安装 | 502 文件 / 190,781,099 B；483 `.jar`；`bin\kc.bat` 等 3 个 `.bat` 存在 |
| `conf\keycloak.conf` | 1,151 B，mtime 2026-12-21 07:53:02，SHA256 `c0eafd9c9206908250f587940a4cce870251c53a56590a8263dc40068510e0d3`（内容未在本轮读取；交付脚本通过环境变量/参数设置运行参数） |
| Java | `JAVA_HOME=D:\Program Files (x86)\java\jdk-17.0.20.1+1`；`java.exe` 存在（50,296 B，mtime 2026-08-19 05:56:57）；交付 `evidence\version_and_download.json` 记录 Temurin 17.0.20.1+1，与 Keycloak 26.8.4 支持版本一致 |
| PowerShell 7 | `pwsh.exe` 不在 PATH；`C:\Program Files\PowerShell\7`、`7-preview`、`C:\Program Files (x86)\PowerShell\7`、WindowsApps 均未发现；仅见 `C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe` |
| 磁盘 | F: 可用约 154.82 GB；H: 可用约 55.18 GB |
| 交付包 | Git HEAD `abae218...`（干净）；`SHA256SUMS` 39/39 实测一致；历史提交 `6721ff7...` + `abae218...` |

## 6. 日志与运行目录（仅元数据，未读内容）

- `logs`：`keycloak.stdout.log` 2,150 B（2026-12-25 13:42:30）、`keycloak.stdout.log.prev` 2,387 B（13:41:48）、`keycloak.stderr.log` 0 B（13:41:50）、`keycloak.stderr.log.prev` 0 B（13:41:19）。
- `run`：`bootstrap.done` 0 B（2026-12-25 12:34:21）；`keycloak.pid` 8 B（2026-12-25 13:41:50，历史 stale PID 文件）；`acceptance-run*.log` 4 个（各 290 B）；辅助脚本 `check_token.py`、`create_permanent_admin.py`、`inspect_admin.py`、`persist_test.py`、`sync_secret.py`（仅元数据，未读内容）。
- 历史 PID/端口：交付验收记录显示 2026-12-25 运行过 8081；D3 终态记录 2027-01-02 18:21 三服务停止（Owner 确认关闭 TRAE）；**本轮未做当前端口/进程/服务检查，当前状态 `NOT_VERIFIED`**。

## 7. 权限摘要（`icacls` 只读输出）

| 路径 | 权限摘要 | 评价 |
|---|---|---|
| `F:\DsBit-Keycloak`（根） | `BUILTIN\Administrators:(I)(F)`、`SYSTEM:(I)(F)`、`Authenticated Users:(I)(M)`、`BUILTIN\Users:(I)(RX)` | 继承自父级；宽主体可修改 |
| `data`、`data\keycloak`、`app\keycloak-26.8.4`、`logs`、`run` | 同上（`Authenticated Users:(I)(M)`、`BUILTIN\Users:(I)(RX)`） | 数据/应用/日志/运行目录权限偏宽 |
| `secrets`、`secrets\local-secrets.env` | 仅 `NT AUTHORITY\SYSTEM:(F)` 与 `PC-20260409SKMJ\Administrator:(F)`（无继承） | 符合最小权限 |
| `backups` | `NT AUTHORITY\SYSTEM:(OI)(CI)(F)` 与 `PC-20260409SKMJ\Administrator:(OI)(CI)(F)` | 符合最小权限 |
| `H:\backup\DsBit-Morrishk-Disaster-Recovery`（已批准 DR 根） | 含 `Authenticated Users:(I)(M)`、`BUILTIN\Users:(I)(RX)`；已有 `batch_20270102_155500` 等目录 | 根权限宽；新冷备份必须建受限子目录 |

## 8. 与原始交付包匹配情况

- `common.ps1` 固定 `F:\DsBit-Keycloak`、`26.8.4`、`data\keycloak`、`secrets\local-secrets.env`、`127.0.0.1:8081` → 与 F: 实际目录/版本/端口一致。
- `configure-keycloak.py` 默认 Secret 路径 F:、Realm `dsbit-business-api`、Client `dsbit-local-synthetic-client`、Scope/Mapper 与 `evidence\configuration_summary.json` 一致。
- F: 无 `scripts`/`docs`，原运维脚本位于 Doubao 交付包；执行 A1 前需确保交付包固定提交可用并再次校验。

## 9. 未验证项（本轮）

- 当前 F: 进程/8081 监听/服务状态（禁止检查）→ `NOT_VERIFIED`；
- H2 内容、Realm/Client/Scope/Mapper/密钥实际完整性（禁止读 H2）→ `NOT_VERIFIED`（历史记录声称存在；仅文件元数据确认）；
- Secret 内容与可用性（禁止读取）→ `NOT_VERIFIED`；
- 当前 F: 可启动性/恢复能力 → `NOT_VERIFIED`；
- F: `logs`/`run` 辅助脚本内容 → 未读取（仅元数据）。
