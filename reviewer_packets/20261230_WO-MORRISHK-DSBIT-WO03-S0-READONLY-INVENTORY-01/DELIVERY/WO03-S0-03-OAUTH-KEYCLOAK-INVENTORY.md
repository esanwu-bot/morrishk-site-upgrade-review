# WO03-S0-03 — OAuth / Keycloak 只读盘点

| 字段 | 内容 |
|---|---|
| 文档编号 | `WO03-S0-03-OAUTH-KEYCLOAK-INVENTORY.md` |
| 执行工单 | `WO-MORRISHK-DSBIT-WO03-S0`（只读技术盘点） |
| 授权状态 | `OWNER_AUTHORIZED_LIMITED_SCOPE`（仅 S0；OAuth/Keycloak 配置变更仍 `NOT_GRANTED`） |
| 判断基准 | Business API v1 R03 @ `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39`（D-07/D-08/D-14/F-03） |
| 检查日期 | 2026-12-30（Asia/Shanghai） |
| 检查环境 | Windows 本地 PC；Ds Bit 源码 @ `a97fda181a38a502976a3ec544e56c78bbaff1d2`；Morrishk foundation @ `058d4c3111a7a7820ddec56d02197d5f1cdfab78`；只读配置与源码、端口/端点可达性检查 |
| 凭据保护 | 本报告不记录任何 Client Secret、密码、私钥、Token、Cookie 或完整连接串；仅记录配置项是否存在、用途与脱敏信息 |

## 1. 检查范围与方法

- 只读检索源码/配置模板中的 OAuth/OIDC/JWT 相关项：`src/icpdf/api/{auth.py,jwt_verifier.py,config.py,server.py}`、`.env.example`、`admin/src/dsbit_admin/{auth.py,config.py}`，Morrishk `config/{api.php,admin-api.php}`、`tools/admin-api/admin-api.env.example`。
- 只读网络探测：`http://127.0.0.1:8081/realms/dsbit-business-api/.well-known/openid-configuration`，3 秒超时、不跟随重定向；检查常见 Keycloak 本地目录 `D:\keycloak`、`C:\keycloak`、`E:\keycloak`、`C:\Users\Administrator\keycloak`。
- 只读端口监听检查：`Get-NetTCPConnection -State Listen`（5432、8081、8080、8090、8000）。
- 未读取、未导出任何 Secret 值；未调用 token endpoint，未创建/修改 Realm、Client、Scope、Audience、ACL 或 allowlist。

## 2. Keycloak 运行态盘点结果

| 项目 | 结果 | 状态 |
|---|---|---|
| 本地 Keycloak 服务 | `127.0.0.1:8081` 端口无监听；发现端点连接被拒绝（`目标计算机积极拒绝`） | `BLOCKED` / `NOT_TESTED` |
| 常见本地部署目录 | 4 个候选路径均不存在 | 未发现可盘点本地安装 |
| Keycloak Realm 实际清单 | 无运行态可查询 | `NOT_VERIFIED` |
| Client 实际清单/属性 | 无运行态可查询 | `NOT_VERIFIED` |
| Scope/Audience 实际映射 | 仅能从源码/配置模板确认预期值，无法核验 Realm 配置 | `NOT_VERIFIED` |
| Token 实际 claims 样本 | 未获取真实或测试 Token | `NOT_TESTED` |
| 其他环境（生产/预发）Keycloak | 未连接、未探测、未验证 | `NOT_VERIFIED` |

结论：本地实际 Keycloak 环境、Realm、Client 清单无法在 S0 证明，必须标记 `BLOCKED`；不得以源码常量臆测为“已配置”。以下仅为静态源码证据。

## 3. 静态配置与调用链

### 3.1 Ds Bit Business API v4（资源服务器侧）

