# KC-01～KC-14 验收报告

- 工单：`WO-DSBIT-KEYCLOAK-LOCAL-DEPLOY-01`
- 执行环境：local 本地开发环境（Windows 10 10.0.19045，账户 `pc-20260409skmj\administrator`）
- 执行日期：2026-12-25（UTC+8）
- 被测实例：Keycloak 26.8.4，`http://127.0.0.1:8081`
- 自动化验收入口：`scripts/acceptance-test.py`
- 汇总结论：**14 PASS / 0 FAIL / 0 NOT_RUN**（`evidence/acceptance_results.json`）

## 1. 验收结果总表

| 编号 | 验收项目 | 结果 | 关键证据 |
|---|---|---|---|
| KC-01 | 服务启动 | PASS | `/health/ready` 与 `/health/live` 均 HTTP 200 且 `UP`；`version.txt` 为 Keycloak 26.8.4；`evidence/KC-01_service_health.json` |
| KC-02 | 管理控制台 | PASS | 本机无头 Chromium 访问 `/admin/` 返回 HTTP 200 并跳转 Keycloak 登录页；截图 `evidence/KC-02_admin_login_page.png`；`evidence/KC-02_03_admin_console.json` |
| KC-03 | 管理员登录 | PASS | 浏览器以本地管理员 `dsbit_local_admin` 成功登录并进入 `/admin/master/console/`；截图 `evidence/KC-03_admin_console_logged_in.png` |
| KC-04 | Realm | PASS | `dsbit-business-api` 存在、启用、`accessTokenLifespan=270`、禁止注册；`evidence/KC-04_realm.json` |
| KC-05 | Client 管理 | PASS | Admin API 创建临时合成 Client、查询可见、删除成功且删除后不可见；合成 Client 禁用/重新启用均 HTTP 204 且状态正确变化；`evidence/KC-05_client_management.json` |
| KC-06 | Client Credentials | PASS | 合成 Client 请求 Token HTTP 200，`token_type=Bearer`，`expires_in=270`，Access Token 为三段式 JWT；`evidence/KC-06_client_credentials_token.json` |
| KC-07 | JWT | PASS | Header `alg=RS256`；`iss=http://127.0.0.1:8081/realms/dsbit-business-api`；`aud=dsbit-business-api`（字符串）；`azp=dsbit-local-synthetic-client`；`typ=Bearer`；`exp-iat=270`；请求 `product.read` 时 `scope` 仅含 `product.read`；`evidence/KC-07_jwt_claims.json`、`evidence/KC-07_scope_independence.json` |
| KC-08 | JWKS | PASS | Discovery 可达且 `jwks_uri` 返回 200；Token `kid` 与 JWKS 公钥匹配；使用该公钥按 RS256 验签成功；未发现私钥字段；`evidence/KC-08_jwks.json` |
| KC-09 | 凭证生命周期 | PASS | Secret 轮换后旧 Secret 401、新 Secret 200；禁用 Client 后 401；重新启用后 200；新 Secret 已回写受保护文件；`evidence/KC-09_credential_lifecycle.json` |
| KC-10 | 数据持久化 | PASS | 正常停止并重启后 Realm、Client、Scope 均存在，新 Secret Token 请求 HTTP 200；`evidence/KC-10_persistence.json` |
| KC-11 | 网络边界 | PASS | 8081 仅监听 `127.0.0.1:8081`；本机非回环地址访问 8081 被拒绝；`evidence/KC-11_network_boundary.json`、`evidence/KC-11_netstat_8081.txt` |
| KC-12 | 敏感信息 | PASS | 交付仓库与 Keycloak 日志扫描命中 0；Secret 文件位于仓库外且 ACL 仅 `SYSTEM` 与当前账户完全控制；`evidence/KC-12_sensitive_scan.json` |
| KC-13 | 环境隔离 | PASS | 独立 H2 文件库存在且仅位于 `F:\DsBit-Keycloak\data\keycloak`；Keycloak Java 进程无到 5432 的连接；`evidence/KC-13_environment_isolation.json` |
| KC-14 | 运维交付 | PASS | 已提供部署、OAuth2 配置、运维、敏感扫描文档；实际执行备份（退出码 0）与恢复（退出码 0），恢复后健康检查、Realm/Client 与 Token 请求均正常；`evidence/KC-14_operations_backup_restore.json` |

