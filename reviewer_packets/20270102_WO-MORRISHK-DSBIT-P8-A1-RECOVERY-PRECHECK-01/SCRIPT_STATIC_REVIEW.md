# SCRIPT STATIC REVIEW — 原始交付包脚本静态审查

- 交付包：`C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\DsBit-Keycloak-Local`
- Git HEAD：`abae2188601660bea2aa4eb02db6931755f76ee1`（干净）
- 历史：`6721ff73a2f15245b92777e4eb4b36766c216673`（原始交付）→ `abae218...`（KCF-01～KCF-04 整改）
- `SHA256SUMS.txt`：39/39 实测一致
- 审查方式：仅静态读取与哈希/元数据核对；**未执行任何脚本（含 dry-run）**

## 1. 脚本审查总表

| 脚本 | SHA256 | 结论 | 是否适合后续恢复使用 |
|---|---|---|---|
| `scripts\common.ps1` | `ed8eecfe5661cb86dd075f7062d11021be78fb756ade5005f7649afc6e940ca9` | `PASS_WITH_DISCLOSURE` | 可作为公共库使用；需注意 ACL 检查正则与日志路径不一致等披露 |
| `scripts\start-keycloak.ps1` | `f0b2d9015a86fc35f240ceba9f3fc1b71e09011f82027de96996223a1c8ca7f1` | `PASS_WITH_DISCLOSURE` | 仅在完成 8081 占用、H2 存在性、基线 Realm/Issuer 前置校验后使用 |
| `scripts\stop-keycloak.ps1` | `9aab8f21852a2a1c2a7d0a16b7557990556e57e031215d28b72947e844d88d51` | **`BLOCKED`** | 当前环境缺 `pwsh.exe`，优雅关闭不可用、将回退强制终止；修复/确认前不用于恢复 |
| `scripts\status-keycloak.ps1` | `7f2ace8fbcdf6ab3f89a1da17b43016609a6d197aa1bdec397c9be4da659950c` | `PASS_WITH_DISCLOSURE` | 可作只读运行状态辅助；不验证基线 Realm/Issuer |
| `scripts\configure-keycloak.py` | `9cd4ca888b71c7ec600779f13b8287adccf56359c675f622f70a1ab768e00e61` | `PASS_WITH_DISCLOSURE`（变更型，A1 不应运行） | 仅可在另行授权且确需重建配置时使用；非只读、非事务 |
| `scripts\backup-keycloak.ps1` | `40f88f1cf81d8e9e41df8dfbf3ec290c946d2cfa3e683fa79d8a35a4e594b82e` | **`BLOCKED`**（作为完整冷备份） | 仅可作为 H2 补充快照；不满足完整冷备份/可恢复备份要求 |
| `scripts\restore-keycloak.ps1` | `914e4ed7ddf5789345ba00062705e206332bad1b38761fd7f99886c360f3a041` | `PASS_WITH_DISCLOSURE` | 仅数据级恢复；不能单独作为完整回滚路径；当前恢复能力 `NOT_VERIFIED` |

> 说明：`scripts\acceptance-test.py`、`browser-admin-check.py/.mjs` 属于验收辅助脚本，非本工单重点恢复脚本，仅核对哈希/存在性，未逐行审计。

---

## 2. `scripts\common.ps1`

