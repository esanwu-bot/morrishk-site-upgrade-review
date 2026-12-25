# WP-04 认证配置资源矩阵（AUTH_CONFIGURATION_RESOURCE_MATRIX）

| 项 | 值 |
|---|---|
| 所属工单 | `WO-MORRISHK-SITE-FOUNDATION-03`（Owner 本人 2026-12-25 批准，方案 A，仅本地准备，暂不 push） |
| 固定站点基线 | `morrishk-site` `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`（`OWNER_ACCEPTED` / `PASS_WITH_DISCLOSURE`） |
| 内容边界 | **仅列配置项、配置来源、责任方与验证方法**。所有 Secret 列一律只写引用方式/占位说明，**不填写任何真实 Secret、密码、Token 或私钥**；本工单未请求/生成凭证，未连接 Keycloak，未执行 Token 获取或 JWT 实际验证。下文所有“验证方法”均指**后续获得相应授权后**的执行方式 |
| 状态标签 | 沿用 WP-06 资源状态口径：`AVAILABLE`（非秘密配置事实已明确且代码/决策已具备）/ `MISSING`（尚不存在或未创建/未提供）/ `NEEDS_CONFIRMATION`（有候选值或偏差，需责任方/Owner 书面确认）/ `NOT_AUTHORIZED`（未获授权执行或读取） |

---

## 1. Morrishk Client 侧配置项（OAuth Client / HTTP Client）

> 说明：下表中标注“建议配置键名”的名称是方案建议，**尚未写入 `fd25ab5` 代码**（`config/api.php` 当前仅有 `PRODUCT_DATA_PROVIDER`、`MOCK_SCENARIO`、`DSBIT_PRODUCT_READ_ENABLED` 三个环境变量键）。