## 2. 分项说明

### 2.1 启动、控制台与管理员（KC-01～KC-03）

- Keycloak 以官方发行版 ZIP + 本机 OpenJDK 17.0.20.1、`start-dev` 启动，HTTP 仅监听 `127.0.0.1:8081`。
- 健康端点：`/health/ready`（包含 `Graceful Shutdown`、`Keycloak Initialized` 检查）与 `/health/live` 均返回 `UP`。
- 初始 bootstrap 管理员在 Keycloak 26.8.4 中被标记为 temporary admin；部署时已创建永久管理员 `dsbit_local_admin`（随机强密码，`master` Realm `admin` + `create-realm` 权限）并删除临时管理员。KC-03 证据中控制台页面显示 `DsBit Local Admin`，不再出现 temporary admin 提示。管理员与业务 Client 身份分离。

### 2.2 Realm、Client、Scope（KC-04、KC-05）

- Realm：`dsbit-business-api`，启用，禁止自助注册，Access Token 生命周期 270 秒，开启暴力破解防护。
- Client Scope：`product.read`、`evidence.read` 作为独立 Optional Client Scope 挂载到合成 Client；常规默认 Client Scope 已移除，仅保留 Keycloak 内置且启用 service account 所必需的 `service_account`（不含业务权限）。
- 合成 Client：`dsbit-local-synthetic-client`，Confidential，仅启用 Service Account / Client Credentials，关闭标准流、隐式流与直接密码授权，`fullScopeAllowed=false`。
- KC-05 通过 Admin API 额外创建临时合成 Client `dsbit-local-create-check-<epoch>`，确认可查询后删除；随后对合成 Client 执行禁用/重新启用验证。

### 2.3 JWT、JWKS 与 Scope 独立性（KC-06～KC-08）

实测 Token（请求 `scope=product.read`）：

```json
{
  "header": {"alg": "RS256", "typ": "JWT", "kid": "SUSQVzz8A2LJZw8PCxoPhB8N7nlP1ZpovuWGt11EVlA"},
  "claims": {
    "iss": "http://127.0.0.1:8081/realms/dsbit-business-api",
    "aud": "dsbit-business-api",
    "sub": "1b65c395-0e94-4d26-916e-a97b3341080f",
    "azp": "dsbit-local-synthetic-client",
    "typ": "Bearer",
    "scope": "product.read",
    "iat": 1798174894,
    "exp": 1798175164
  }
}
```

- `aud` 为字符串 `dsbit-business-api`（由 `dsbit-audience` hardcoded claim mapper 写入访问令牌）。
- `exp - iat = 270` 秒，与 Q10d 的 TTL 决策一致；RS 侧 30 秒时钟偏差、JWKS 缓存与未知 `kid` 冷却由 Ds Bit API 实现，不在本工单范围。
- Scope 独立性实测：仅请求 `product.read` 得 `product.read`；仅请求 `evidence.read` 得 `evidence.read`；同时请求两者得 `evidence.read product.read`。不存在隐含授予。
- JWKS 公钥与 Token `kid` 匹配，PyJWT 使用该公钥按 RS256 验证签名成功，JWKS 条目无 `d/p/q/dp/dq/qi` 等私钥字段。

### 2.4 凭证生命周期（KC-09）

- 轮换前旧 Secret 请求 200；
- 调用 Admin API 轮换 Client Secret 后，旧 Secret 请求 401（`unauthorized_client`），新 Secret 请求 200；
- 新 Secret 回写 `F:\DsBit-Keycloak\secrets\local-secrets.env`；
- 禁用 Client 后请求 401（`invalid_client`）；重新启用后新 Secret 请求 200。
- 已签发 Token 的有效期由 270 秒 TTL 控制，不实现撤销名单（K1 Option A）。

### 2.5 持久化、网络边界与环境隔离（KC-10、KC-11、KC-13）

