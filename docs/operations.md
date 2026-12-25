# Keycloak 本地开发环境运维手册

## 1. 路径与运行参数

| 项目 | 值 |
|---|---|
| 部署根目录 | `F:\DsBit-Keycloak` |
| Keycloak 安装目录 | `F:\DsBit-Keycloak\app\keycloak-26.8.4` |
| 认证数据库 | `F:\DsBit-Keycloak\data\keycloak\dsbit_auth.mv.db`（H2 `dev-file`） |
| 受保护 Secret 文件 | `F:\DsBit-Keycloak\secrets\local-secrets.env` |
| 标准输出日志 | `F:\DsBit-Keycloak\logs\keycloak.stdout.log` |
| 标准错误日志 | `F:\DsBit-Keycloak\logs\keycloak.stderr.log` |
| PID 记录 | `F:\DsBit-Keycloak\run\keycloak.pid` |
| 备份目录 | `F:\DsBit-Keycloak\backups` |
| 管理控制台 | `http://127.0.0.1:8081/admin/` |
| 健康检查 | `http://127.0.0.1:8081/health/ready`、`/health/live` |
| 监听地址 | `127.0.0.1:8081`（仅本机回环） |

交付仓库中的脚本统一位于 `DsBit-Keycloak-Local\scripts`。所有命令在 PowerShell 7 中执行。

## 2. 启动

```powershell
pwsh -NoProfile -ExecutionPolicy Bypass -File .\scripts\start-keycloak.ps1
```

行为：

1. 检查 `local-secrets.env` 存在且 ACL 未向 `Everyone`/`Users`/`Authenticated Users` 开放；
2. 若已有使用 `F:\DsBit-Keycloak\app\keycloak-26.8.4` 的 Java 进程则拒绝重复启动；
3. 仅在 `run\bootstrap.done` 不存在时从受保护文件加载初始管理员环境变量；
4. 设置 `KC_DB=dev-file`、独立 H2 JDBC URL（必须含 `NON_KEYWORDS=VALUE;WRITE_DELAY=0`）、`KC_HTTP_HOST=127.0.0.1`、`KC_HTTP_PORT=8081`、`KC_HOSTNAME=http://127.0.0.1:8081`；
5. 以 `kc.bat start-dev` 后台启动，等待 `master` Realm OIDC Discovery 返回 200（默认最长 180 秒）；
6. 输出 `Keycloak HTTP ready at http://127.0.0.1:8081` 与 Java PID。

启动脚本清理陈旧 PID 记录前，会读取 PID 对应进程的命令行并核验其包含本实例安装路径 `F:\DsBit-Keycloak\app\keycloak-26.8.4`；仅当确认属于本实例时才终止。若 PID 已被系统分配给其他进程或无法确认，脚本只输出 `stale_pid_not_terminated=<PID>`，不终止该进程，并移除失效的 PID 文件。

首次成功登录管理员后，已创建 `F:\DsBit-Keycloak\run\bootstrap.done`；测试与验收脚本已完成该步骤。初始 bootstrap 临时管理员已按部署说明替换为永久管理员 `dsbit_local_admin`，后续启动不再注入 bootstrap 环境变量。

## 3. 状态与健康检查

```powershell
pwsh -NoProfile -ExecutionPolicy Bypass -File .\scripts\status-keycloak.ps1
```

或手动检查：

```powershell
Invoke-WebRequest http://127.0.0.1:8081/health/ready -UseBasicParsing
Invoke-WebRequest http://127.0.0.1:8081/health/live -UseBasicParsing
Invoke-WebRequest http://127.0.0.1:8081/realms/dsbit-business-api/.well-known/openid-configuration -UseBasicParsing
Get-NetTCPConnection -LocalPort 8081 -State Listen
```

正常时健康端点返回 HTTP 200 且 JSON 包含 `"status": "UP"`；监听地址应为 `127.0.0.1:8081`。

## 4. 停止与重启

停止：

```powershell
pwsh -NoProfile -ExecutionPolicy Bypass -File .\scripts\stop-keycloak.ps1
```

停止脚本先向使用 `F:\DsBit-Keycloak\app\keycloak-26.8.4` 的 Java 进程所在隐藏控制台发送 Ctrl+C，触发 Keycloak 正常关闭（约 1–2 秒）并让 H2 完成落盘，随后关闭停留的启动器 `cmd.exe`；只有超过超时时间仍未退出时才回退为强制终止。脚本不会终止其他项目 Java 进程。

在关闭启动器或清理 PID 文件前，脚本会核验该 PID 当前进程的命令行是否包含本实例安装路径 `F:\DsBit-Keycloak\app\keycloak-26.8.4`。若 PID 已被复用或无法确认属于本实例，脚本只输出 `stale_pid_not_terminated=<PID>`，不终止该进程。

重启：