| 配置项（建议键名 / 逻辑名） | 用途与格式约束 | 各环境已知值（非 Secret 公开参数） | 配置来源 | 责任方（提供 / 使用） | 验证方法（后续获批阶段执行） | 当前状态 |
|---|---|---|---|---|---|---|
| `PRODUCT_DATA_PROVIDER` | 选择产品数据源（现有键） | 当前代码默认 `'mock'`；非 `'mock'` 一律被 `ProductServiceFactory` 阻断。未来需扩展白名单值（与 OpenAPI `data_source.provider` 枚举 `dsbit_product_read` 对齐） | `config/api.php`（现有代码）；未来白名单值待实施设计 | Morrishk 运维配置 / Morrishk 后端 | 检查配置值；断言未知值 fail-closed 503 `50301` 且不触达缓存/上游 | 现状 `AVAILABLE`；真实取值规则 `OWNER_DECISION_REQUIRED`（`NEEDS_CONFIRMATION`） |
| `DSBIT_PRODUCT_READ_ENABLED` | 真实读取启用开关（现有键，bool：`1/true/yes`） | 当前默认 `false`；当前无论 true/false，只要 `productDataProvider !== 'mock'` 或 flag=true 都走 `providerBlocked`（R4 保护逻辑） | `config/api.php`；未来放行条件需 Owner 明确 | Morrishk Owner/运维 / Morrishk 后端 | 断言未获实施授权时即便设置 flag 也 fail-closed（本工单不测试真实上游，仅核对现有测试证据） | 保护代码 `AVAILABLE`；未来放行授权 `NOT_AUTHORIZED` |
| 上游 API Base URL（建议 `DSBIT_API_BASE_URL`） | Ds Bit RS 服务根地址（scheme+host+可选前缀），必须服务端固定白名单 | 生产候选（R2）：`https://api-dsbit.0668xgwl.com`；预发：`https://staging.api-dsbit.0668xgwl.com`；本地 R2：`http://localhost:8000`；本地 RS 代码默认端口 `8000`（`config.py` 默认 `ICPDF_PRODUCT_READ_PORT=8000`） | `OWNER_DECISION_Q3A_Q10C_Q10D_20261224.md`（Q10c 表）；实际可用实例待 CQ-03/CQ-04 | Ds Bit 运维提供 / Morrishk 后端 | 配置解析校验 scheme（非本机回环必须 `https`）、host 属于已批准域名白名单；拼接后做本地 mock HTTP server 单测验证 path 编码（不连真实服务） | `NEEDS_CONFIRMATION`（Q10c 待 IQ-10/22 前置确认；实例未部署） |
| 上游接口路径模板（单文档 / 搜索 / 详情） | 相对 Base URL 的具体 path | 代码现状：`/product/read/{document_id}`（无 `/api/v1` 前缀）；候选 v1：`/products/search`、`/products/{product_business_key}`（相对 `/api/v1`） | WP-03 契约矩阵；最终取值待 CQ-01/CQ-03 | Ds Bit 负责人确认 / Morrishk 后端 | 契约测试断言请求路径、路径参数 URL 编码（含 `+`/`/`）与 query 白名单参数 | `NEEDS_CONFIRMATION` |
| Token Endpoint URL（建议 `DSBIT_TOKEN_ENDPOINT_URL`） | AS 签发 Token 端点 | 由 `{issuer}/protocol/openid-connect/token` 推导（见 §2 Issuer 行）；候选 `POST /oauth/token`（相对 `/api/v1`）待确认是否废弃或反代别名（CQ-19） | Q3a Keycloak 决策 + OIDC 标准；候选 `openapi.candidate.v1.json` | Ds Bit/运维确认 / Morrishk TokenProvider | 后续授权联调时通过 OIDC discovery（`.well-known/openid-configuration`）比对 `token_endpoint` 与配置值一致；本工单不连 | `NEEDS_CONFIRMATION`（URL 路径口径待最终确认） |
| OIDC Discovery URL（可选） | 自动发现 `token_endpoint`/`jwks_uri` 的备用机制 | `{issuer}/.well-known/openid-configuration` | Keycloak 标准 OIDC 能力 | Ds Bit 运维 / Morrishk TokenProvider（若采用） | 校验 discovery JSON 的 `issuer` 与配置 `issuer` 逐字相等 | `NEEDS_CONFIRMATION`（是否启用 discovery 或未冻结静态 URL 待定） |
| `issuer`（Client 侧用于拼 Token Endpoint 的基准 URL） | 必须与 Keycloak `hostname` 及 RS 校验的 `iss` 逐字一致 | 见 §2 Issuer 行 | Q10c R2 表 / 本地实际 `deployment.md` | Ds Bit 运维 / Morrishk 后端 | 取到 Token 后在受控测试环境比对 payload `iss`（或错误码定位）与配置是否逐字相等（后续阶段） | `NEEDS_CONFIRMATION` |
| `client_id`（非秘密标识，但仍属敏感配置需按环境隔离） | OAuth 客户端标识（Token 请求 Basic 用户名 + Token `azp`） | Q3a 规划：`morrishk-prod` / `morrishk-staging` / `morrishk-local`；本地现有测试 Client：`dsbit-local-synthetic-client`（非 Morrishk 正式身份） | Q3a 决策约束表；IQ-11（Ds Bit 注册） | Ds Bit 团队注册提供 / Morrishk TokenProvider | 核对 AS 中已注册的 Client ID 与配置一致；确认测试后撤销/区分正式 Client | 规划值 `AVAILABLE`；正式 Client 注册 `MISSING`（未执行） |
| **`client_secret`**（Secret，本文不记录值） | `client_secret_basic` 凭证 | **不在任何文档/代码中记录具体值**。仅说明存放位置类型：服务端环境变量或 ACL 受控 Secret 文件（建议 `DSBIT_OAUTH_CLIENT_SECRET`） | 由 Ds Bit 团队在 Keycloak 生成（IQ-11 = B），经安全渠道交付 | Ds Bit 团队（创建与轮换）/ 安全与运维（保管）/ Morrishk 后端（使用） | 仅在单独授权窗口验证：Basic Header 格式、旧 secret 轮换后 401、新 secret 200；日志/响应/Git 全量 secret 扫描断言 0 命中 | 值：不填；操作权限：`NOT_AUTHORIZED`（且资源未创建 `MISSING`） |
| 客户端认证方式 | OAuth 认证方法 | `client_secret_basic`（Q3a 已定）；实现需按 RFC 6749 §2.3.1 对 id/secret 先 urlencode 再 Base64 | Q3a 决策约束表 | Owner 决策 / Morrishk 后端实现 | 单测断言请求 `Authorization` 头为 `Basic ...` 且 body 不含 `client_secret`；本地 Keycloak 后续联调验证 | `AVAILABLE`（决策明确） |
| 请求的 Scope（建议 `DSBIT_OAUTH_SCOPES`） | Token 请求 body 的 `scope` 参数（空格分隔） | 最小建议：`product.read`（本地 KC 已建 Optional scope；**必须显式请求**，否则 Optional scope 不进 Token）。其他 scope（`evidence.read` 或候选 `product.*.read`）待 CQ-18 确认 | v4 契约 / 本地 Keycloak KC-07 证据 / CQ-18 | Ds Bit 确认 scope 表、运维配 Keycloak / Morrishk TokenProvider | 断言 Token 响应 `scope` 字段包含所申请 scope；调测试 API 不因 scope 返回 403(a) | `product.read` `AVAILABLE`（本地配置存在）；全量 scope 表 `NEEDS_CONFIRMATION` |
| Token 本地缓存与提前刷新余量（建议 `DSBIT_TOKEN_CACHE_LEEWAY_SECONDS`） | `expires_in` 减提前量；单飞获取 | 决策未规定具体秒数；建议提前 30s（须 < 实际 TTL 270s/300s） | 方案设计建议（非已签署参数） | Morrishk 后端实现 / Owner 确认 | 单测模拟 `expires_in=270` 时，在剩余寿命 < leeway 后自动重取；并发 20 请求只触发 1 次 Token HTTP 调用（mock HTTP server 计数） | `NEEDS_CONFIRMATION`（具体秒数与缓存介质待实施设计确认） |
| HTTP 超时 / 预算参数（建议连接超时、单次总超时、共享 deadline） | 业务 API 与 Token 端点超时；单飞锁等待窗口 | 现有代码常量：`ProviderCallBudget` 默认 5000ms、`REFRESH_WAIT_TIMEOUT_MS` 5000ms、`REFRESH_MAX_DURATION_MS` 20000ms（仅结果发布保护）；Mock 模拟单次业务超时 2000ms、退避 200ms。RS 侧 JWKS 总 deadline 为 3s（Q10d） | `fd25ab5` 代码常量；`20261224 决策` Q10d；真实超时配比需调整确认 | Morrishk 后端设计 / Owner 确认 SLA | 后续 T2 用可控延迟 HTTP server（如本地测试桩模拟慢响应 3.5s）验证超时不超预算、不并发打上游 | 常量 `AVAILABLE`；真实超时数值配比 `NEEDS_CONFIRMATION` |
| 缓存与单飞锁隔离参数（key 前缀、缓存目录） | 防 mock/真实/跨环境缓存污染 | 当前缓存目录 `@runtime/cache/api-product`，锁目录 `runtime/api/product-locks`，缓存 key 无 provider/env 前缀 | `config/api.php` / `ProductViewService` | Morrishk 后端 / 运维 | 单测切换 `PRODUCT_DATA_PROVIDER` 验证缓存完全隔离（spy cache） | 现状 `AVAILABLE`（mock）；真实隔离改造 `REAL_PROVIDER_REQUIRED`（实施前需确认） |