- **路径/SHA256**：`...\scripts\common.ps1`；`ed8eecfe...940ca9`。
- **关键操作摘要**：
  - 固定 `$KeycloakRoot='F:\DsBit-Keycloak'`、`$KeycloakVersion='26.8.4'`、`$KeycloakHome=...\app\keycloak-26.8.4`、`$KeycloakData=...\data\keycloak`、`$KeycloakLog=...\logs\keycloak.log`、`$KeycloakPid=...\run\keycloak.pid`、`$KeycloakSecretFile=...\secrets\local-secrets.env`、`Host=127.0.0.1`、`Port=8081`、`ManagementPort=9001`、`BaseUrl=http://127.0.0.1:8081`。
  - `Get-KeycloakSecretMap`：读取 Secret 文件为键值映射（不打印）。
  - `Get-KeycloakJavaProcesses`：筛选 `java.exe` 且 `CommandLine` 包含固定 Keycloak home。
  - `Get-KeycloakInstanceProcess`：按 PID 查询 `Win32_Process`，规范化斜杠/大小写后要求命令行包含 Keycloak home，用于 PID 复用防护。
  - `Test-KeycloakHttpReady` / `Wait-KeycloakHttpReady`：HTTP GET `master` Discovery，200 即视为 ready，默认等待 180 秒。
  - `Assert-KeycloakSecretAcl`：`icacls` 输出匹配 `Everyone|BUILTIN\Users|Authenticated Users` 则抛错。
- **破坏性操作及影响**：无直接写操作；仅读取 Secret 映射/进程/HTTP。
- **依赖与前置条件**：PowerShell（`Get-CimInstance`、`Invoke-WebRequest`、`icacls`）；Secret 文件存在；Java 进程命令行可读取。
- **失败模式**：
  - `Get-KeycloakJavaProcesses` 仅按命令行包含 home 匹配；若命令行不可读/被截断可能漏检。
  - `Test-KeycloakHttpReady` 仅探测 master Discovery 且只判断 200，若 8081 被其他 Keycloak（如 E:）占用会误报 ready。
  - ACL 正则依赖英文主体名；本地化系统输出可能造成误判。
  - `$KeycloakLog` 指向 `logs\keycloak.log`，而 start 脚本实际使用 `logs\keycloak.stdout.log`/`stderr.log`，该变量未被使用，存在维护混淆。
- **与 F: 匹配**：根目录/版本/H2/Secret/PID/端口均与 F: 部署和交付文档一致。
- **结论**：`PASS_WITH_DISCLOSURE`（公共库本身非破坏；上述披露需在运行手册中注意）。

---

## 3. `scripts\start-keycloak.ps1`

- **路径/SHA256**：`...\scripts\start-keycloak.ps1`；`f0b2d901...8ca7f1`。
- **关键操作摘要**：
  1. 加载 `common.ps1`；调用 `Assert-KeycloakSecretAcl`；
  2. 若发现使用 F: home 的 Java 进程则拒绝重复启动；
  3. 检查 `app\keycloak-26.8.4\bin\kc.bat` 存在；
  4. 创建 `data`、`logs`、`run` 父目录（`New-Item -Force`）；
  5. 仅当 `run\bootstrap.done` 不存在时读取 Secret 映射，要求 `KC_BOOTSTRAP_ADMIN_USERNAME`/`KC_BOOTSTRAP_ADMIN_PASSWORD`，注入环境变量，可选 `DSBIT_TEST_CLIENT_ID`；
  6. 设置 `KC_DB=dev-file`、`KC_DB_URL=jdbc:h2:file:F:/DsBit-Keycloak/data/keycloak/dsbit_auth;NON_KEYWORDS=VALUE;DB_CLOSE_ON_EXIT=FALSE;WRITE_DELAY=0`、`KC_HTTP_HOST=127.0.0.1`、`KC_HTTP_PORT=8081`、`KC_HOSTNAME=http://127.0.0.1:8081`、`KC_HEALTH_ENABLED=true`、`KC_HTTP_MANAGEMENT_HEALTH_ENABLED=false`、`KC_LOG_CONSOLE_COLOR=false`；
  7. 启动参数：`start-dev --http-host=127.0.0.1 --http-port=8081 --hostname=http://127.0.0.1:8081 --health-enabled=true --http-management-health-enabled=false`；
  8. 若存在旧 `run\keycloak.pid`：读取 PID，经 `Get-KeycloakInstanceProcess` 核验命令行包含 home 才 `Stop-Process -Force`，否则输出 `stale_pid_not_terminated`；随后移除 PID 文件；
  9. 轮转日志：`Move-Item stdout/stderr -> .prev -Force`（覆盖旧 `.prev`）；
  10. `Start-Process $env:ComSpec /c $kc $argsLine -WindowStyle Hidden -RedirectStandardOutput/Error`，把 launcher PID 写入 `run\keycloak.pid`；
  11. `Wait-KeycloakHttpReady` 等待 master Discovery 200；输出 ready、健康端点、java PID、launcher PID。