- 持久化：`stop-keycloak.ps1` 先向 Keycloak Java 进程控制台发送 Ctrl+C 触发 Quarkus 正常关闭（日志 `Keycloak stopped`），随后关闭 launcher `cmd.exe`；`start-keycloak.ps1` 重启后 Realm、Client、Scope 与新 Secret 均保留，Token 请求 200。
- H2 连接串固定包含 `NON_KEYWORDS=VALUE;WRITE_DELAY=0`；前者解决 H2 将 `VALUE` 视为保留字的迁移语法错误，后者降低异常终止时最近提交丢失风险。
- 网络边界：`netstat` 显示 8081 仅 `127.0.0.1:8081` 监听；通过本机非回环地址访问 `http://<lan_ip>:8081/health/ready` 被拒绝；未修改防火墙或任何网络配置。
- 环境隔离：H2 文件数据库仅位于 `F:\DsBit-Keycloak\data\keycloak\dsbit_auth.mv.db`，独立于本机既有 PostgreSQL 5432；Keycloak Java 进程无 5432 连接；无 staging/production 连接或凭据。

### 2.6 敏感信息与运维交付（KC-12、KC-14）

- 敏感信息扫描覆盖交付仓库全部文件（含证据与文档）以及 `F:\DsBit-Keycloak\logs` 下的 Keycloak 日志；未发现管理员密码、轮换前后 Client Secret、环境变量赋值格式密钥或 PEM 私钥标记；Secret 文件位于仓库外，ACL 仅 `NT AUTHORITY\SYSTEM:(F)` 与 `PC-20260409SKMJ\Administrator:(F)`。
- 运维交付：`docs/operations.md` 提供启动、停止、重启、健康检查、备份、恢复、故障排查与停止条件；KC-14 实测执行 `backup-keycloak.ps1 -Label acceptance` 与 `restore-keycloak.ps1` 均退出码 0，恢复后健康检查、Realm/Client 和 Token 请求（HTTP 200）正常。
- 备份文件：`F:\DsBit-Keycloak\backups\keycloak-backup-acceptance.zip` 及 `.sha256`；恢复前数据保留在 `F:\DsBit-Keycloak\data\keycloak.pre-restore-<时间戳>`。

## 3. 执行过程与修正记录（披露）

本次部署过程中出现过以下问题，均已定位、修正后重新执行完整验收，最终 14 项全部通过：

1. **启动参数引号问题**：首次启动 `cmd /c` 带引号调用未产生日志即退出；已改为当前可工作的启动命令并通过 `Start-Process -RedirectStandardOutput/-RedirectStandardError` 记录日志。
2. **H2 保留字迁移失败**：初始 `KC_DB_URL` 缺少 `NON_KEYWORDS=VALUE`，Keycloak 26.8.4 执行内嵌 Liquibase 迁移时报 `42001-252` 并退出；失败现场（仅本次新建的空 H2 文件）已移存 `F:\DsBit-Keycloak\data\keycloak.failed-h2-keyword-20261225T1215`，未删除任何既有数据库；补充参数后启动成功。
3. **强制停服导致最近变更未落盘**：早期 `stop-keycloak.ps1` 直接 `Stop-Process -Force`，H2 未刷盘，KC-10 首次实测重启后 Client Secret 轮换/启用状态回退（Token 401）。已将停止逻辑改为先发送 Ctrl+C 触发 Keycloak 正常关闭并关闭 launcher，并增加 `WRITE_DELAY=0` 连接参数；修正后 KC-10、KC-14 均通过，重启与恢复后 Token 请求 200。
4. **验收脚本误报**：KC-12 初始正则误匹配脚本中的环境变量赋值语句及脚本自身包含的 PEM 标记文本；已收紧为仅匹配 env 文件风格的 `KEY=literal` 行及完整 PEM 头，复测 0 命中。
5. **bootstrap 临时管理员**：Keycloak 26.8.4 将 bootstrap 管理员标记为 temporary admin；已创建永久管理员 `dsbit_local_admin` 并删除临时管理员，随后重新执行完整验收。

## 4. 第一轮独立复核整改记录（KCF-01～KCF-04，2026-12-25）

第一轮 Reviewer 对固定提交 `6721ff73a2f15245b92777e4eb4b36766c216673` 给出 `CHANGES_REQUIRED`。本次整改保留该提交及全部历史，不覆盖旧证据，在新提交中落实以下修正并重新执行完整验收：