---

## 2. Keycloak（AS 侧）Realm / Client / Scope 配置项

| 配置项 | 用途与要求 | 各环境已知值 / 现状 | 配置来源 | 责任方（配置/审计） | 验证方法（后续获批阶段执行） | 当前状态 |
|---|---|---|---|---|---|---|
| Keycloak 软件版本 | 固定版本防漂移 | 本地实测：`26.8.4`（ZIP 发行版 + OpenJDK `17.0.20.1`） | `DsBit-Keycloak-Local` `docs/deployment.md` §3、`version.txt`（KC-01） | Ds Bit/运维 / 安全 | 核对 `/admin/` 或 `version.txt` 与批准版本一致；预发/生产版本另行批准 | 本地版本事实 `AVAILABLE`；预发/生产安装 `MISSING` / `NOT_AUTHORIZED` |
| 认证数据库隔离 | 三环境独立实例 + 独立认证 DB（realm 不同不算隔离） | 本地：独立 H2 `dev-file` 文件库（位于 `F:\DsBit-Keycloak\data\keycloak`，JDBC URL 含 `NON_KEYWORDS=VALUE` 与 `WRITE_DELAY=0`）；KC-13 验证无到 5432 连接。预发/生产：未建 | Q3a 决策；`deployment.md` §4 | 运维（执行）/ Owner（批准）/ 安全（审计） | 核对各环境 JDBC URL 指向各自独立 DB；停服必须优雅 Ctrl+C 防 H2 刷盘回退 | 本地配置事实 `AVAILABLE`；预发/生产 DB `MISSING` |
| Realm 名称 | OIDC realm 标识 | `dsbit-business-api`（本地 KC-04 已建，禁止自助注册、开启暴力破解防护） | Q10a（realm=`dsbit-business-api`） | Ds Bit 运维 / Morrishk（只读知悉） | Keycloak Admin API 查询 realm 存在且 enabled（需后续管理员授权，不在本工单做） | 本地 `AVAILABLE`；预发/生产 `MISSING` |
| Issuer URL（`hostname` / frontendUrl 推导） | JWT `iss` 逐字匹配基准 | R2 签署：prod `https://auth-dsbit.0668xgwl.com/realms/dsbit-business-api`；staging `https://staging.auth-dsbit.0668xgwl.com/realms/dsbit-business-api`；本地 R2 `http://localhost:8080/realms/dsbit-business-api`。<br>本地实际：`http://127.0.0.1:8081/realms/dsbit-business-api`（`--hostname=http://127.0.0.1:8081`，因 8080 被 `phpstudy_pro` 占用） | Q10c R2 表；`deployment.md` §5 | 运维（配置）/ Owner（确认偏差） | 访问 `{issuer}/.well-known/openid-configuration` 检查返回的 `issuer` 字段逐字相等（后续授权后执行） | R2 值 `NEEDS_CONFIRMATION`（IQ-10/22 未书面确认）；本地偏差 `NEEDS_CONFIRMATION`（待 Owner 登记） |
| HTTPS / `SSL Required` | 传输加密强制策略 | 本地：`SSL Required = none`（仅限回环 `127.0.0.1`）；预发/生产：必须 `all` 或外部 `https` 强制 + 有效证书 | `deployment.md` §5；Q3a/Q10c 域名均为 `https` | 运维 / 安全 | 验证非回环 HTTP 访问被拒绝或强制跳转 HTTPS；验证证书链有效 | 本地 `AVAILABLE`（事实）；预发/生产 `MISSING` |
| 监听地址与端口 | 网络暴露面控制 | 本地：`127.0.0.1:8081`（KC-11 验证非回环访问被拒绝）；预发/生产监听与反向代理（Nginx）拓扑未确认（IQ-10/IQ-22 OPEN） | `deployment.md` §5；IQ-22 | 运维 + 安全 | `netstat` 核对监听地址；非白名单 IP 探测连通性（后续网络联调阶段） | 本地 `AVAILABLE`；预发/生产 `NEEDS_CONFIRMATION` / `MISSING` |
| Access Token Lifespan（Realm 与 Client 属性 `access.token.lifespan`） | 控制 JWT `exp - iat` | Q2a 已签署 **300s**（`exp - iat ≤ 300s` Q10d 上限）。本地实际 Realm 与合成 Client 均为 **270s**（实测 `exp-iat=270`、`expires_in=270`） | Q2a / Q10d 决策；本地 `KC-04_realm.json`/`KC-06`/`KC-07`（仅引用文档结论，不读原始 token） | 运维配置 / Ds Bit 负责人确认 | 后续授权测试环境获取测试 Token 解码 payload（或仅解析 `expires_in`）核对 `exp - iat` 与决策一致 | 决策值 300 `AVAILABLE`；本地 270 偏差 `NEEDS_CONFIRMATION` |
| Client 注册：Morrishk 专用 Client | Morrishk 正式 OAuth 客户端身份 | Q3a 命名规划：`morrishk-prod` / `morrishk-staging` / `morrishk-local`。**目前均未正式注册**；本地仅有通用测试 Client `dsbit-local-synthetic-client` | Q3a 决策；IQ-11（Ds Bit 负责注册） | Ds Bit 团队（注册）/ Owner（授权） | Admin API 核对 Client 属性（需授权后）；确认命名与用途注释 | `MISSING`；注册操作 `NOT_AUTHORIZED` |
| Client 协议/授权流开关 | 限定仅 Client Credentials | Confidential（Client authentication=true）、`Service accounts` 开启、`Standard flow` 关闭、`Direct access grants`（密码授权）关闭（本地合成测试 Client 已按 Service Accounts 配置） | Q3a / OAuth Client Credentials 规范；本地 `oauth2-configuration.md` | Ds Bit 运维 / 安全复核 | 核对 Client 配置 JSON；尝试密码授权应返回 `unsupported_grant_type`（后续授权测试） | 配置模板参考 `AVAILABLE`（测试 client 上）；正式 Client `MISSING` |
| Client Authenticator | `client_secret_basic` 支持 | Keycloak `Client Id and Secret`（`client-secret`）支持 HTTP Basic；本地 curl 文档示例用了 body 传参，正式 Client 需验证 Basic Header | Q3a（`client_secret_basic`） | Ds Bit 运维 / Morrishk 联调验证 | 后续授权后仅发 `Authorization: Basic`（不带 body secret）请求 Token，断言 HTTP 200 | 决策 `AVAILABLE`；正式 Client 验证 `NOT_AUTHORIZED` |
| Default / Optional Client Scopes 与 Full Scope Allowed | 决定 Token 中 `scope` 内容 | 本地合成 Client：`Full Scope Allowed = false`，Default 仅 `service_account`，Optional 为 `product.read` 与 `evidence.read`；请求 `scope=product.read` 时 token 仅含该 scope（KC-07） | 本地 `oauth2-configuration.md` / `KC-07` 证据 | Ds Bit 运维配置 / Ds Bit 负责人确认 scope 表 | 核对 Client 的 `default-client-scopes` 与 `optional-client-scopes` 列表；实测不同 `scope` 请求参数得到对应 token scope | 本地 `product.read` 配置 `AVAILABLE`；正式 Client 与完整 scope 表 `NEEDS_CONFIRMATION` |
| Audience Mapper | 保证 JWT `aud` 含 `dsbit-business-api` | 本地合成 Client 有 audience mapper `dsbit-audience` 写入 `aud=dsbit-business-api` 字符串（KC-07 实测通过） | Q10b（audience=`dsbit-business-api`） | Ds Bit 运维 / 安全 | 后续授权后核对 Token `aud`（Keycloak 常把 audience 写为数组或字符串，Q10d 两者均兼容） | 本地 `AVAILABLE`（测试 client）；正式 Client mapper 需随注册配置（`MISSING`） |
| 时钟同步（NTP）与偏移告警 | Q10d `CLOCK_SKEW_SECONDS = 0` 的前置基础 | 决策要求所有参与方 NTP 同步；建议偏移 >1s 告警、>5s 严重告警（告警阈值为建议值） | `20261224 决策` Q10d | 运维（AS、RS、Morrishk 三类主机） | 检查主机 chrony/ntp 同步状态与时钟偏移监控项（后续环境验收） | 方案明确；环境落实状态 `MISSING` / `NEEDS_CONFIRMATION` |
| 签名密钥（Realm Keys）与轮换 | RS256 私钥签名、公钥 JWKS 发布 | Keycloak 本地自动生成本地 Realm 密钥（KC-08 验证 JWKS 公钥匹配、无私钥字段泄露）；90 天轮换周期见 `OD-Q3A-02` D-04；Keycloak 环境下的轮换操作/双 key 保留方案未细化 | `OD-Q3A-02`（D-04，Hydra 背景需 Keycloak 适配确认）+ Q10d（90 天/24h 重叠建议） | Owner（最终批准）/ 安全（策略审计）/ 运维（执行） | JWKS 端点返回公钥无 `private`/`d` 参数；轮换演练验证旧 token 在保留窗口内可用（仅隔离环境授权后执行） | 本地密钥存在 `AVAILABLE`；正式轮换规程 `NEEDS_CONFIRMATION`；生产密钥操作 `NOT_AUTHORIZED` |
| 暴力破解防护与限流联动 | 防 Client secret 被爆破，也防 Client 重试风暴误触锁定 | 本地 realm 已开启暴力破解防护（验收报告 §2.2 披露）；阈值参数未摘录 | `DsBit-Keycloak-Local/docs/acceptance-report.md` §2.2 | Ds Bit 运维 / 安全 | 核对 Keycloak realm 暴力破解防护策略阈值；Client 压测重试模拟确认正常故障不触发永久锁死 | 开关事实 `AVAILABLE`；阈值与正式策略 `NEEDS_CONFIRMATION` |