- **破坏性操作及影响**：
  - 启动 Keycloak，会对 `F:\DsBit-Keycloak\data\keycloak` 进行正常读写；Keycloak 启动可能自动执行内嵌 Liquibase/Schema 迁移（非脚本显式 init，但属于启动副作用）；
  - 覆盖 `logs\*.prev`（日志轮转）；
  - 覆盖 `run\keycloak.pid`；
  - 在验证命令行归属后强制终止旧 launcher PID（仅命令行包含 F: home 时）；
  - 创建缺失的 `data`/`logs`/`run` 目录。
- **H2 初始化/覆盖/删除/迁移检查**：
  - 脚本无显式 H2 删除、初始化、复制覆盖或迁移命令；
  - 但 `start-dev` + `dev-file` 在 H2 文件缺失时会新建/初始化空库；脚本**不检查** `data\keycloak\dsbit_auth.mv.db` 是否存在/非空；版本不一致时 Keycloak 自身可能执行 Schema 迁移；
  - 没有 `--import-realm`、无 Realm JSON 导入，不会主动覆盖 Realm/Client/Scope/Mapper；配置变更由 `configure-keycloak.py` 独立执行。
- **依赖与前置条件**：
  - `pwsh`（文档要求 PowerShell 7，但 start 脚本本身未调用 `pwsh.exe`；可在 PowerShell 5/7 运行，使用 `Start-Process`、`Invoke-WebRequest`）；
  - `kc.bat` 依赖 `JAVA_HOME`/PATH 中的 Java（当前 `JAVA_HOME=D:\Program Files (x86)\java\jdk-17.0.20.1+1`，`java.exe` 存在，版本 17.0.20.1，与 Keycloak 26.8.4 要求匹配）；
  - Secret 文件 ACL 合规；`run\bootstrap.done` 存在时无需 bootstrap 凭据；
  - 端口 8081 必须空闲/由 F: 自己持有（脚本未检查）；`data\keycloak` 应存在且为预期数据（脚本未检查）。
- **失败模式**：
  - 8081 被 E: 实例或其他 Keycloak 占用：F: 子进程绑定失败退出，但 `Wait-KeycloakHttpReady` 可能命中其他实例 master Discovery 200，**误报 ready**；
  - H2 缺失/损坏/权限不足：可能新建空库或启动失败；
  - `bootstrap.done` 缺失且 Secret 缺键：启动前抛错；
  - Java 不在 PATH/JAVA_HOME 错误：`kc.bat` 失败；
  - 启动超时：抛出日志尾部（可能含环境信息，但脚本未打印 Secret）；
  - 父进程环境残留其他 `KC_*` 变量未被显式清理（如 `KC_BOOTSTRAP_ADMIN_*` 在 bootstrap.done 存在时不会清除）；可能影响运行参数；
  - 启动只验证 master Discovery，不验证 `dsbit-business-api` Realm/Issuer。
- **与 F: 匹配**：路径/版本/端口/H2 URL/健康参数与 F: 部署一致；F: `bootstrap.done` 存在；F: 无 `scripts` 目录（脚本需从交付包运行）。
- **结论**：`PASS_WITH_DISCLOSURE`（脚本本身可启动实例，但必须由运行前检查/运行后校验补齐端口占用、H2 存在、基线 Realm/Issuer 检查）。

---

## 4. `scripts\stop-keycloak.ps1`

