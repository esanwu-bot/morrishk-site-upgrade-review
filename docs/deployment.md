# Keycloak 本地开发环境部署说明

## 1. 工单与执行环境

- 工单：`WO-DSBIT-KEYCLOAK-LOCAL-DEPLOY-01`
- 执行环境：`local` 本地开发环境
- 主机：Windows 10 专业版（10.0.19045），本地 PC `PC-20260409SKMJ`
- 执行账户：`pc-20260409skmj\administrator`
- 部署根目录：`F:\DsBit-Keycloak`（NTFS，独立于其他项目目录）
- 交付代码目录：`C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\DsBit-Keycloak-Local`
- 未连接 staging / production Keycloak，未连接 Ds Bit Business API、Morrishk 或任何真实业务服务，未修改现有业务数据库或其他项目。

## 2. 部署方式选择（部署前评估）

部署前只读检查结果：

| 检查项 | 结果 |
|---|---|
| 容器运行时 | 未安装 Docker、Podman；WSL 未安装/不可用 |
| Java | 已安装 OpenJDK 17.0.20.1（Temurin） |
| 本机 PostgreSQL | 端口 5432 已有现有实例，不修改、不共用 |
| 端口 8080 | 已被 `phpstudy_pro` 的 php 进程占用，不终止、不复用 |
| 候选端口 8081 | 空闲，选用 8081 |
| F 盘 | NTFS，可用空间约 156 GB |

结论：工单要求“优先使用本地已具备且可维护的容器运行环境；不要未经评估安装或替换基础设施”。本机无可用容器运行时，但有受支持的 OpenJDK 17，因此采用 **Keycloak 官方 ZIP 发行版 + 本地 Java 17 + 文件型独立 H2 认证数据库（`dev-file`）**，不安装 Docker/WSL，不改动现有 PostgreSQL、php 或网络配置。该方式仅用于本地开发，不作为生产部署方案。

## 3. 固定版本与校验

- 产品：Keycloak
- 固定版本：**26.8.4**（2026-12-21 发布，26.8 稳定版本，官方支持 OpenJDK 17/21/25）
- 下载来源：`https://github.com/keycloak/keycloak/releases/download/26.8.4/keycloak-26.8.4.zip`
- 官方 SHA-1 文件：`keycloak-26.8.4.zip.sha1`，值 `38d683fb9da9b33e1d942ab3f41797f4cdca00c0`；下载后已核对一致
- 包大小：174,090,487 字节
- 包 SHA-256：见 `evidence/version_and_download.json`（不硬编码于此，避免更新遗漏）
- 安装位置：`F:\DsBit-Keycloak\app\keycloak-26.8.4`
- 未使用 `latest` 或浮动标签。

## 4. 本地认证数据库与持久化

| 项目 | 配置 |
|---|---|
| 数据库类型 | Keycloak `dev-file`（H2 文件数据库，仅本地开发） |
| JDBC URL | `jdbc:h2:file:F:/DsBit-Keycloak/data/keycloak/dsbit_auth;NON_KEYWORDS=VALUE;DB_CLOSE_ON_EXIT=FALSE;WRITE_DELAY=0` |
| 数据目录 | `F:\DsBit-Keycloak\data\keycloak` |
| 共享情况 | 不与现有 PostgreSQL 5432、staging、production 或其他项目共用 |
| 备份 | `scripts/backup-keycloak.ps1` 停止服务后将数据目录打包到 `F:\DsBit-Keycloak\backups`，ACL 受限 |
| 恢复 | `scripts/restore-keycloak.ps1` 校验备份 SHA-256 后恢复，保留恢复前数据副本 |

说明：`dev-file` 是 Keycloak 官方开发模式数据库，适合本工单的本地开发目标；生产/staging 应另行选择受支持的数据库并单独审批，本部署不构成生产方案。