---

## 3. Ds Bit Resource Server 侧配置项（供跨系统联调对齐，非 Morrishk 配置）

以下来自 `icpdf-extractor` 本地分支代码（`src/icpdf/api/config.py`、`jwt_verifier.py`），属于 Ds Bit RS 运行配置，Morrishk 团队**不直接设置**，但必须在联调前由 Ds Bit 确认已正确配置：

| RS 配置键 / 参数 | 作用与代码约束 | 当前已知情况 | 来源 | 责任方 | 验证方法（后续授权阶段） | 状态 |
|---|---|---|---|---|---|---|
| `ICPDF_PRODUCT_READ_ISSUER` | RS 校验 JWT `iss` 的期望值；派生 JWKS URL（`derive_jwks_url`） | 必填，空则启动报错 `ServerConfigError`；必须与 Keycloak 实际签发 `iss` 逐字一致 | `config.py` | Ds Bit 运维 | 比对配置值、Keycloak `issuer` 配置与 token `iss` 三者一致 | 本地联调预期值 `NEEDS_CONFIRMATION`（`127.0.0.1:8081` vs `localhost:8080`） |
| JWKS URL | RS 拉取公钥地址 | 由 issuer 推导为 `{issuer}/protocol/openid-connect/certs`（Q10d 一致） | `jwt_verifier.py` / Q10d | Ds Bit 运维 | 核对 RS 能连通该 URL（不跨主机重定向，3s 总 deadline） | 参数规则 `AVAILABLE`；跨机网络可达性 `NEEDS_CONFIRMATION` |
| RS 验签常量（算法/缓存/skew/deadline） | RS256、JWKS cache 60s、unknown kid cooldown 30s、3s 总 deadline（connect 2s/read 2s）、`CLOCK_SKEW_SECONDS=0.0`、RSA≥2048 | 代码常量已与 Q10d 数值一致；但仅在合成临时 JWKS server 下测试过，未与真实 Keycloak 实例联验 | `jwt_verifier.py`；`docs/WP03_PRODUCT_READ_LOCAL_E2E.md` | Ds Bit 后端负责人 | 后续获批阶段用本地 Keycloak 签发的真实 RS256 JWT 与 Keycloak JWKS 做端到端 RS 验签测试 | 代码 `AVAILABLE`（本地分支）；与 Keycloak 联验 `NOT_AUTHORIZED`（本工单）且未实施 |
| `ICPDF_PRODUCT_READ_HOST` / `ICPDF_PRODUCT_READ_PORT` | RS 服务监听地址与端口 | `HOST` 代码硬限制必须 `127.0.0.1`（非回环抛 `ServerConfigError`）；`PORT` 默认 `8000`（1–65535） | `config.py` | Ds Bit 运维 / Ds Bit 后端 | 非本机联调时由 Nginx/反代监听外部地址并转发到 `127.0.0.1:<port>`，需确认反代拓扑与端口不冲突 | `NEEDS_CONFIRMATION`（非本机暴露架构未定） |
| `ICPDF_PRODUCT_READ_DATABASE_URL` | RS 读取产品文档的 PostgreSQL 连接串 | 必填，经 `validate_database_url` 校验（拒绝远程主机/非 loopback，仅本地测试库 `icpdf_wp02_test`）；联调所需真实/合成数据集需 Ds Bit 准备 | `config.py`；`WP04_PRODUCT_READ_FUNCTIONAL_INTEGRATION.md` | Ds Bit 运维/后端 | 检查 Ds Bit 侧非生产库连接与只读权限（生产最小权限角色尚未建立，测试角色仍是表 owner） | 非生产联调数据源 `MISSING`（未准备共享测试实例） |
| `ICPDF_PRODUCT_READ_AUDIT_LOG` 与 D-15 审计 | RS 本地 JSONL 审计落盘路径；成功读取必须先写审计（`flush+fsync`）后返回产品数据 | 本地文件路径；审计写失败返回空体 500；字段白名单（含 `correlation_id`、`request_parameter_names:["document_id"]` 等，不含参数值/Token/document_id） | `audit.py` / `handlers.py` / `WP03` 文档 | Ds Bit 运维 / 安全 | 联调时核对日志文件可写、无敏感字段泄露，明确排障查询流程（CQ-16） | 本地代码 `AVAILABLE`；共享环境审计访问 `NEEDS_CONFIRMATION` |