| 配置项 | 静态值/位置 | 说明 |
|---|---|---|
| Issuer | 环境变量 `ICPDF_PRODUCT_READ_ISSUER`（`config.py:12,40-46`） | 必填；去除尾部 `/`；`derive_jwks_url()` 派生 JWKS 地址；示例模板给出 `https://auth-dsbit.0668xgwl.com/realms/dsbit-business-api` 和 `http://localhost:8080/realms/dsbit-business-api`（仅注释示例，非生效值） |
| JWKS URL | `derive_jwks_url(issuer)` + `/protocol/openid-connect/certs`（`jwt_verifier.py:43`） | 不接受 token 自带 `jku/x5u/x5c`；60s 缓存、30s 冷却、单飞、3s 总超时、禁重定向 |
| Algorithm | RS256；RSA ≥2048；`kty=RSA,use=sig`（`jwt_verifier.py:33,1-13`） | 固定 |
| Audience | 常量 `dsbit-business-api`（`jwt_verifier.py:34,381-390`） | 字符串精确或列表包含；与 Realm 同名常量 `REALM="dsbit-business-api"`（`auth.py:45`） |
| Client 身份 | `azp` 必填、去空白非空；`VerifiedCaller.client_id=azp`（`jwt_verifier.py:413-425`） | 无服务端 allowlist、无用途字段 |
| Scope 声明 | `scope` 可选空格分隔字符串；缺失=空集合（`jwt_verifier.py:417-423`） | 当前唯一必需 Scope `product.read` |
| Token 生命周期 | `iat<=now<exp`；`exp-iat<=300s`；`nbf`（若存在）`<=now`；0 skew（`jwt_verifier.py:392-411`） | 与 D-08 建议 TTL ≤300s 一致 |
| 403(a) challenge | `Bearer realm="dsbit-business-api", error="insufficient_scope", error_description="The access token lacks the required scope.", scope="product.read"`（`auth.py:65-68`） | 仅 v4 Scope |
| 环境变量 | `ICPDF_PRODUCT_READ_ISSUER`、`ICPDF_PRODUCT_READ_DATABASE_URL`、`ICPDF_PRODUCT_READ_AUDIT_LOG`、`ICPDF_PRODUCT_READ_HOST`（强制 `127.0.0.1`）、`ICPDF_PRODUCT_READ_PORT`（默认 8000）（`config.py`、`.env.example`） | `.env.example` 全部为空/本地示例，无真实密钥 |
| 凭据来源 | 资源服务器不持 Client Secret；仅校验 Bearer JWT 公钥 | 符合资源服务器边界 |

当前环境变量 `ICPDF_PRODUCT_READ_ISSUER` 未在本次 shell 中确认设置；`.env.example` 仅是模板，不能视为实际生效配置。

### 3.2 Ds Bit Admin 认证（当前非真实 Keycloak）

| 配置项 | 静态值/位置 | 说明 |
|---|---|---|
| OIDC issuer | `https://dsbit-admin-oidc.local.invalid/realms/dsbit-admin`（`admin/config.py:20`） | `.invalid` 保留域名，本地模拟器，不访问真实 issuer |
| Client ID | `dsbit-admin-local-client`（`config.py:21`） | 非 Keycloak 实际 Client |
| Redirect URI | `http://127.0.0.1:8090/api/auth/oidc/callback`（`config.py:22`） | 本地 Admin 回调 |
| Scopes | `("openid","profile")`（`config.py:23`） | 与 Business API scope 无关 |
| MFA | `mfa_required_claim=True`；本地模拟 `mfa_verified=True`（`auth.py:73-74,125-130`） | 本地 HMAC 临时签名；非 RS256/JWKS |
| 会话策略 | absolute 3600s、idle 900s、最多 2 并发会话、5 次失败锁定 300s（`config.py:40-44`） | 面向 Admin 用户登录 |
| 真实 Keycloak Client | 无静态证据 | `NOT_VERIFIED`；不得把它当 BFF Client Credentials 配置 |

### 3.3 Morrishk 前台 BFF（当前）

| 项目 | 现状 | 证据 |
|---|---|---|
| 到 Ds Bit 的出站 HTTP 调用 | 无真实实现；`DisabledDsBitProductProvider` 零 I/O 抛 `ProviderConfigException` | `service/dsbit/DisabledDsBitProductProvider.php` |
| 服务端 OAuth Client / Token endpoint 配置 | 未发现任何 `client_id`/`client_secret`/token URL/Scope 配置项 | `config/api.php` 仅有 `PRODUCT_DATA_PROVIDER`、`MOCK_SCENARIO`、`DSBIT_PRODUCT_READ_ENABLED`；`.env.example` 无 Ds Bit OAuth 项 |
| 服务端凭据管理 | 当前无 Ds Bit 凭据；仅本地 Mock/合成模式 | `ProductServiceFactory.php` 默认 `mock`，非 mock 或开关 true 时 `providerBlocked=true` fail-closed |
| Provider 端口 | 仅 `DsBitProductProvider::readByDocumentId(string)`（v4 单文档语义） | `service/dsbit/DsBitProductProvider.php` |

