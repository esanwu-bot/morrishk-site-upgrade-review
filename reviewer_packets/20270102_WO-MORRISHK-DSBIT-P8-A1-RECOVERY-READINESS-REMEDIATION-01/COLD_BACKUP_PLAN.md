# COLD BACKUP PLAN — F: Keycloak 26.8.4 Complete Cold Backup

- 工单：`WO-MORRISHK-DSBIT-P8-A1-RECOVERY-READINESS-REMEDIATION-01`
- 目标实例：`F:\DsBit-Keycloak`（Keycloak 26.8.4，Realm `dsbit-business-api`，Issuer `http://127.0.0.1:8081/realms/dsbit-business-api`）
- 备份目标根：`H:\backup\DsBit-Morrishk-Disaster-Recovery\`（本工单禁止写入；方案仅设计）
- 对应脚本：`scripts/backup-keycloak.ps1`（修订版，隔离测试 30/30 中相关项通过）
- 状态：方案完成；真实冷备份写入 `NOT_GRANTED`；真实恢复能力 `NOT_VERIFIED`。

## 1. 必须备份的目录和文件

| 组件 | 源路径 | 备份内相对路径 | 说明 |
|---|---|---|---|
| Keycloak 发行版 | `F:\DsBit-Keycloak\app\keycloak-26.8.4` | `app\keycloak-26.8.4\` | 含 `bin`、`conf`、`lib`、`version.txt` 等；记录版本 26.8.4 |
| 活动 H2 数据 | `F:\DsBit-Keycloak\data\keycloak\dsbit_auth.mv.db` 及同目录活动文件 | `data\keycloak\` | Realm/Client/Scope/Mapper/密钥等运行数据载体；不解析内容 |
| 原始交付包快照 | `C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\DsBit-Keycloak-Local`（排除 `.git`） | `delivery_package\` | 含脚本、文档、配置摘要、KC 验收证据、`SHA256SUMS.txt`；记录 Git HEAD |
| Bootstrap 完成标记 | `F:\DsBit-Keycloak\run\bootstrap.done` | `run\bootstrap.done` | 影响启动时是否读取 bootstrap 凭据 |
| 运行元数据 | 脚本生成 | `metadata\backup-info.json` | 版本、H2 大小/mtime/SHA256、启动参数、Java 路径、交付包 HEAD、停止输出 |
| 日志（可选） | `F:\DsBit-Keycloak\logs\` | `logs\` | 仅 `-IncludeLogs` 时复制，不作为恢复必需 |
| Secret（独立） | `F:\DsBit-Keycloak\secrets\local-secrets.env` | 独立目录 `keycloak-secrets-<label>\local-secrets.env` | 不进入普通批次；仅在明确授权 `-IncludeSecrets` 时复制 |

明确不进入普通批次：`F:\DsBit-Keycloak\backups\` 历史备份、`data\keycloak.pre-restore-*` 历史快照、`.git`、Secret 明文、任何临时文件。

## 2. 完整性边界

- **H2 数据库**：`data\keycloak` 下活动文件（含 `dsbit_auth.mv.db` 及同目录活动文件）是 Realm/Client/Scope/Mapper/Realm 密钥等数据的唯一文件级载体；本方案不做 Realm JSON 导出，不解析 H2 内容，只做文件级冷备份与 SHA256。
- **配置**：Keycloak 运行配置由 `conf/keycloak.conf`、环境变量与启动参数共同决定；`conf` 随 app 备份；`metadata/backup-info.json` 记录 `start-dev`、`--http-host=127.0.0.1`、`--http-port=8081`、`--hostname=http://127.0.0.1:8081`、`dev-file` 数据源 URL 与 Java 路径。
- **Realm/Client 数据**：位于 H2 活动文件内；不单独导出。因此 H2 文件一致性边界等同于 Realm 数据一致性边界。
- **版本/Java 依赖**：记录 Keycloak 26.8.4、`version.txt`、Java 可执行路径与 `JAVA_HOME`；app 目录完整复制，不依赖重新下载发行版。
- **证书/密钥**：Realm 签名/加密密钥位于 H2 数据内，随 H2 冷备份；不单独读取或输出私钥。
- **Secret**：`secrets\local-secrets.env` 独立处理；不进入普通 manifest/SHA256SUMS；内容不打印、不解析。

## 3. 备份前必须满足的条件