---

## 4. 网络、DNS、TLS、白名单与 Secret 保管基础设施配置项

| 配置项 | 需要明确的内容 | 当前已知状态 | 来源 | 责任方 | 验证方法（后续授权阶段） | 当前状态 |
|---|---|---|---|---|---|---|
| DNS 记录 | `auth-dsbit.0668xgwl.com`、`staging.auth-dsbit.0668xgwl.com`、`api-dsbit.0668xgwl.com`、`staging.api-dsbit.0668xgwl.com` 的解析目标 IP | 均未确认解析记录；IQ-10 RQ-01 未答复（`<domain>` 与三环境入口、是否复用 G0 未解决） | Q10c R2 表；`WO_IQ10_IQ22_RQ_GAPS_AND_CONFLICTS.md` | 运维 / 安全 | `dig`/`Resolve-DnsName` 核对记录指向目标主机（后续） | `MISSING` / `NEEDS_CONFIRMATION`（IQ-10 OPEN） |
| TLS 证书 | 上述 HTTPS 域名的有效证书、证书链、续期责任人与到期监控 | 未提供证书材料（本地 Keycloak 为回环 HTTP 无 TLS） | Q10c（https URL）；IQ-10 RQ-09（DNS/TLS 责任人未定） | 运维 / 安全 | `curl -vI` / SSL 扫描验证证书链、SAN 与有效期（后续） | `MISSING`（责任人未确认） |
| 网络路径与防火墙 / IP 白名单 | Morrishk 后端出口 IP → Ds Bit AS（Token）与 API（业务）入口的双向放通策略 | IQ-22 总体 `OPEN`（`PARTIALLY_CONFIRMED` 仅指 G0 有白名单，生产拓扑未知）；IQ-22 建议 A（公网 HTTPS + IP 白名单 + 限流）未获书面确认；RQ-04/05/06 未答复 | `20261224 决策` IQ 核对；`WO_IQ10_IQ22_RQ_STATUS_RECOMMENDATION.md` | 运维 + 安全（书面确认） | 后续从 Morrishk 服务器白名单源 IP 测试 TCP 443 连通与 API 请求，非白名单 IP 测试拒绝 | `NOT_AUTHORIZED`（本阶段禁连）且方案 `NEEDS_CONFIRMATION`（未书面确认） |
| 出口到 AS 与 API 双域名的放通 | Client 需同时访问 Keycloak 域名（取 Token）与 API 域名（取数据），两者主机名不同 | `auth-dsbit...` 与 `api-dsbit...` 是不同域名，防火墙/ egress 代理若只放行 API 域名会导致取 Token 失败 | 域名表（Q10c R2） | 运维 / Morrishk 运维配合 | 后续核对出站 ACL 同时覆盖两个域名 443 端口 | `NEEDS_CONFIRMATION` |
| Secret 存储介质（Morrishk 侧） | 生产/预发 `client_secret` 存放在哪里（环境变量注入、加密 Secret 文件、KMS/Vault 等）、谁能读、如何轮换同步 | 未定（IQ-11 保管要求 `OPEN`；Q5“无认证存储授权”在 2026-12-22 IQ 台账注记中仍被提及，需 Owner 明确 Morrishk Client 侧配置存储授权边界） | IQ-11 裁定记录；IQ-21 附加限制 | Owner + 安全 + 运维 | 检查介质 ACL、Git 历史扫描、镜像扫描无 secret；备份与恢复测试不含明文 secret 泄露 | `NEEDS_CONFIRMATION`；具体操作 `NOT_AUTHORIZED` |
| 本地 Secret 文件参考（仅记录机制，不读内容） | 本地 Keycloak 部署 Secret 文件位于仓库外且 ACL 受限 | 已知路径 `F:\DsBit-Keycloak\secrets\local-secrets.env`（本工单**未读取**）；KC-12 文档披露其 ACL 仅 `SYSTEM` 与 `Administrator` 完全控制，且仓库与日志敏感扫描 0 命中 | `DsBit-Keycloak-Local` `deployment.md` §6、`acceptance-report.md` KC-12 | Ds Bit 运维 / 安全 | 本工单不验证；后续授权审计时仅核对 ACL 列表不打印文件内容 | 机制已知；内容读取 `NOT_AUTHORIZED` |
| 日志与告警基础设施 | Client 侧审计 JSONL 路径/轮转/磁盘配额/保留期，上游 503/401/403(a) 告警通道，跨系统 `correlation_id` 查询机制 | Morrishk 当前日志写 `@runtime/logs/api-audit.jsonl`（本地文件模式与内存测试模式已有）；生产日志集中收集、轮转、告警接收人未配置 | `config/api.php` / `ProviderErrorMapper` | Morrishk 运维 / Ds Bit 运维（RS 侧） | 验证错误路径只写 9 字段白名单、日志轮转不丢关键字段、告警触达测试联系人 | 本地日志代码 `AVAILABLE`；生产运维闭环 `MISSING` |