### 3.4 Morrishk Admin BFF（当前）

| 项目 | 现状 | 证据 |
|---|---|---|
| 形态 | Yii2 独立 `/api/admin`，基于服务端 Session Cookie（`MORRISHK_ADMIN_SESSID`）+ CSRF，管理员白名单环境变量 | `config/admin-api.php:8-16,79-136` |
| OAuth Client | 无服务端 OAuth Client 身份；无 Client Credentials 实现 | `config/admin-api.php`、`tools/admin-api/admin-api.env.example` |
| 到 Ds Bit 调用 | 未发现 | 同上 |
| 历史版本查看 | 未实现 | 无 `include_history` 或 Ds Bit 调用代码 |

## 4. Client、Scope、Audience、Issuer 映射表

| 调用方 | 预期/现状 Client 身份 | Token 来源/认证 | 预期 Audience | Issuer 来源 | Scope |
|---|---|---|---|---|---|
| Ds Bit Business API v4 调用方（现状） | 由 Token `azp` 提供，服务端不固定 Client 名单 | 外部 OAuth Client Credentials（仓库外） | `dsbit-business-api`（常量） | `ICPDF_PRODUCT_READ_ISSUER`（运行期，实际值未验证） | `product.read` |
| Morrishk 前台 BFF（目标 R03） | 尚未配置；要求按环境/用途独立 Client，不能复用 Admin Client | 目标：服务端 Client Credentials，`client_secret_basic` 仅 token endpoint，Secret 服务端保存 | 目标：`dsbit-business-api` | 目标：R03/部署配置（未授权配置） | 目标：`product.catalog.read`、`product.document.read`（按端点） |
| Morrishk Admin BFF（目标 R03） | 尚未配置；要求独立、可识别 Admin BFF Client，并登记服务端 allowlist | 目标：服务端 Client Credentials；仅该身份可 `include_history=true` | 目标：`dsbit-business-api` | 同上 | 目标：`product.document.read`（含历史用途判定） |
| 浏览器 | 不直连 Ds Bit，不持有 Secret/Token | — | — | — | — |
| Ds Bit Admin SPA/后台（现状） | 本地 `dsbit-admin-local-client` 模拟 OIDC，非 Keycloak | HMAC 本地模拟 Token + Session | `dsbit-admin-local-client` | `.invalid` | `openid profile`（非 API Scope） |

## 5. F-03 可实现性分析

F-03 要求：`include_history=true` 仅限服务端 allowlist 登记的独立 Admin BFF Client；只信签名验证后的 Token Client 身份；前台 BFF 复用 Admin Client 时不得授予历史权限，必须 fail-closed；Token 缺少可验证 Client 身份 claim 按 401 `INVALID_TOKEN`，有效但非 Admin 用途按 403(b) `FORBIDDEN`（无 challenge）。

| 能力 | 现状 | 可实现性结论 |
|---|---|---|
| 从已验签 Token 取 Client 身份 | 已有 `azp` 必填并映射 `VerifiedCaller.client_id` | **可复用**；但需确认 Keycloak 实际 Token 的 `azp` 值在目标 Realm/Client 配置下存在且稳定；当前无法验证实际 Token（`NOT_TESTED`） |
| 服务端 allowlist | 无 | **需新增**：在 Ds Bit v1 鉴权层维护只读静态 allowlist（Client ID → `admin_bff`/`frontend_bff` 用途），按环境注入；不在请求参数/浏览器角色取信 |
| 区分前台/Admin Client | 无 Client 注册与用途映射 | **需新增**；Keycloak 侧需两个独立 Client（或至少可证明独立身份的两个 Client ID），S3 授权后才能创建/修改 |
| 前台 `include_history=true` → 403(b) | 无该路由/参数 | **需在 v1 实现**：通过验签 Client 用途判定，非 Admin 返回无 challenge 403；不可泄露历史存在性 |
| 共用 Client fail-closed | 无 | **可实现**：若仅配置一个 Client 或 allowlist 无法证明独立 Admin 身份，对 `include_history=true` 一律拒绝（403(b) 或启动配置失败），不授予历史 |
| 缺 Client 身份 claim → 401 | v4 已有 `missing_azp`→401 `INVALID_TOKEN` | **可复用**；v1 需保持同一行为 |
| Admin BFF 独立 Client 实际存在 | 运行态 Keycloak 不可达，无 Client 清单 | `BLOCKED/NOT_VERIFIED`；S0 无法证明已满足，需在 S3 前/中验证 |