1. Owner 明确授权真实冷备份写入 H:；本工单不执行。
2. 目标 ACL 已按 `ACL_MINIMUM_PRIVILEGE_PLAN.md` 收口，或 Owner 明确授权备份脚本 `-HardenDestinationAcl` 对新批次/Secret 目录设置 `SYSTEM + Administrators` 受限 ACL。
3. F: 实例已通过修订版 `stop-keycloak.ps1` 优雅停止：无强制回退、退出码 0、无匹配实例进程。
4. H2 文件未被其他进程独占锁定；稳定性等待期间大小、mtime、SHA256 不变。
5. 当前时间晚于 H2 最后写入时间（脚本记录 `backup_after_last_h2_write=true`；不满足则中止）。
6. 原始交付包 `SHA256SUMS.txt` 校验通过；`.git` 存在且 HEAD 等于 `abae2188601660bea2aa4eb02db6931755f76ee1`（生产默认校验；测试环境才允许跳过）。
7. `run\bootstrap.done` 存在；Secret 文件存在且 ACL 检查通过（若包含 Secret 备份）。
8. 备份目标批次目录与 Secret 目录均不存在，拒绝覆盖。

## 4. Secret 安全保留

- 默认 `-IncludeSecrets` 未指定时不复制 Secret，并在输出标记 `secrets_backup=NOT_REQUESTED`；此时不能称为完整冷备份。
- 显式授权后，Secret 复制到独立目录 `H:\backup\DsBit-Morrishk-Disaster-Recovery\keycloak-secrets-<label>\`，文件名为 `local-secrets.env`，并生成独立 `secrets_manifest.json`（仅路径、大小、mtime、SHA256、说明）。
- Secret 目录必须禁用继承并仅授予 `SYSTEM`（`*S-1-5-18`）与 `Administrators`（`*S-1-5-32-544`）完全控制；不得放入普通 `keycloak-cold-backup-<label>`，不得进入普通 `backup_manifest.json`/`SHA256SUMS.txt`，不得打印内容。
- 本轮仅在合成沙箱用合成 Secret 测试独立复制与隔离，未读取或复制真实 Secret。

## 5. 原始目录与备份隔离、防覆盖

- 批次目录命名：`H:\backup\DsBit-Morrishk-Disaster-Recovery\keycloak-cold-backup-<label>`，默认 label 为时间戳 `yyyyMMdd-HHmmss`，也可由 Owner 指定安全标签；若目录已存在立即中止，不覆盖、不删除。
- Secret 目录独立命名 `keycloak-secrets-<label>`；若存在立即中止。
- 源目录只读复制；脚本不删除、不改名、不修改 F: 源文件（恢复时才会移动现有 data 并保留 pre-restore）。
- 历史批次与 `keycloak-backup-acceptance.zip` 保持原样，不覆盖、不合并；新备份为独立目录。
- 目标根 `H:\backup\DsBit-Morrishk-Disaster-Recovery\` 下仅新增批次目录；不修改既有备份。

## 6. 文件级 SHA256 与一致性验证

1. 每个源文件复制前计算 SHA256；复制后计算副本 SHA256；再计算源文件 SHA256，三者一致才通过。
2. 全部文件复制后再次校验所有源文件哈希未变化（防止备份期间并发写入）。
3. 生成 `backup_manifest.json`：包含批次 ID、时间、源根、版本、H2 大小/mtime/SHA256、`backup_after_last_h2_write=true`、`instance_was_running`、`stop_graceful=true`、交付包 HEAD、文件列表（相对路径、组件、大小、mtime、SHA256）。
4. 生成 `SHA256SUMS.txt`：覆盖批次内除自身外的全部文件（含 manifest）；生成后逐行重新校验全部哈希。
5. 备份完成输出：`backup_batch_dir`、`backup_manifest_sha256`、`backup_file_count`、`backup_after_last_h2_write=true`、`stop_graceful=true`、`secrets_backup`、`backup_verified=true`。

## 7. 备份时间晚于最后 H2 写入

- 停止后记录 H2 `LastWriteTime` 与 SHA256；等待稳定性窗口（默认 2 秒，测试可缩短）后复核不变。
- 比较当前时间与 H2 mtime：若当前时间不晚于 H2 mtime，中止备份。
- manifest 记录 `h2_mtime`、`h2_sha256`、`backup_after_last_h2_write=true`；隔离测试 T8 已验证。

## 8. 现有 `keycloak-backup-acceptance.zip` 的定位

- 该 ZIP 为历史验收材料：大小 419,289 字节，SHA256 `5bb906cb8482496584ba8ff6945ca971d90a42838d576d00527a005f73a650ad`，归档仅含 H2/trace/manifest，不含 Secret、app、交付包、bootstrap 标记、运行元数据，且早于当前 H2 最后写入。
- 结论：不得认定为完整冷备份或可恢复备份；仅作为历史验收证据保留。A1 恢复准备应使用修订版脚本生成新的完整冷备份批次。

## 9. 本工单未执行事项

- 未写入 H:，未创建真实批次或真实 Secret 备份；未读取真实 H2/Secret；未修改真实 ACL；未执行真实备份脚本。真实冷备份需 Owner 另行授权。