- **路径/SHA256**：`...\scripts\stop-keycloak.ps1`；`9aab8f21...d88d51`。
- **关键操作摘要**：
  - 定义 C# helper：`AttachConsole(pid)`、`SetConsoleCtrlHandler(NULL,true)`、`GenerateConsoleCtrlEvent(0,0)` 发送 Ctrl+C；
  - `Send-GracefulCtrlC`：将 helper 写入 `%TEMP%\kc-send-ctrlc-<PID>-<TargetPid>.ps1`，调用 **`pwsh.exe -NoProfile -ExecutionPolicy Bypass -File`** 执行，`finally` 删除临时脚本；
  - 查找 F: home 的 Java 进程；读取 `run\keycloak.pid` 的 launcher PID；
  - 若无 Java 进程：输出 `Keycloak is not running.`；若 launcher PID 经 `Get-KeycloakInstanceProcess` 验证归属则强制停止，否则输出 `stale_pid_not_terminated`；移除 PID 文件后退出；
  - 若有 Java 进程：逐个发送 Ctrl+C，等待最多 `TimeoutSeconds`（默认 60s）；
  - 若仍有 Java 进程：输出 `graceful_shutdown_incomplete_fallback_force=true`，强制停止剩余 Java 及验证归属的 launcher，等待 15s；若仍存活 exit 1；
  - 关闭 launcher（仅当命令行归属验证通过），移除 PID 文件，输出 `Keycloak stopped.`。
- **破坏性操作及影响**：
  - 停止 Keycloak；优雅路径触发 JVM/Quarkus shutdown hook 与 H2 flush；强制回退路径直接 `Stop-Process -Force`，可能丢失最近提交/导致 H2 恢复风险；
  - 写/删 `%TEMP%` helper 文件；
  - 删除 `run\keycloak.pid`；
  - 强制终止验证归属的 launcher 进程。
- **PID 归属验证/误杀保护/优雅关闭**：
  - Java 进程通过命令行包含固定 home 过滤；
  - launcher PID 通过 `Get-KeycloakInstanceProcess` 校验命令行包含 home；无法确认只输出 stale 不杀，KCF-03 历史测试通过（dummy cmd.exe 未被终止）；
  - 优雅关闭设计合理（Ctrl+C 到目标控制台，超时再回退）；
  - **关键缺陷/环境前置**：脚本硬编码调用 `pwsh.exe`。本轮只读环境检查：PATH 未找到 `pwsh.exe`，`C:\Program Files\PowerShell\7` 等常见路径不存在，仅见 Windows PowerShell 5.1。因此当前环境下 `Send-GracefulCtrlC` 将失败（被 catch 记录 `send_ctrl_c_failed_pid=...`），`gracefulSent` 为 false，随后进入强制终止回退。原交付验收记录（KC-14 stdout 含 `sent_ctrl_c_pid=...`）说明 2026-12-25 当时 `pwsh.exe` 可用，但当前环境不具备，属于**当前 P0 阻塞项**。
- **依赖与前置条件**：PowerShell 7 `pwsh.exe` 可用（优雅关闭必需）；Java 进程命令行可读取；launcher PID 文件可读。
- **失败模式**：
  - `pwsh.exe` 缺失 → 优雅关闭失败 → 强制终止 → H2 数据一致性风险；
  - helper 写入 `%TEMP%` 失败/权限限制 → 优雅关闭失败；
  - 强制终止后 Java 仍存活 → exit 1；但调用方（backup/restore）未检查 `$LASTEXITCODE`/fallback 标志；
  - 进程命令行不可读 → 漏检 Java 或误判 PID；
  - 多个 Java 实例匹配同一 home 时全部被发送 Ctrl+C/强制终止。
- **与 F: 匹配**：路径/端口/PID 文件与 F: 一致；F: `run\keycloak.pid` 存在（历史文件）。
- **结论**：**`BLOCKED`**（脚本逻辑本身通过静态审查，但当前运行环境缺少 `pwsh.exe`，优雅关闭路径不可用，不得在未修复/确认前用于 A1 恢复的停止/备份/回滚）。

---

## 5. `scripts\status-keycloak.ps1`