**结论**：在协议与代码层面 F-03 可实现，且 `azp` 基础验证已存在；但当前没有任何服务端 allowlist、Admin BFF OAuth Client 或可验证的 Keycloak 运行态配置，因此“F-03 已具备实施条件”只能判定为 `NOT_IMPLEMENTED` / `BLOCKED（运行态验证）`，不能写成已满足。

## 6. 现有认证失败、Scope 不足与对象不可见行为

| 场景 | v4 现状 | 证据 |
|---|---|---|
| 缺 Authorization / 非 Bearer / 形状错误 | 400 `INVALID_REQUEST` 或 401 `MISSING_CREDENTIALS`，JSON envelope + `correlation_id` | `handlers.py:582-615`、`auth.py:classify_auth_request` |
| JWT 签名/issuer/audience/过期/azp 缺失 | 401 `INVALID_TOKEN`，带标准 challenge，JSON envelope | `handlers.py:621-637`、`jwt_verifier.py:376-425` |
| 缺 `product.read` | 403(a) `FORBIDDEN` + `insufficient_scope` challenge（scope=product.read） | `handlers.py:683-705` |
| 文档不存在/不可见 | 403(b) `FORBIDDEN`，无 challenge；与无权响应体一致 | `handlers.py:707-730` |
| 内部异常/JWKS 不可用/审计写入失败 | 500 空 body；无 envelope/correlation_id | `handlers.py:300-316, 732-772` |
| 路由不存在 | FastAPI 默认 404，未统一 envelope | 无自定义 404 handler |
| v1 新 Scope/历史视图 | 未实现 | 无相关代码 |

## 7. 未来可能需要的配置/变更清单（仅清单，S0 不执行）

> 以下均需 S3 独立授权；不得在 S0 直接创建/修改 Keycloak 或环境变量。

1. 在目标 Keycloak Realm（预期 `dsbit-business-api`，实际需先验证）中登记/确认两个 Morrishk 服务端 Client：
   - 前台 BFF Client：仅可获取 `product.catalog.read`、`product.document.read`；不授予历史视图用途；
   - Admin BFF Client：独立 Client ID，登记为管理员历史查看用途；允许 `product.document.read`；不得用于前台。
2. 为两个 Client 配置 Client Credentials、服务端 Secret 轮换、Token TTL ≤300s、Audience mapper 使 `aud` 精确包含 `dsbit-business-api`、`azp` 稳定输出；确认 `scope` claim 精确包含目标 Scope，不支持通配。
3. 在 Ds Bit v1 服务配置注入服务端 allowlist（只读配置，不从前端传入），至少映射 `client_id -> purpose`；配置项存在性/格式校验和 fail-closed 启动检查。
4. 若将来存在多环境，按环境隔离 Client（本地/测试/生产不得共用 Secret 或 Client）。
5. 配置 v1 资源服务器 issuer/JWKS（若与 v4 共用同一 issuer 或独立 issuer，需合同/实施设计明确；R03 只要求 audience `dsbit-business-api` 与精确 issuer 验证）。
6. 运行态验证：真实测试 Client Credentials 取 Token，检查 `iss/aud/azp/scope/exp`，验证前台/Admin 历史权限矩阵及 401/403(a)/403(b)；当前为 `NOT_TESTED`。

## 8. 结论

- 可静态确认的仅有一套 v4 资源服务器 JWT 校验配置和一套本地模拟 Admin OIDC 配置；**没有真实 Keycloak Realm/Client/Scope 运行态证据**，本地 8081 不可达，实际 Keycloak 盘点为 `BLOCKED`。
- Morrishk 前台/Admin BFF 当前均无 OAuth Client Credentials 实现，也无 Secret/Token 管理配置。
- F-03 在代码上可基于现有 `azp` 验证扩展实现，但独立 Admin Client、allowlist、Scope 配置与运行态证明均缺失；S0 不修改、不配置、不触发发布或重启。