---

## 5. 配置资源汇总与下一步建议

1. **可直接确认的非秘密基线参数（决策级 `AVAILABLE`）**：`grant_type=client_credentials`、认证方式 `client_secret_basic`、realm/audience/issuer 后缀均为 `dsbit-business-api`、scope `product.read` 字符串、RS256 / `CLOCK_SKEW_SECONDS=0`（RS 侧）与已签署 TTL 300s（Q2a）。
2. **有明确数值/域名但因前置条件或本地偏差而需书面收敛的参数（`NEEDS_CONFIRMATION`）**：
   - Q10c 三环境域名表（前置条件 IQ-10/IQ-22 书面确认未齐）；
   - 本地 Keycloak 实际 Issuer（`http://127.0.0.1:8081/...` vs R2 `localhost:8080`）与 TTL（实测 270s vs 签署 300s）、文档 `skew=30s` 表述 vs Q10d `skew=0`；
   - Token Endpoint URL 路径（Keycloak OIDC `/protocol/openid-connect/token` vs 候选 `POST /oauth/token`）与 API 路由前缀（`/product/read/...` vs `/api/v1`）；
   - 完整 scope 表（`product.*.read` 系列 vs `evidence.read`）、Token 缓存 leeway 秒数、超时预算配比。
3. **尚不存在的资源（`MISSING`）**：
   - 为 Morrishk 正式注册的 `morrishk-local` / `morrishk-staging` / `morrishk-prod` Clients；
   - 预发与生产环境独立的 Keycloak 实例、独立认证数据库、签名密钥、TLS 证书与 DNS 记录；
   - 已部署并可被 Morrishk 访问的非生产 Ds Bit RS 实例（含非回环监听/反代配置与非生产测试数据集）。
4. **明确未获授权的事项（`NOT_AUTHORIZED`）**：
   - 读取/申请/创建/分发/使用任何 `client_secret` 或其他真实凭证；
   - 连接或修改任何 Keycloak 实例、获取 Token、做 JWT 验签联调；
   - 连接任何非本机或外部网络服务、部署 Ds Bit RS 或 Morrishk 生产配置。