- **路径/SHA256**：`...\scripts\status-keycloak.ps1`；`7f2ace8f...9950c`。
- **关键操作摘要**：列出 F: home 的 Java 进程及命令行；检查 8081 监听及归属；检查 F: Java 进程持有的其他监听（管理端口）；HTTP GET `/health/ready` 与 `/realms/master/.well-known/openid-configuration` 并输出状态。
- **破坏性操作及影响**：纯只读（进程/端口/HTTP GET）；无写入。
- **依赖与前置条件**：PowerShell、`Get-NetTCPConnection`、HTTP 端点；需 Keycloak 运行才有健康/Discovery 结果。
- **失败模式**：仅验证 master Discovery/健康，不验证基线 Realm `dsbit-business-api`、issuer、JWKS、Client/Scope；若端口被其他服务占用可能显示 200 但非 F: 实例；`Get-NetTCPConnection` 可能需要权限/模块。
- **与 F: 匹配**：路径/端口一致。
- **结论**：`PASS_WITH_DISCLOSURE`（可作状态辅助，不可单独作为恢复验收依据）。

---

## 6. `scripts\configure-keycloak.py`

- **路径/SHA256**：`...\scripts\configure-keycloak.py`；`9cd4ca88...e00e61`。
- **关键操作摘要**：
  - 参数：`--base-url`（默认 `http://127.0.0.1:8081`）、`--secret-file`（默认 `F:\DsBit-Keycloak\secrets\local-secrets.env`）、`--summary-out`（默认交付包 `evidence\configuration_summary.json`）；
  - 读取 Secret 文件（`KC_BOOTSTRAP_ADMIN_USERNAME/PASSWORD`、`TEST_CLIENT_ID/SECRET`；只在内存中使用，未打印）；
  - 以 `admin-cli` password grant 获取 master admin token；
  - Realm：`GET /admin/realms/dsbit-business-api`；404 则 POST 创建；200 则 PUT 更新 `realm_body`（`enabled`、`sslRequired=none`、`registrationAllowed=false`、`accessTokenLifespan=270`、`bruteForceProtected=true` 等）；
  - Scope：创建/更新 `product.read`、`evidence.read` Client Scope；
  - Client：按 `TEST_CLIENT_ID`（默认 `dsbit-local-synthetic-client`）查找；不存在则创建并设置 `secret=TEST_CLIENT_SECRET`；存在则更新非 Secret 字段（**不覆盖已有 Secret**）；
  - 绑定治理：删除该 Client 上除 `service_account` 外所有 default scopes；确保 `service_account` 存在；删除不在目标两 Scope 内的 optional scopes；添加目标两 Scope；校验 default=`[service_account]`、optional=`[evidence.read, product.read]`；
  - Mapper：upsert `dsbit-audience`（`oidc-hardcoded-claim-mapper`，access token `aud=dsbit-business-api`，不写入 id/userinfo）；
  - 查询 service-account-user；写 `configuration_summary.json`（含 base_url/realm/client/scopes/mapper/issuer 等，不含 Secret）。
- **破坏性操作及影响**：
  - **会创建或修改 Realm、Client、Scope、Mapper**；
  - 对已存在 Realm 执行 PUT，可能更新/重置未在 body 中显式携带的 Realm 设置（取决于 Keycloak Admin API 更新语义）；
  - 删除 synthetic client 上多余的 default/optional scope 绑定；若 `TEST_CLIENT_ID` 被指向其他 Client，可能误改该 Client；
  - 不删除 Realm/Client/Scope 本体，不覆盖已有 Client Secret；
  - 写入 `evidence\configuration_summary.json`，会改动交付包文件（使其变脏/哈希变化）；
  - 非事务：创建/更新中途失败会留下部分配置状态；无 dry-run/回滚。