```powershell
pwsh -NoProfile -ExecutionPolicy Bypass -File .\scripts\stop-keycloak.ps1
pwsh -NoProfile -ExecutionPolicy Bypass -File .\scripts\start-keycloak.ps1
```

## 5. 备份

```powershell
pwsh -NoProfile -ExecutionPolicy Bypass -File .\scripts\backup-keycloak.ps1
```

- 脚本会先停止 Keycloak，确认无实例 Java 进程后再复制 `data\keycloak`，避免 H2 文件不一致；
- 备份输出到 `F:\DsBit-Keycloak\backups\keycloak-backup-<时间戳>.zip` 与同名 `.sha256`；
- 备份压缩包只包含认证数据库数据目录，不含 `secrets`；
- 默认备份后自动启动 Keycloak；如需保持停止，追加 `-LeaveStopped`；
- 备份目录已限制 ACL，不提交到 Git。

## 6. 恢复

```powershell
pwsh -NoProfile -ExecutionPolicy Bypass -File .\scripts\restore-keycloak.ps1 -Archive .\keycloak-backup-<时间戳>.zip
```

- 恢复前先比对 `.sha256` 校验值；
- 停止服务后解压到 `backups\restore-<时间戳>`；
- 当前 `data\keycloak` 会先移动为 `data\keycloak.pre-restore-<时间戳>` 保留，而不是删除；
- 恢复后自动启动并等待就绪；
- 若健康检查失败，可停止服务，将 `data\keycloak` 移走并把 `data\keycloak.pre-restore-<时间戳>` 改回 `data\keycloak` 后重试。

## 7. 日志与故障排查

查看日志（日志中不包含密码/Secret）：

```powershell
Get-Content F:\DsBit-Keycloak\logs\keycloak.stdout.log -Tail 100
Get-Content F:\DsBit-Keycloak\logs\keycloak.stderr.log -Tail 100
```

常见问题：

| 现象 | 排查 |
|---|---|
| 启动失败或端口占用 | `Get-NetTCPConnection -LocalPort 8081 -State Listen`；确认未被其他进程占用；不要终止无关进程，应改用新端口并同步修改契约记录 |
| `Secret file not found` 或 ACL 报错 | 确认 `F:\DsBit-Keycloak\secrets\local-secrets.env` 存在；`icacls` 仅允许当前用户和 `SYSTEM` |
| 健康检查失败（日志出现 Liquibase `42001-252`、`REPLACE(VALUE...)` 语法错误） | 确认 `KC_DB_URL` 含 `NON_KEYWORDS=VALUE`（H2 将未加该参数的 `VALUE` 视为保留字）。本次首次启动曾因此失败，失败现场已移存 `F:\DsBit-Keycloak\data\keycloak.failed-h2-keyword-20261225T1215`，未删除任何既有数据库 |
| 重启后刚轮换的 Client Secret 失效 | 确认 `KC_DB_URL` 含 `WRITE_DELAY=0`；并确认 `stop-keycloak.ps1` 输出了 `sent_ctrl_c_pid=` 或 Java 正常关闭日志。强制终止 H2 进程可能丢失尚未落盘的最近提交，不应绕过该脚本直接 `Stop-Process` Java 进程 |
| 健康检查失败（其他） | 查看日志尾部；首次启动冷启动可能需要 20–60 秒；H2 数据库被其他进程占用时需先停止旧实例 |
| 管理员登录失败 | 确认使用 Secret 文件中当前管理员凭据；检查 `run\bootstrap.done` 是否影响首次初始化逻辑；不要将密码写入命令历史或日志 |
| Token 请求 `invalid_client` | 检查 Client 是否启用、Secret 是否为轮换后的当前值、是否使用了正确的 Realm Token 端点 |
| `aud` 或 `scope` 不符 | 检查 `product.read`/`evidence.read` Client Scope 分配和 `dsbit-audience` Mapper；修改契约前须提交 Owner |
| 备份/恢复失败 | 检查备份 `.sha256`、磁盘空间、是否仍有 Keycloak Java 进程；恢复前保留的 `pre-restore` 目录可用于回滚 |

## 8. 变更与停止条件

出现以下任一情况应停止操作并提交 Owner，而不是自行处理：

- 需要开放公网/局域网、修改防火墙、端口映射或网络边界；
- 需要覆盖、删除或迁移其他数据库；
- 需要获取真实凭证、连接真实业务服务或生产/测试 Ds Bit API；
- 既定 OAuth2 Issuer/Audience/算法/TTL/JWKS 参数与 Keycloak 能力冲突；
- 发现 Secret 泄漏、异常外部连接或环境混用。

## 9. 本地开发限制

- 本部署使用 `start-dev` 与 H2 文件数据库、HTTP 回环地址，仅用于本地开发验证；
- 不适用于 staging 或 production；
- 不代表 Ds Bit Business API 已完成 OAuth2 集成；
- 未验证云端 WORM、多主机、真实断电等生产能力。