首次启动排障记录：自定义 `KC_DB_URL` 最初未包含 `NON_KEYWORDS=VALUE`，Keycloak 26.8.4 在 H2 上执行内嵌 Liquibase 迁移 `8.0.0-updating-credential-data-not-oracle-fixed` 时，因 `VALUE` 被 H2 视为保留字而报 `42001-252` 语法错误并退出。该失败仅涉及本工单新建且尚未投入使用的本地 H2 文件；已将失败现场原样移存至 `F:\DsBit-Keycloak\data\keycloak.failed-h2-keyword-20261225T1215`（未删除，也未触碰任何既有数据库），随后在 JDBC URL 增加 `NON_KEYWORDS=VALUE` 并重新初始化本地库，Keycloak 正常启动并通过健康检查。后续维护不得移除该 URL 参数。

持久化排障记录：在首次验收中观察到 Client Secret 轮换后立即重启，H2 数据库回退到较早状态（KC-10 首次实测 token_after_restart_status=401），原因是 `stop-keycloak.ps1` 直接强制终止 Java，H2 尚未将最近提交刷入主数据文件。为此做了两项修正：JDBC URL 增加 `WRITE_DELAY=0`，且 `stop-keycloak.ps1` 改为先向其控制台发送 Ctrl+C 触发 Keycloak 正常关闭（日志出现 `Keycloak stopped`），仅在超时后回退强制结束；随后重新执行完整验收。这两个机制都应保留，不应直接强制结束 Keycloak Java 进程。

## 5. 监听与网络边界

- HTTP 监听：`127.0.0.1:8081`（仅回环地址）
- 管理控制台：`http://127.0.0.1:8081/admin/`
- 未绑定 `0.0.0.0`、`::` 或局域网地址
- 健康检查通过主端口暴露：`--http-management-health-enabled=false`，不额外开放 9000/9001 管理端口
- 未修改防火墙、端口映射、代理或 hosts；未开放公网/局域网入口
- 启动参数显式固定 `--http-host=127.0.0.1 --http-port=8081 --hostname=http://127.0.0.1:8081`

## 6. 敏感配置位置与 ACL

敏感配置不进入仓库、日志、报告、证据包或截图，统一存放在：

```text
F:\DsBit-Keycloak\secrets\local-secrets.env
```

该目录和文件已通过 `icacls` 关闭继承并仅授予本机当前账户与 `SYSTEM` 完全控制。文件包含：

- 本地管理员用户名 `dsbit_local_admin` 与强随机密码（仅保存于受保护 Secret 文件；运行时用于登录与验收，不注入 Keycloak 启动环境变量）
- 合成测试 Client ID 与初始 Secret（轮换后的新 Secret 会回写到同一受保护文件）

仓库只保存 `config/keycloak-local-reference.conf` 中的非敏感参数和 `.example` 形态说明，不包含任何真实 Secret。

## 7. 与既定 OAuth2 契约的映射

| 参数 | 既定决策/要求 | 本部署配置 | 说明 |
|---|---|---|---|
| Realm | `dsbit-business-api`（Q10a） | `dsbit-business-api` | 一致 |
| Audience | `dsbit-business-api`（Q10b） | 通过 hardcoded claim mapper 使访问令牌 `aud` 为 `dsbit-business-api` | 仅合成 Client 使用；KC-07 实测验证 |
| 算法 | `RS256`（Q10d） | Realm 默认 RSA 签名，签发 `RS256` | KC-07/KC-08 实测 |
| Token TTL | `TTL=270s + skew=30s = 300s`（Q10d） | Realm `accessTokenLifespan=270`，Client 属性 `access.token.lifespan=270` | 实测 `exp-iat=270` |
| Scope | `product.read`、`evidence.read` 独立授权 | 两个独立 Client Scope，仅作为可选 Scope 分配，互不隐含 | 实测单请求 `product.read` 不含 `evidence.read` |
| JWKS | 由 AS 元数据 `jwks_uri` 提供，缓存/刷新由 RS 侧实现 | Keycloak Realm 证书端点 `/protocol/openid-connect/certs` | AS 侧发布公钥；RS 缓存/冷却不在本工单实施范围 |
| Issuer（Q10c） | prod/staging/dev 使用独立环境域名；本地开发需独立 Issuer | 本地专用 `http://127.0.0.1:8081/realms/dsbit-business-api` | **本地专用值，不替换或改变 prod/staging/dev 已决值**；未连接公网域名；作为本地环境偏差记录，待 Owner 确认/登记 |
| 撤销传播（K1） | Option A：依赖不超过 300s 自然过期 | 禁用 Client 后新 Token 请求立即失败；已签发 Token 自然过期 | 本工单只验证合成 Client 禁用/新签发失败，不实现撤销名单 |