- **依赖与前置条件**：Python `requests`；Keycloak 运行中；Admin 凭据有效（Secret 文件）；管理员具备 master admin 权限；Secret 文件可读；对目标 Client/Realm 的写授权。
- **失败模式**：Admin token 获取失败/密码错误；Secret 缺键；HTTP 错误（错误信息含响应体前 300/500 字符，可能输出服务端信息但未主动打印 Secret）；部分 Scope/Mapper 失败；已存在 Realm 被更新；`evidence` 写入失败；重复执行大体幂等但会再次 PUT/删除多余绑定。
- **与 F: 匹配**：目标 Realm/Client/Scope/Mapper/issuer 与 F: 配置摘要一致；但 A1 恢复阶段**不应运行**（F: H2 已含基线配置，运行会造成不必要变更）。
- **结论**：`PASS_WITH_DISCLOSURE`（功能静态审查通过；变更型工具，A1 默认禁用，需另行授权）。

---

## 7. `scripts\backup-keycloak.ps1`

- **路径/SHA256**：`...\scripts\backup-keycloak.ps1`；`40f88f1c...e594b82e`。
- **关键操作摘要**：
  - 参数 `-Label`（默认时间戳）、`-LeaveStopped`；
  - 创建/使用 `F:\DsBit-Keycloak\backups`；
  - 检查 `data\keycloak` 存在；调用 `stop-keycloak.ps1`；若仍有 F: Java 进程则抛错拒绝备份；
  - stage=`backups\keycloak-backup-$Label`，若已存在则拒绝；仅 `Copy-Item data\keycloak -> stage\keycloak -Recurse`；
  - 枚举 stage 文件，生成 `backup_manifest.json`（label、created_at、version、backend、source_data_dir、note 说明 secrets 单独存放不复制、files 逐文件 bytes/sha256）；
  - zip=`backups\keycloak-backup-$Label.zip`，若已存在拒绝；`Compress-Archive`；计算 zip SHA256 写 `.sha256`；
  - 未指定 `-LeaveStopped` 时调用 `start-keycloak.ps1` 重启。
- **破坏性操作及影响**：停止/重启 Keycloak；写入 `backups`（该目录 ACL 已限制）；默认重启会写日志/运行状态；不删除既有备份；不覆盖同 Label（但不同 Label 会累积）。
- **H2 一致性保证**：
  - 设计上要求先停止并确认无 Java 进程再复制，方向正确；
  - 但**未检查** `stop-keycloak.ps1` 退出码/是否发生 `graceful_shutdown_incomplete_fallback_force=true`；若优雅关闭失败后强制终止成功，脚本仍继续复制，H2 可能未完整刷盘；
  - 无文件锁/并发写入检查、无 VSS、无 fsync；
  - 仅对 **stage 副本** 计算哈希，**没有计算源 `data\keycloak` 哈希并与副本比对**；无法证明副本与停止后的源一致；
  - 无备份后解压/恢复验证；不检查 H2 是否正在写入（mtime 稳定性）。