1. **KCF-01（P1）Optional Scope 最小授权**：`scripts/configure-keycloak.py` 现删除合成 Client 上除 `product.read`、`evidence.read` 外的全部 Optional Client Scope，并删除除 Keycloak 内置 `service_account` 外的全部 Default Client Scope；`service_account` 是 service-account-enabled Client 的内置必需默认 scope，仅写入 `client_id`/`clientAddress`/`clientHost` 声明，不包含任何业务权限，Keycloak 在重启时也会自动重新挂载。脚本在结束时校验 Default 仅为 `[service_account]` 且 Optional 集合精确等于两个目标 Scope，否则报错退出。已对运行实例重新执行配置，`evidence/configuration_summary.json` 中 `default_client_scopes_on_client=[service_account]`，`optional_client_scopes_on_client=[evidence.read, product.read]`。`scripts/acceptance-test.py` 的 KC-05 与 KC-10 现均断言该精确集合（而非仅检查两个目标 Scope 存在）。
2. **KCF-02（P2）Scope 独立性纳入总验收**：`scripts/acceptance-test.py` 将 `scope_check["ok"]` 并入 KC-07 的通过条件与 `details.scope_independence`，并继续在 `KC-07_scope_independence.json` 独立保存原始结果；KC-07 失败时 `fail_count` 增加且进程返回非零退出码。本次运行 KC-07 中该检查为 true。
3. **KCF-03（P2）PID 复用防护**：`scripts/common.ps1` 新增 `Get-KeycloakInstanceProcess`，仅当 PID 对应进程命令行包含本实例安装路径 `F:\DsBit-Keycloak\app\keycloak-26.8.4` 时才视为本实例进程。`stop-keycloak.ps1` 与 `start-keycloak.ps1` 在终止任何 PID 文件对应进程前均调用该函数；无法确认时仅输出 `stale_pid_not_terminated=<PID>` 而不终止。实测证据见 `evidence/KCF-03_stale_pid_guard.json`：将无关 `cmd.exe` 的 PID 写入 PID 文件后，停止与启动脚本均报告 `stale_pid_not_terminated`，该进程始终存活，随后 Keycloak 正常启动且 `/health/ready` 返回 200。
4. **KCF-04（P2）最终扫描与哈希清单一致性**：`scripts/acceptance-test.py` 在 KC-12 阶段迭代执行“敏感扫描 → 写入扫描与汇总证据 → 重建 `SHA256SUMS.txt`（覆盖除自身外全部仓库文件）→ 再次扫描”，直到扫描结果稳定；最终 `evidence/KC-12_sensitive_scan.json` 的 `repo_files` 包含 `SHA256SUMS.txt` 本身，并与固定提交的 Git tree 文件总数一致。扫描命中 0，清单与最终交付文件同步生成。
5. **文档引用补齐**：新增 `evidence/version_and_download.json`，记录本地下载包 `keycloak-26.8.4.zip` 的路径、174,090,487 字节、官方 SHA-1 与实测 SHA-1（一致）、本地计算的 SHA-256、`version.txt` 内容及 Java 17.0.20.1 信息，消除 `docs/deployment.md` 的缺失引用。

披露：以上整改与重新验收均为实施方在本机执行并形成的新证据；不构成独立 Reviewer 的复测结论。KC-07 的 Scope 独立性失败分支已通过代码检查确认已接入总判定，但本次未人为制造失败配置来演示非零退出。

## 5. 未验证事项与边界声明

- 本部署为 **local 本地开发环境**，使用 `start-dev`、HTTP 明文回环与文件型 H2；不代表生产或 staging 部署方案，不适用于生产。
- 本地专用 Issuer `http://127.0.0.1:8081/realms/dsbit-business-api` 与 Q10c 已决 dev Issuer `https://auth-dev.dsbit.0668xgwl.com` 不同，仅作为本地偏差记录，不修改既定决策，待 Owner 确认/登记。
- 本工单不包含也不表示：Ds Bit Business API OAuth2 集成、生产/预发 Keycloak 部署、密钥轮换/多实例 HA、云端 WORM、多主机部署、AP-04/AP-05/D-15 等既有待决事项。
- H2 `dsbit_auth.trace.db` 中存在 2026-12-25 12:17 初始化阶段的迁移异常记录（首次参数修正前的空库），以及 12:50 排查期间手工 H2 Shell 认证失败记录；均不包含 Secret，且当前库已由修正后启动并完整验收通过。
- 当前验收证据仅证明上述脚本在 2026-12-25 本机实际执行结果；独立 Reviewer 复核需基于固定 Git 提交的交付包进行。