**需 Owner 确认的本地偏差记录：** Q10c 已决 dev issuer 为 `https://auth-dev.dsbit.0668xgwl.com`；本工单要求在本地开发且管理入口仅绑定 `127.0.0.1`，因此本地实例使用 `http://127.0.0.1:8081/realms/dsbit-business-api` 作为本地专用 Issuer。该值不等同、也不修改已决 prod/staging/dev Issuer；未配置 DNS/TLS/公网入口。若 Owner 要求本地必须使用 dev 域名，需要另行提供本机解析、TLS 证书与域名路径，本部署不擅自改变契约。

## 8. 管理员初始化

- 管理员用户名/密码由强随机生成，仅保存在受保护 Secret 文件；未使用 `admin/admin` 等默认弱口令。
- 首次启动通过 Keycloak 26.x 标准环境变量 `KC_BOOTSTRAP_ADMIN_USERNAME` / `KC_BOOTSTRAP_ADMIN_PASSWORD` 创建了初始管理员 `kcadmin_local`。
- 管理控制台登录验证通过后写入 `F:\DsBit-Keycloak\run\bootstrap.done`，避免后续启动再次注入 bootstrap 凭据（避免日志出现重复创建提示及不必要的环境暴露）。
- 由于 Keycloak 26.8.4 将 bootstrap 管理员标记为 temporary admin（控制台提示创建永久管理员），已通过 Admin API 在 `master` Realm 创建永久本地管理员 `dsbit_local_admin`（强随机密码，授予 `master` Realm 的 `admin` 与 `create-realm` 角色），验证其可登录控制台并调用 Admin API 后删除初始临时管理员 `kcadmin_local`；旧管理员凭据实测已无法获取 Token（HTTP 400）。受保护 Secret 文件已更新为永久管理员凭据。
- 管理员身份与 OAuth2 业务 Client 身份分离：管理员仅用于本机 Admin Console/Admin API 管理；业务令牌由独立合成 Client `dsbit-local-synthetic-client` 的 Service Account 签发。

## 9. 交付目录结构

```text
DsBit-Keycloak-Local/
├─ README.md
├─ config/
│  └─ keycloak-local-reference.conf
├─ scripts/
│  ├─ common.ps1
│  ├─ start-keycloak.ps1
│  ├─ stop-keycloak.ps1
│  ├─ status-keycloak.ps1
│  ├─ backup-keycloak.ps1
│  ├─ restore-keycloak.ps1
│  ├─ configure-keycloak.py
│  ├─ browser-admin-check.py
│  ├─ browser-admin-check.mjs
│  └─ acceptance-test.py
├─ docs/
│  ├─ deployment.md
│  ├─ oauth2-configuration.md
│  ├─ operations.md
│  ├─ acceptance-report.md
│  └─ sensitive-scan.md
├─ evidence/
└─ SHA256SUMS.txt
```

运行时目录 `F:\DsBit-Keycloak` 包括 `app/`、`data/`、`logs/`、`run/`、`secrets/`、`backups/`、`downloads/`，不在 Git 仓库内。