- **覆盖范围缺口**：只包含 `data\keycloak`（H2/trace）与 manifest；**不包含** `secrets`、`app`、交付包 scripts/docs/config、`run\bootstrap.done`、Java/启动参数记录、环境/权限摘要；不向 `H:\backup\DsBit-Morrishk-Disaster-Recovery\` 写入；现有 acceptance zip 正是该脚本产物，不是完整冷备份。
- **依赖与前置条件**：PowerShell、`Compress-Archive`；`stop-keycloak.ps1` 的优雅关闭依赖 `pwsh.exe`（当前缺失）；足够磁盘空间；`data\keycloak` 存在。
- **失败模式**：优雅停止失败/强制终止导致 H2 不一致；stop 抛错/未停止；磁盘不足；zip 压缩失败留下 stage；重启失败导致服务停止；Label 冲突；备份旧于当前 H2（默认时间戳命名可避免，但未验证时间关系）。
- **结论**：**`BLOCKED`**（作为完整冷备份/恢复备份不合格；仅可作 H2 数据补充快照工具，且必须先修复优雅停止依赖并增加源/副本哈希校验）。

---

## 8. `scripts\restore-keycloak.ps1`

- **路径/SHA256**：`...\scripts\restore-keycloak.ps1`；`914e4ed7...f3a041`。
- **关键操作摘要**：
  - 参数 `-Archive`（必填）、`-LeaveStopped`；
  - 解析绝对路径；要求同名 `.sha256` 存在；比较 `.sha256` 第一段与 archive 实测 SHA256；
  - 调用 `stop-keycloak.ps1`；若仍有 F: Java 进程则拒绝恢复；
  - 创建 `backups\restore-<yyyyMMdd-HHmmss>`；`Expand-Archive -Force` 解压；
  - 要求解压目录存在 `keycloak` 子目录；
  - 若 `data\keycloak` 存在，`Move-Item` 到 `data\keycloak.pre-restore-<timestamp>`；再将解压的 `keycloak` 复制到 `data\keycloak`；
  - 默认调用 `start-keycloak.ps1` 重启；输出 restored_data/pre_restore_copy。
- **破坏性操作及影响**：
  - 停止/重启 Keycloak；
  - 移动当前 `data\keycloak` 到 pre-restore（保留，不删除）；
  - 复制恢复数据到 `data\keycloak`（若 pre-restore 目录已存在或移动失败，可能抛错/中断）；
  - 保留 `backups\restore-<ts>` 解压副本（增加 H2 副本留存）；
  - 不恢复 `secrets`、`app`、交付包配置/脚本、`run\bootstrap.done`；
  - 不修改/删除旧备份。
- **失败与回滚能力**：
  - 校验外层 zip SHA256，但**不校验** manifest 内部逐文件哈希；
  - 接受任意路径 archive（未限制在受信备份目录）；
  - 不验证 H2 内容/Realm；不验证恢复后基线 Realm/Issuer/JWKS；
  - 若 `start-keycloak.ps1` 失败，不自动回滚到 pre-restore；需要操作者按 `docs/operations.md` 手动移走失败 data、将 pre-restore 改回（手工步骤，历史未验证失败路径）；
  - 未检查 stop 退出码/强制回退标志；若强制终止后仍继续，存在并发/一致性问题；
  - 无并发写入/端口占用检查；start 失败可能因 8081 被 E: 占用而误判或绑定失败；
  - `Expand-Archive` 对归档内容信任（内部生成通常可信，但外部 archive 需先验证来源）。
- **依赖与前置条件**：PowerShell、`Expand-Archive`、`stop/start` 脚本；`pwsh.exe`（优雅停止）；Secret 文件仍在原位置且 ACL 正常；archive + `.sha256` 配套。
- **历史证据**：KC-14（2026-12-25）记录 `restore_exit=0`，恢复后健康/Realm/Client/Token 200；KC-10 记录正常重启持久化；这是历史执行结果，当前恢复能力 `NOT_VERIFIED`。
- **结论**：`PASS_WITH_DISCLOSURE`（数据级恢复脚本；不能单独构成完整回滚路径，当前未验证）。

---

## 9. 13 项重点检查对照

| # | 检查项 | 结论 |
|---|---|---|
| 1 | 实例根目录固定 F:\DsBit-Keycloak | `common.ps1` 固定；全部脚本引用该路径；`configure-keycloak.py` 默认 Secret 路径 F:；一致 |
| 2 | Keycloak 版本 26.8.4 | `common.ps1` 固定 `26.8.4`；F: `version.txt`=26.8.4；交付证据一致 |
| 3 | Java 版本、启动参数、工作目录、数据目录匹配 | Java 17.0.20.1 证据与当前 `JAVA_HOME`/`java.exe` 存在；启动参数 `start-dev --http-host=127.0.0.1 --http-port=8081 --hostname=http://127.0.0.1:8081 --health-enabled=true --http-management-health-enabled=false`；数据目录/URL 绝对路径 F:；kc.bat 存在；工作目录依赖 kc.bat 自解析但绝对路径参数降低依赖；基本匹配（未启动验证） |
| 4 | H2 初始化/覆盖/删除/迁移 | 脚本无显式 init/删除/覆盖；但 start-dev+dev-file 在缺失/版本变化时可能自动建库/迁移；无 H2 存在性校验；`configure` 不直接操作 H2 但通过 Admin API 改配置 |
| 5 | 是否可能覆盖原 Realm/Client/Scope/Mapper | start/stop/status/backup/restore 不调用配置 API；**configure-keycloak.py 会更新 Realm、Scope、Client、删除多余 scope 绑定、upsert Mapper**；A1 不应运行 configure |
| 6 | configure 是否创建/修改 Realm/Client/Scope/Mapper | 是（创建/更新 Realm；创建/更新两个 Scope；创建/更新 synthetic Client；删除/添加 Client scope 绑定；upsert `dsbit-audience` Mapper）；不删除 Realm/Client/Scope 本体，不覆盖已有 Client Secret |
| 7 | Secret 依赖、路径、ACL | 路径 F:\...\secrets\local-secrets.env；ACL 实测仅 SYSTEM+Administrator(F)；start 前 `Assert-KeycloakSecretAcl` 检查宽泛主体；backup 不含 Secret；restore 不恢复 Secret；本轮未读 Secret 内容；`pwsh` 缺失与 Secret 无关 |
| 8 | 启动/停止 PID 归属、误杀保护、优雅关闭 | PID 归属/误杀保护已实现（`Get-KeycloakInstanceProcess` 校验命令行含 home；KCF-03 历史验证）；优雅关闭设计正确但依赖 `pwsh.exe`，当前环境缺失 → 回退强制终止；启动脚本不检查端口占用/其他实例 |
| 9 | 备份是否要求停实例、能否保证 H2 一致性 | 要求先 stop 并检查无 F: Java 进程；但忽略 stop 退出码/强制回退标志、无源/副本哈希对比、无锁/并发/mtime 稳定性检查；不能保证强制终止场景下 H2 一致性；不完整冷备份 |
| 10 | 恢复是否覆盖现有 H2/配置/Secret/现场 | 会移动当前 `data\keycloak` 到 pre-restore（保留）并复制恢复 H2；不修改 secrets/app/配置/脚本；会保留 restore 解压副本；不会覆盖 pre-restore 既有目录（若时间戳冲突可能失败） |
| 11 | 恢复失败能否保留现场并回滚 | 保留 `keycloak.pre-restore-<ts>`，理论可手工改回；但无自动回滚、无失败路径测试、无恢复后校验；依赖停止/启动脚本与 `pwsh`；当前能力 `NOT_VERIFIED` |
| 12 | 路径硬编码、相对路径、权限、环境变量依赖 | 路径固定 F:；`configure` 默认 summary 写到交付包；`stop` 依赖 PATH 中 `pwsh.exe`；依赖 `JAVA_HOME`/java；依赖 `requests`（configure）；依赖 PowerShell `Compress/Expand-Archive`；日志 `.prev` 覆盖；F:/H: ACL 过宽；启动依赖 `bootstrap.done` 语义 |
| 13 | 脚本版本与交付清单/验收证据一致 | Git HEAD `abae218`、两提交历史、`SHA256SUMS` 39/39 实测一致；KC-01～14 历史 14 PASS；KC-14 历史备份/恢复 exit 0；KCF-03 历史 stale PID 测试通过；均为历史证据，本轮未重跑 |

## 10. 审查结论

- 交付包脚本结构清晰、路径/版本与 F: 匹配，历史验收证据齐全；`configure` 为变更型工具，`backup/restore` 为 H2 数据级工具而非完整部署冷备份/回滚工具；
- **停止脚本的 `pwsh.exe` 依赖在当前环境缺失**，导致优雅停止不可用，是进入 A1 恢复前必须修复/确认的 P0 阻塞项；
- 其余 P0/P1 风险与缓解见 `SCRIPT_RISK_REGISTER.md`；完整冷备份与回滚设计见 `COLD_BACKUP_PLAN.md`、`ROLLBACK_PLAN.md`。
