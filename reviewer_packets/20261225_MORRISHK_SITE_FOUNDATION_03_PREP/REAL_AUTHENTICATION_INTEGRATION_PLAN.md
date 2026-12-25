# WP-04 真实服务认证接入方案（REAL_AUTHENTICATION_INTEGRATION_PLAN）

| 项 | 值 |
|---|---|
| 所属工单 | `WO-MORRISHK-SITE-FOUNDATION-03`（Owner 本人 2026-12-25 批准，方案 A，仅本地准备，暂不 push） |
| 固定站点基线 | `morrishk-site` `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`（`OWNER_ACCEPTED` / `PASS_WITH_DISCLOSURE`） |
| 方案性质 | **仅方案设计**：整理认证流程、参数、责任边界、环境隔离与配置要求。**本工单不填写任何真实 Secret，不请求或生成真实凭证，不连接或修改任何 Keycloak 实例，不执行 Token 获取或 JWT 实际验证。** |
| 状态边界 | `INTEGRATION_PREPARATION_DELIVERED`。不代表 `REAL_AUTHENTICATION_CONFIGURED`、`REAL_PROVIDER_IMPLEMENTATION_AUTHORIZED` 或 `REAL_SERVICE_CONNECTED` |

---

## 1. 职责铁律：OAuth Client 侧（Morrishk）vs Resource Server 侧（Ds Bit，Q10d）

真实接入最容易出错的治理错误，是把 RS 侧（Q10d）验签参数当成 Morrishk 自己要实现的 JWT 验签逻辑，或反之。本方案严格按以下三角职责划分：

```text
┌──────────────────────────────┐
│ Morrishk 后端 /api/v1        │  OAuth Client（confidential client）
│ ProductViewRepository /      │  - Client Credentials grant
│ HttpDsBitProductProvider     │  - client_secret_basic 向 AS 取 Token
│ TokenProvider（缓存+单飞）    │  - 请求 API 时带 Authorization: Bearer <JWT>
└───────┬──────────────────────┘
        │ ① 获取 Token（client_credentials）
        ▼
┌──────────────────────────────┐
│ Keycloak（Authorization      │  AS（Q3a 已决：自托管开源 Keycloak）
│ Server，AS）                 │  - 校验 client_id / client_secret
│ Realm: dsbit-business-api    │  - 签发 RS256 JWT（TTL、scope、aud 由 Realm/Client 配置与 Q2a/Q3a 决定）
└───────┬──────────────────────┘  - JWKS 发布公钥（kid）
        │                        │
        │ ② 携带 Bearer JWT      │ ③ 获取 JWKS 公钥（仅 RS 与 Keycloak 之间或经内网代理）
        ▼                        ▼
┌───────────────────────────────────────────────────────────┐
│ Ds Bit Business API / product.read（Resource Server，RS）  │
│ - Q10d 验签职责全部在这里：RS256、kid、JWKS URL/缓存/deadline/ │
│   未知 kid 冷却、iss 逐字匹配、aud、exp/iat、skew=0、scope、azp│
│ - 校验顺序：L1 认证 → L2 scope（product.read 等）→ L3 资源层    │
└───────────────────────────────────────────────────────────┘
```

| 关注点 | Morrishk 侧（OAuth Client）**做**什么 | Morrishk 侧**不做**什么（越界红线） |
|---|---|---|
| 凭证 | 安全持有本环境专用的 `client_id` / `client_secret`，按 `client_secret_basic` 请求 Token | 不把 `client_secret` 发给 Resource API（API 只收 Bearer access_token）；不把 secret 放 query/URL/日志/前端 |
| Token 获取与缓存 | 按 `expires_in` 减本地安全提前量缓存 Token；用单调时钟记录过期；并发单飞刷新；401 时按受控策略单次重取 | 不依赖 RS 的时钟偏差容忍（Q10d `CLOCK_SKEW_SECONDS = 0`）；不跨环境共用 Token 缓存；不在 Token 过期后盲目无限重取 |
| JWT 处理 | 把 JWT 当作不透明 Bearer 凭证传递；可从 base64 中段**只读解析 `exp`**（不验签）用于本地过期判断（更稳妥做法是用响应 `expires_in` + 本地单调时钟，解析 `exp` 仅作交叉检查） | **不做本地 JWT 签名验签来替代 RS 校验**（Morrishk 是调用方不是 RS，自己验签不能让自己获得调用权限，反而增加密钥/JWKS 依赖与攻击面）；**不持有签名私钥**；不使用 `jku`/`x5u` 头 |
| `aud` / `iss` / `scope` | 正确配置本环境的 `issuer`（决定 Token Endpoint）与所需 `scope` 请求参数；`aud` 必须是 `dsbit-business-api` 由 AS audience mapper 与 RS 保证 | Morrishk 不需要为自己配置 JWKS 缓存 TTL 60s、未知 `kid` 冷却 30s、3s JWKS deadline——**这些全部是 Ds Bit RS（Q10d）的参数**；Morrishk 只需知道它们会影响“密钥轮换/依赖故障时上游返回什么错误” |
| RS 侧（Ds Bit）职责边界 | 按 v4 / 最终契约处理 RS 返回的 200 / 400 / 401 / 403(a)/(b) / 429 / 5xx（含空体 500） | 不要求 RS 为迁就 Client 而改变已签署的 Q10d 参数（除非走正式 Owner 变更决策） |

> 身份可观测性关联：RS 校验通过后从 JWT 的 `azp` 提取调用方身份（`jwt_verifier.py` 中 `VerifiedCaller(client_id=azp, ...)`，v4 §3.3“可信调用方：只有认证成功后得到的 client_id 才能当作可信调用方身份”）。因此 Client 的 `client_id` 命名与注册必须规范且环境隔离（见 §3）。

---

## 2. OAuth 2.0 Client Credentials 接入流程（Morrishk Client 侧设计）

### 2.1 流程步骤与参数要求

1. **读取配置**：从服务端受控配置读取 `client_id`、`client_secret`（从 Secret 存储引用注入，不硬编码）、`token_endpoint`（或 `issuer` + OIDC 标准相对路径）、目标 `scope` 列表。配置缺失或环境组合非法时，fail-closed 抛 `ProviderConfigException`（不尝试用 Mock token 或空 secret 发请求）。
2. **Token Endpoint 地址**：
   - 自托管 Keycloak 的 OIDC Token 端点标准路径为 **`{issuer}/protocol/openid-connect/token`**。
   - 也可以通过 `{issuer}/.well-known/openid-configuration` 读取 `token_endpoint` 和 `jwks_uri`，但需注意：①每次冷启动做 discovery 增加外部依赖与失败点；②discovery 文档中的 `issuer` 必须与配置的 `issuer` 逐字一致；③本工单**未连接任何端点验证 discovery**，实际部署时建议将 discovery 结果或固定 URL 作为经运维确认的配置项，并校验它与预期 issuer 一致（具体方式列入 `AUTH_CONFIGURATION_RESOURCE_MATRIX.md` 待确认项）。
   - **注意候选 v1 的 `POST /oauth/token`（相对 `/api/v1`）与 Keycloak OIDC 路径不同**：按 Q3a 选定 Keycloak 后，应使用 Keycloak 的 OIDC Token Endpoint（见 `CONTRACT_OPEN_QUESTIONS.md` CQ-19 待 Ds Bit 最终书面确认是直接连 Keycloak 还是有 API 网关代理路径）。
3. **客户端认证方式 `client_secret_basic`（Q3a 决策约束）**：
   - 请求头：`Authorization: Basic <base64(...)`。
   - 编码细节（RFC 6749 §2.3.1）：在拼接 `client_id + ":" + client_secret` 之前，应分别对 `client_id` 和 `client_secret` 做 `application/x-www-form-urlencoded` 编码（即 RFC 6749 Appendix B 规则），再整体 Base64。很多 Keycloak 自动生成的 secret 是 UUID 纯 ASCII（不含 `:` 或 `%`），不会触发差异；但若使用含特殊字符的 secret，未做 urlencode 会导致 `invalid_client` 401。实现应遵循 RFC 6749 §2.3.1，并在联调测试覆盖。
   - 请求 body（`Content-Type: application/x-www-form-urlencoded`）：`grant_type=client_credentials`（若请求特定 scope，附加 `scope=product.read` 等，多个 scope 以空格 `%20` 分隔）。
   - **禁止事项**：严禁把 `client_secret` 放在 URL query 参数里；严禁沿用本地测试文档 curl 示例中的 `-d client_id=... -d client_secret=...`（POST body `client_secret_post` 方式）作为生产默认，因为 Q3a 已指定 `client_secret_basic`。
4. **Keycloak Client 侧前提配置（由 Ds Bit/运维在 AS 侧配置，Client 实施前核对）**：
   - `Client authentication`（Confidential）开启；`Authentication method`（Client Authenticator）支持 `Client Id and Secret`（Keycloak 的 `client-secret` 认证器原生支持 Basic header 与 POST body，需确认 Basic 可用）。
   - `Standard flow` 关闭（纯机器对机器，不跳转浏览器登录）、`Direct access grants` 关闭（禁止密码模式）、`Service accounts roles` / `Service account` 开启（Client Credentials 必需）。
   - `Full Scope Allowed` = `false`（最小权限，本地合成测试 Client 即为此配置）；通过 Default Client Scopes 或 Optional Client Scopes 精确授予所需 scope（见 §5 关于 Keycloak Optional scope 必须显式请求的实证结论）。
5. **Token 响应处理与本地缓存**：
   - 成功：HTTP 200，JSON `{access_token, token_type: "Bearer", expires_in: <秒>, scope: "<空格分隔>", ...}`（`TokenResponse` 候选 required 为 `access_token, token_type, expires_in, scope`，Keycloak 亦返回这些字段）。必须校验 `token_type`（大小写不敏感，Keycloak 返回 `"Bearer"`）与 `expires_in > 0`。
   - 本地过期时间计算：`expires_at_mono = monotonic_now() + expires_in`，**不使用服务器墙钟 `time()` 做跨进程/跨主机比较基准**（同一进程内用 `hrtime(true)` 单调时钟；若缓存于外部存储需用绝对过期时间+安全余量并考虑时钟同步）。
   - 提前刷新余量（refresh leeway）：建议在 `expires_in` 基础上预留提前量（例如提前 30s 视为过期；具体秒数作为配置项，需小于 TTL），确保业务请求发出时 Token 在上游 RS 仍有充足剩余寿命，**不依赖 RS 的 `skew` 容忍（Q10d `CLOCK_SKEW_SECONDS = 0`）**。
   - 单飞获取 Token：多并发请求同时发现 Token 过期时，由单一 owner 获取 Token，其他请求短暂等待（受外层 `ProviderCallBudget` 约束），避免瞬间并发冲击 Token 端点或触发 Keycloak 暴力破解/防滥用机制。
   - 内存优先：Token 缓存优先放 PHP 进程内内存（静态属性/APCu 视 SAPI 而定）或带访问控制的本地缓存，**不写入 web 可访问目录、不进 Git、不进 JSONL 审计日志、不写明文到跨主机共享且未加密的存储**。
6. **发起业务请求**：`GET <confirmed_upstream_url>`，Header 仅携带 `Authorization: Bearer <token>`（及经确认的关联头）。**不携带 `client_id`/`client_secret` query 参数**（v4 §2.6 对 query token 直接 400）。

---

## 3. Keycloak 环境划分与配置边界（Q3a 已签署决策）

依据 `OWNER_DECISION_Q3A_Q10C_Q10D_20261224.md`：

- `Q3a = OWNER_DECIDED`：采用**自托管开源 Keycloak**。
- **三环境严格独立**：
  - 生产（prod）、预发（staging）、本地（local）各自使用**独立的 Keycloak 实例 + 独立的认证数据库**（H2 仅限本地开发；预发/生产数据库类型与持久化/备份方案由运维确定，需确认高可用与备份策略）。
  - **仅 realm 名称不同不算环境隔离**；不同环境**不得共享 Client 注册，不得共享签名密钥**。
- Realm：`dsbit-business-api`（与 Q10a `realm = dsbit-business-api`、Q10b `audience = dsbit-business-api` 对齐）。
- 客户端命名规划（Q3a 决策约束表）：`morrishk-prod`、`morrishk-staging`、`morrishk-local`；认证方式 **`client_secret_basic`**。
- **重要区别——本地合成测试 Client 不是 Morrishk 正式身份**：
  - 本地部署交付中实测使用的是合成测试 Client **`dsbit-local-synthetic-client`**（`client-secret` 类型，Access Token Lifespan 属性 `270s`，audience mapper `dsbit-audience` 写 `aud = dsbit-business-api` 字符串，Optional scopes 为 `product.read` 与 `evidence.read`）。
  - 它的用途是验证本地 Keycloak 部署本身（KC-01～KC-14）；Morrishk 真实接入 Client **不应长期复用**这个通用合成测试 Client，而应按 IQ-11（Ds Bit 团队负责 OAuth 客户端注册）正式注册属于 Morrishk 的专用 Client（本地对应 `morrishk-local` 规划名），单独授权、单独轮换、单独禁用。

---

## 4. Issuer、Audience、Token Endpoint、JWKS Endpoint 参数与已知偏差

### 4.1 参数对照表（已签署 R2 决策 vs 本地实际部署 vs 早期候选简报）

| 参数 | prod（R2 签署表） | staging（R2 签署表） | 本地（R2 签署表 vs 本地实际部署） | 早期候选简报 I-1 / B-2（**非已签署决定**） |
|---|---|---|---|---|
| API Base URL（Q10c R2） | `https://api-dsbit.0668xgwl.com` | `https://staging.api-dsbit.0668xgwl.com` | R2：`http://localhost:8000` | 简报另有 `dsb` / 域名占位符方案（IQ-10 B 等，见 CQ-03） |
| Issuer（Q10c R2） | `https://auth-dsbit.0668xgwl.com/realms/dsbit-business-api` | `https://staging.auth-dsbit.0668xgwl.com/realms/dsbit-business-api` | R2：`http://localhost:8080/realms/dsbit-business-api`<br>**本地实际部署**：`http://127.0.0.1:8081/realms/dsbit-business-api` | 简报 I-1 候选：`prod=auth.dsbit...`、`staging=auth-staging.dsbit...`、`dev=auth-dev.dsbit.0668xgwl.com`（本地交付文档误称其为“Q10c 已决 dev Issuer”，实非 R2 签署值） |
| Realm | `dsbit-business-api` | `dsbit-business-api` | `dsbit-business-api`（本地实测已建） | 同 |
| Audience (`aud`) | `dsbit-business-api` | `dsbit-business-api` | `dsbit-business-api`（本地 KC-07 实测为字符串 `dsbit-business-api`） | 同 |
| Token Endpoint（OIDC 标准推导） | `https://auth-dsbit.0668xgwl.com/realms/dsbit-business-api/protocol/openid-connect/token` | `https://staging.auth-dsbit.0668xgwl.com/realms/dsbit-business-api/protocol/openid-connect/token` | 本地实际：`http://127.0.0.1:8081/realms/dsbit-business-api/protocol/openid-connect/token` | 候选 v1 另写 `POST /oauth/token`（见 CQ-19） |
| JWKS Endpoint（Q10d） | `{issuer}/protocol/openid-connect/certs`（**RS 侧**使用；Morrishk Client 不验签无需调 JWKS） | 同左 | 本地实测 Discovery 的 `jwks_uri` 返回 200，且 Token `kid` 与 JWKS 公钥匹配（KC-08） | 同路径 |
| 客户端命名 / 认证 | 规划 `morrishk-prod` / `client_secret_basic`（尚未注册） | 规划 `morrishk-staging` / `client_secret_basic`（尚未注册） | Q3a 规划 `morrishk-local`；本地已部署的是测试用 `dsbit-local-synthetic-client` | 本地 curl 示例使用 POST body 传 `client_id`/`client_secret` |
| Access Token TTL | **300s**（Q2a 已登记子项） | **300s** | Q2a 签署 **300s**；**本地实际配置并实测 `exp-iat = 270`**（Realm `accessTokenLifespan=270` + Client 属性 `access.token.lifespan=270`） | 简报 B-2 方案为 `TTL=270s + skew=30s = 300s` |
| RS 时钟偏差 (`CLOCK_SKEW_SECONDS`) | **0**（Q10d 已签署） | **0** | Q10d 签署为 **0**；**本地部署文档 §7 与验收报告 §2.3 写的是“RS 侧 30 秒时钟偏差”/“`TTL=270s + skew=30s`”**（来自 B-2 候选） | B-2 候选 `skew=30s` |

### 4.2 本地偏差的影响与处置原则（必须在联调前书面收敛）

1. **`iss` 逐字精确匹配对 Host 字符串极敏感**（Q10d）：本地 Keycloak 启动参数固定 `--hostname=http://127.0.0.1:8081`，因此即使用 `http://localhost:8081/...` 去请求 Token，签发出来的 JWT `iss` 也会是 `http://127.0.0.1:8081/realms/dsbit-business-api`（本地实测 KC-07 正是该值）。若 RS 的 `ICPDF_PRODUCT_READ_ISSUER` 配成 `http://localhost:8080/...`（R2 本地表值）或 `http://localhost:8081/...`（`localhost` 与 `127.0.0.1` 不等价），而 token `iss` 是 `127.0.0.1:8081`，RS 会判 `issuer mismatch` → **401 `INVALID_TOKEN`**。联调时必须保证 **AS `hostname`、Client 配置的 `issuer`、RS 配置的 `ICPDF_PRODUCT_READ_ISSUER` 三者字符串逐字一致**。
2. **TTL 270s vs 300s 与 skew 30s vs 0**：Morrishk Client 只要按实际返回的 `expires_in` 减安全余量缓存 Token，就不受 270/300 差异影响；但 RS 端代码 `jwt_verifier.py` 中 `exp - iat` 上限与 `CLOCK_SKEW_SECONDS` 常量需核对——本地代码 `jwt_verifier.py` 已确认常量 `CLOCK_SKEW_SECONDS: Final[float] = 0.0`（与 Q10d 一致！），而 `exp - iat ≤ 300s` 的校验意味着 270s TTL 的 token 也能通过（270 ≤ 300），所以 **270s TTL 本身不会导致 RS 拒绝**；真正的问题是本地 Keycloak 部署文档把 `skew=30s` 写成“与 Q10d 决策一致”，这与已签署 Q10d `CLOCK_SKEW_SECONDS = 0` 表述冲突，应纠正文档理解（RS 代码本身用 0 leeway 是正确的，0 skew 下反而更依赖 NTP 时钟同步）。
3. **本地 Keycloak 交付治理状态**：
   - 交付仓库：`C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\DsBit-Keycloak-Local`（分支 `review/20261225-keycloak-local-deploy-01`，当前 HEAD `abae2188601660bea2aa4eb02db6931755f76ee1`）。
   - 版本：Keycloak `26.8.4`、OpenJDK `17.0.20.1`、H2 `dev-file`（JDBC URL 需保留 `NON_KEYWORDS=VALUE` 与 `WRITE_DELAY=0` 参数，停服须先 Ctrl+C 优雅关闭，否则曾实测出现 H2 回退导致刚轮换的 secret 重启后失效）。
   - 网络边界：仅监听 `127.0.0.1:8081`（`8080` 被本机 `phpstudy_pro` 的 php 进程占用，故不用 8080）；管理控制台 `http://127.0.0.1:8081/admin/`；`SSL Required = none` 仅限回环本地环境，**严禁**在非回环或 staging/prod 环境设置 `none`。
   - 治理状态：第一轮 Reviewer 对 `6721ff73a2f15245b92777e4eb4b36766c216673` 给出 `CHANGES_REQUIRED`（KCF-01～KCF-04）；实施方在 `abae218` 整改后自测 **14 PASS / 0 FAIL**（KC-01～KC-14）。**该整改后的结果属于实施方自检证据，尚未完成独立 Reviewer 对 `abae218` 的复测结论，也未完成 Owner 对本地部署的最终验收。**
   - 运维披露（影响联调凭证稳定性）：H2 曾出现强制杀进程后 Secret 轮换状态回退的问题（已通过 `WRITE_DELAY=0` 与优雅停服修正）；本地部署的凭据生命周期操作（Secret 轮换、Client 禁用）结果只代表该本地 H2 实例，不可外推到预发/生产 Keycloak。

---

## 5. JWT 参数、签名轮换、JWKS 与 Scope 映射（明确 RS 侧与 Client 侧适用对象）

### 5.1 Q10d RS 侧参数矩阵（Ds Bit Resource Server 执行；Morrishk 了解以便解释上游行为）

以下参数**全部由 Ds Bit RS 实现并承担责任**，Morrishk Client 不重复实现：

| 参数 | Q10d 已签署值（2026-12-24） | Ds Bit 代码 `jwt_verifier.py` 现状核对 | 对 Morrishk Client 的实际影响 |
|---|---|---|---|
| 签名算法 | 仅 `RS256`（RSA ≥2048 bit，`kty=RSA`、`use=sig`） | `ALLOWED_ALGORITHM="RS256"`，过滤 `<2048` 位公钥 | Client 不处理算法；伪造/错误算法 Token 上游会 401 |
| `kid` 与 JWKS URL | `kid` 非空；JWKS URL 固定 `{issuer}/protocol/openid-connect/certs`；不使用 `jku`/`x5u`/`x5c`；不跨主机重定向 | `derive_jwks_url(issuer)` 生成 JWKS URL；禁用跨主机重定向 | Client 不需要拉 JWKS |
| JWKS 拉取超时 | 单 **3s** 硬性总 deadline（连接 2s、读取 2s 不叠加） | `JWKS_TOTAL_DEADLINE_SECONDS=3.0`、`CONNECT=2.0`、`READ=2.0` | JWKS 慢响应时 RS 最长卡 3s（计入 Client 业务请求超时预算！Client 单次 HTTP 读取超时不能设得比 3s 还短到毫无余量，否则正常未知 kid 刷新也会被 Client 先超时放弃） |
| JWKS 缓存 | 缓存 TTL **60s** 惰性刷新 | `JWKS_CACHE_TTL_SECONDS=60.0` | 密钥轮换后 RS 在缓存期内可能仍用旧 key 集 |
| 未知 `kid` 刷新 | 触发单次同步刷新；RS **进程级冷却 30s**（并发合并） | 有 cooldown 常量逻辑与并发合并；冷却期缓存不可用时不发契约 401 | 30s 冷却窗口内若新 key 仍拉不到，可能连续失败——需关注 Q10d 冷却逻辑在“刚拉完新 JWKS 但不含某 kid”与“冷却期缓存过期”分支的具体行为（代码注释提到 expired/absent cache during cooldown 走内部错误） |
| 缓存失败回退 | **fail-closed**，绝不回退过期缓存；对外 HTTP 状态/响应体**未确认**（v4 无 500 空体） | 代码注释：cooldown 期间失败走内部错误路径；WP-03 实测返回**空体 500** | Morrishk Client 可能收到**空体 500**（非契约 JSON），必须兼容并归类为上游暂不可用，**不能**当成 Token 无效去刷新 Token |
| `iss` / `aud` | `iss` 逐字精确匹配；`aud` 等于 `dsbit-business-api` 或字符串数组包含它 | `jwt_verifier.py` 实现对应校验 | `aud` 由 Keycloak audience mapper（本地 mapper `dsbit-audience`）保证 |
| 时间声明 | `exp`、`iat` 必填且 `exp - iat ≤ 300s`；`nbf` 可选；`CLOCK_SKEW_SECONDS = 0` | `CLOCK_SKEW_SECONDS = 0.0`；零 leeway 过期校验 | **TTL 必须 ≤300s**（300s 可过、270s 可过、>300s 会被拒）；`skew=0` 要求 AS 主机与 RS 主机必须做 NTP 同步（建议时钟偏移 >1s 告警、>5s 严重告警——告警阈值为建议值） |
| `scope` 与 `azp` | `scope` 为空格分隔字符串，验证通过后再解析；调用方身份取 `azp` | `scope` 非 string 时报 `invalid_scope_claim`；`azp` 必填非空 string，作为 `client_id` | Token 里必须带有字符串类型的 `scope` 与非空 `azp` |

### 5.2 签名密钥轮换（区分 JWT 签名密钥 vs `client_secret`）

| 项目 | JWT 签名密钥（Realm Keys） | OAuth Client 凭证（`client_secret`） |
|---|---|---|
| 责任方 | Keycloak 运维/安全（Q3a 密钥体系；IQ-11 明确 B 方案**不含** JWT 签名密钥管理） | **Ds Bit 团队负责 OAuth 客户端注册与 `client_secret` 轮换**（IQ-11 = B，`OWNER_DECIDED` + `REGISTERED` 对象 IQ-11；Reviewer `PENDING`） |
| 已签署周期/规则 | ① `OD-Q3A-02`（2026-12-23 Owner `SIGNED`）D-04：常规轮换周期 **90 天**；旧公钥保留公式 = **`300s + RS JWKS 缓存上限 + 建议操作余量 300s`**（若按 Q10d JWKS 缓存 TTL 60s 代入，则为 `300 + 60 + 300 = 660s`，但公式中“RS JWKS 缓存上限”的精确定义需明确）；② Q10d 文本另提“90 天轮换、建议 24h passive 重叠”，其中 24h 重叠责任人未书面确认 | 轮换周期、双活窗口、执行方式、审计记录、凭据保管要求目前全部 **`OPEN`**（IQ-11 裁定记录明确保留） |
| 旧凭证/旧密钥失效实测与后果 | 紧急轮换不承诺旧 token 存活至完整 TTL；轮换后旧公钥若保留时间不足（< 已发 token 剩余寿命 + RS JWKS 缓存窗口），RS 拉不到旧 `kid` 会判签名失败返回 401 `INVALID_TOKEN` | 本地 KC-09 实测：**Secret 轮换后旧 Secret 立即 `401 invalid_client`，新 Secret `200`**——即本地该次轮换**没有旧 Secret 并存双活窗口**。如果生产轮换也是立即替换，Morrishk 更新配置前/后会有业务取 Token 401 的时间窗 |
| 特别说明（Hydra → Keycloak 衔接） | `OD-Q3A-02` 部分背景与 `OD-Q3A-03`（Admin API Unix socket/mTLS/私钥响应清洗、Hydra v2.3 PKCS#11 HSM 评估）形成于 Q3a 选定 Keycloak（2026-12-24）之前，技术对象涉及 Hydra。这些原则中“90 天周期、最小权限、私钥不可导出、审计与兼任披露”仍有治理参考价值，但 **Hydra 特定的 Admin API/私钥清洗机制不能直接假定适用于 Keycloak 的 Realm Keys 管理**（Keycloak 通过自身 Admin 控制台/Admin REST API 管理 Realm Keys，密钥存储与轮换操作方式不同） | 需要在 Keycloak 方案下重新确认：① Keycloak 是否/如何配置多 secret 或轮换双活窗口（避免改 secret 即 401）；② Secret 轮换操作流程、通知机制与回滚步骤；③ `client_secret` 本身有效期不受 Q2a 300s 限制（IQ-12 明确 Q2a 不适用于 `client_secret`） |
| KMS/HSM 方向 | `OD-Q3A-02` D-05 与 `OD-Q3A-03` O3-D-03 仅授权**隔离实验室技术评估**（KMS/HSM、PKCS#11），不授权生产采购/接入/部署 | — |

### 5.3 Scope 与接口权限映射（含 Keycloak Optional scope 实测行为）

- **最小权限原则**：Morrishk 前台公开站点只需要读取公开产品信息，因此首版原则上只应申请 `product.read` 对应的公开读取权限；不应为了“以防万一”申请 `product.publish.read`（候选中可查看 `internal_only` 分类或产品内部发布状态）、`product.version.read` 等额外 scope，除非业务确有需要并经 Owner/安全批准。
- **本地 Keycloak 已实证的 Scope 行为（关键联调提示）**：
  - 本地 `dsbit-business-api` Realm 中：Default scope 仅 `service_account`；`product.read` 与 `evidence.read` 配在 **Optional scope**（Full Scope Allowed=false）。
  - KC-07 实测记录：“请求 `product.read` 时 `scope` **仅含** `product.read`”，且 `product.read` 与 `evidence.read` 互相独立可分别授予（ KC-07 `scope_independence` 证据）。
  - **结论**：在 Keycloak 这种配置下，Morrishk `TokenProvider` 请求 Token 时**必须显式在 body 中带上 `scope=product.read`**（需要多个 scope 时空格分隔，如 `scope=product.read evidence.read`——仅示例，是否申请 `evidence.read` 待批准）。如果只发 `grant_type=client_credentials` 而不带 `scope` 参数，Optional scope 不会自动进入 Access Token，发出的 token `scope` 里没有 `product.read`，调用 API 必然返回 **403(a) `FORBIDDEN`**！
- **Scope 命名冲突**（详见 WP-03 §1、CQ-18）：
  - v4 / 本地 Keycloak / Ds Bit RS 代码：`product.read`、`evidence.read`。
  - 候选 v1：`product.read`（搜索与详情）+ `product.publish.read`、`product.version.read`、`product.evidence.read`、`product.category.read`。
  - 上表 `product.*.read` 系列**在本地 Keycloak 不存在，也未确认 Ds Bit 最终 RS 使用**。在 Ds Bit 确认最终 scope 对照表并在 AS 创建对应 Client Scopes 前，Client 不应硬编码申请它们。

---

## 6. Token 获取失败、过期、撤销与权限不足的处理（Client 侧状态机设计）

### 6.1 Token Endpoint（AS 侧）响应处理

Token 端点错误格式遵循 **RFC 6749 §5.2（Q3b）**：JSON `{"error": "<code>", "error_description": "...", "error_uri": "..."}`（Keycloak 实际可能只回 `error` 与 `error_description`；候选 `OAuthError` 模型 `error` 枚举为 `invalid_request / invalid_client / invalid_scope / unsupported_grant_type`）。

| 场景 | AS 典型表现（Keycloak 行为，部分有本地实测证据） | Morrishk Client 处理策略 | 重试规则 |
|---|---|---|---|
| `client_secret` 错误、Secret 刚被轮换未同步、Client 被禁用 | HTTP **401** `{"error":"invalid_client"}`（本地 KC-09 实测 Secret 轮换后旧 Secret 401、禁用 Client 401）或 HTTP 400 `invalid_client`（RFC 允许 400/401） | 归类为**凭证/认证配置失败**：立即让当前业务请求 fail-closed（抛 `ProviderAuthException` 或专用凭证不可用类别，最终经 `ProviderErrorMapper` 对外为脱敏 503 `50301`）；触发高优运维告警（仅含 `client_id` 类别标识、环境名、`correlation_id`/`request_id`，不含 secret） | **不立即自动重试多次**（避免触发 Keycloak 暴力破解防护锁定 Client 或放大日志风暴）。清空本地缓存的“无效 Token”（若有），在本请求内最多按预算重试 0 次；依赖后台告警恢复 |
| `invalid_scope`（请求的 scope 未在 Client 配置中允许，或 Keycloak 中不存在该 scope） | HTTP **400** `{"error":"invalid_scope"}` | 归类为**配置错误**：fail-closed；绝不静默去掉 scope 降级再试（可能导致拿到不含所需 scope 的 token 再撞 403）；告警提示核对 Keycloak Client Scope 配置 | 不重试 |
| `unsupported_grant_type` / `invalid_request` / `unauthorized_client` | HTTP **400** | 配置或代码请求格式错误，fail-closed 并告警 | 不重试 |
| Token 端点网络超时、连接失败、DNS/TLS 错误 | 无 HTTP 响应或超时 | 归类为 `ProviderTimeoutException` / 上游认证服务暂不可用；计入共享 `ProviderCallBudget` | 仅在剩余预算足够且启动检查通过时有限重试（遵循 WP-02 预算与退避原则） |
| Token 端点 5xx 或非 JSON 响应 | HTTP 500/502/503/504 | 归类为 AS 暂不可用；不把原始 HTML 错误页写进日志 | 预算内极有限重试（避免雪崩） |
| 成功响应但 JSON 畸形、缺 `access_token`/`expires_in`、`expires_in <= 0` | HTTP 200 但非契约结构 | 抛 `ProviderProtocolException`，不写 Token 缓存 | 不重试（防止异常响应导致死循环） |

### 6.2 Resource Server（业务 API）侧 401 / 403 处理

| 上游响应 | 含义 | Client 侧动作 |
|---|---|---|
| **401 `MISSING_CREDENTIALS`**（挑战头 `Bearer realm="dsbit-business-api"` 无 error） | RS 没收到 Authorization 头或收到非 Bearer（例如中间代理/CDN 误剥离了 `Authorization` 头！） | 检查 Client 请求是否确实发出 Bearer 头；不要把它简单当作“Token 过期”。若是代理剥头，重刷 Token 无用，告警并 fail-closed |
| **401 `INVALID_TOKEN`**（挑战头含 `error="invalid_token"`） | Token 过期、签名失败（如密钥轮换且 RS 缓存未更新/冷却）、iss/aud 不符，或对应 Client 已被禁用（v4 统一不细分原因） | **受控单次恢复**：在 `ProviderCallBudget` 剩余预算允许的前提下，清除本地 Token 缓存、重新向 AS 获取 1 次新 Token 并重放 1 次原 GET 请求；若第二次仍为 401，立即停止重试并 fail-closed（映射对外 503 `50301`），记录脱敏 `correlation_id` 供 Ds Bit 查 RS 内部拒绝原因（因为 RS 对外不细分原因，必须靠 Ds Bit 侧内部日志/审计才能分辨是时钟偏差、kid 找不到还是 client 被禁用） |
| **403(a) `FORBIDDEN`**（带 `WWW-Authenticate: ... error="insufficient_scope", scope="product.read"`） | Token 有效但缺少 `product.read` scope（典型原因：请求 Token 时没带 `scope=product.read` 参数，或 Keycloak Client 未授予该 Optional/Default scope） | **绝不自动重试**（重刷 Token 也缺 scope）；fail-closed 抛 `ProviderForbiddenException`（对外 503 `50301`）并告警检查 scope 配置 |
| **403(b) `FORBIDDEN`**（**不带** `WWW-Authenticate` 头，body 与 403(a) 相同） | v4 下表示 L3 资源层拒绝或资源不存在（防枚举） | 不重新获取 Token、不重试；按 CQ-11 最终裁定映射为站点 `null`（→404）或 `ProviderException`（→503）。在 CQ-11 未裁定前，默认安全行为应与已验收基线一致（归 `ProviderException` 503，不泄露资源存在性差异），但 Client 内部错误类别需区分 `forbidden_scope` 与 `resource_forbidden` 以便监控 |
| **410** `PRODUCT_RELEASE_REVOKED`（候选契约，若采用） | 产品发布被撤回 | 立即清除相关缓存且本请求不读缓存；按 Owner 裁定的对外下架语义处理（待 CQ-15） |
| **429** `RATE_LIMITED` + `Retry-After`（候选契约，若采用） | 触发限流 | 尊重 `Retry-After`；若等待时间超过当前请求剩余预算则立即 fail-closed 503，不占用 PHP worker 长时间睡眠 |

---

## 7. 凭证保存、读取、轮换、泄露响应与脱敏要求

### 7.1 凭证存储与读取（安全红线）

- **本工单未读取任何 Secret 文件**（特别未读取受保护文件 `F:\DsBit-Keycloak\secrets\local-secrets.env`），未摘录任何密钥/密码/Token 值。
- 未来实施时的凭证保存规则：
  1. **禁止进入代码与版本控制**：`client_secret` 不得写入 PHP 源码、`.env` 提交进 Git、测试 fixture、Markdown 文档、OpenAPI example、提交历史、CI 日志或 Docker 镜像层（IQ-21 三项附加限制之一：`client_secret` 不入 Git、文档或提交历史）。
  2. **禁止进入前端与公开响应**：不得使用 `NEXT_PUBLIC_*` 环境变量；不得出现在 `config/api.php` 返回给客户端的 `data_source` 或错误响应中；不得通过浏览器 Cookie/LocalStorage 传递。
  3. **运行时注入方式**：优先通过服务端进程环境变量（如规划名 `DSBIT_OAUTH_CLIENT_ID` / `DSBIT_OAUTH_CLIENT_SECRET`——仅为建议变量名，实施前统一命名）或权限受控的 Secret 文件路径注入；Secret 文件 ACL 参考本地 Keycloak 做法（仅 `SYSTEM` 与运行服务专用账户完全控制，参见本地部署 KC-12 的做法描述——生产建议创建专用低权限运行账户而非共享 Administrator 账户）。
  4. **禁止命令行参数与 URL 传递**：不要通过 PHP 命令行 `-d` 或 `proc_open` 可见参数传递 secret（本机进程列表可见）；HTTP 请求只走 Basic Header。
  5. **非生产凭证政策（IQ-21 = A，`REGISTERED`）**：允许本地/预发非生产凭证，但须满足三项限制——①仅非生产域名和非生产数据；②`client_secret` 不入 Git/文档/提交历史；③测试结束后撤销凭证。并注意 IQ-21 明确：**“仅政策方向，不授权凭据签发/创建/存储/分发/使用”**，每次具体凭据操作仍需单独授权；且确认人是 `wuxiaoxian` 兼任安全+业务两角色，非独立双人交叉确认（补偿控制需保留审计记录与告警）。
  6. **生产凭证**：IQ-21 仅覆盖非生产；**生产 `client_secret` 的签发、存储、分发尚无单独授权**（WP-06 标 `NOT_AUTHORIZED`）。

### 7.2 凭证轮换（`client_secret`）

- 责任人：IQ-11 = B（Ds Bit 团队负责注册与轮换，Morrishk 团队配合更新本方配置）。
- 未决问题（`OPEN`）：轮换周期、双活窗口（Keycloak 是否支持同时有效的新旧 secret 或 Secret 过期时间配置）、执行方式、审计记录、保管要求。
- **轮换窗口风险（来自 KC-09 实证）**：本地实测 Secret 轮换后旧 secret **立即 401**，说明若无双 secret 机制，轮换瞬间 Morrishk 业务请求会出现 `invalid_client`。实施前必须由 Ds Bit/安全给出轮换 Runbook（推荐方案：若 Keycloak Client 支持“多 Secret / 凭据并存”则先加新 secret → Morrishk 平滑切换配置 → 确认无 401 后删旧 secret；若不支持并存，则需安排在低峰窗口执行、配置原子热加载/自动 reload、设置短超时重试与告警抑制预案，并经 Owner 批准该短暂中断窗口）。

### 7.3 凭证泄露响应

- 遵循 `OD-Q3A-02` D-06 紧急事件责任框架：Owner 负责重大事件决策，安全负责人负责影响范围和技术方案，运维按明确授权执行，事后留证和复核（该框架本身不构成生产密钥操作的预先授权）。
- 标准响应步骤（后续写入 Runbook，非本工单执行）：
  1. 立即在 Keycloak 禁用受影响 Client（阻止签发新 Token）或轮换 `client_secret`；
  2. 注意 **K1 Option A 的残余风险**：已签发的 JWT 在没有撤销名单（无 introspection/黑名单强制校验）的情况下，**仍可在 Ds Bit RS 使用直到 `exp`**（最长 ≤300s TTL）。因此泄露响应不能以为“禁用 Client 就立即阻断所有在飞请求”，必须评估旧 Token 窗口风险（必要时 Owner 紧急裁定临时开启 RS 端校验或暂停该 Client 关联服务）；
  3. 排查泄露面（Git 历史、CI 日志、应用日志、APM、主机磁盘、镜像层），清理证据中残留并保留安全审计记录；
  4. 轮换后验证旧 secret `401`、新 secret `200`，并更新所有使用该 secret 的环境实例，避免部分实例仍持旧 secret。

### 7.4 脱敏要求（Client 日志与异常）

- 任何情况下不得记录：`Authorization` 请求头值、`Basic ...` 值、`client_secret`、完整 JWT（含 payload/header 全串）、Keycloak 私钥或管理员密码。
- 异常 message 使用固定白名单文本（如 `Upstream token request failed with invalid_client`），不拼接上游原始 `error_description`（可能包含内部主机/客户端细节）或响应 HTML body；`correlation_id` 若写入日志需过滤为安全字符（如 `[A-Za-z0-9_-]{1,64}`，防 CRLF 日志注入）。
- 保留 `fd25ab5` 的 `ProviderErrorMapper` 对外行为：浏览器只收到 `code/message/request_id`，绝不透传上游 401 的 `WWW-Authenticate` 挑战头或上游 `correlation_id`。

---

## 8. 本地、测试、生产环境配置隔离

| 隔离维度 | 本地（local） | 预发 / 测试（staging） | 生产（prod） |
|---|---|---|---|
| Keycloak 实例与认证 DB | 独立本地实例 + 独立 H2 文件库（当前在 `127.0.0.1:8081`，`dsbit-business-api` realm）；严禁与预发/生产共用 | 独立 staging Keycloak 实例 + 独立认证数据库（具体主机/域名待 IQ-10/IQ-22 确认；是否已存在 staging 实例未确认——`WO_IQ10_IQ22_RQ_GAPS_AND_CONFLICTS.md` RQ-07 指出 Ds Bit 未见 staging 材料） | 独立生产 Keycloak 实例 + 独立生产认证数据库（Q3a 强制） |
| 签名密钥 | 独立自动生成（不得导入 prod 密钥） | 独立签名密钥 | 独立生产签名密钥；轮换按批准周期与双人/补偿控制执行 |
| Client 注册与凭证 | 规划 `morrishk-local`（当前只有合成测试用 `dsbit-local-synthetic-client`）；IQ-21 非生产限制适用 | 规划 `morrishk-staging`；独立非生产 `client_secret`；IQ-21 三限制适用 | 规划 `morrishk-prod`；生产 `client_secret`（当前无授权）；严禁非生产凭证指向生产 |
| Issuer / SSL | 本地回环 `http://127.0.0.1:8081/...`（HTTP 仅限 loopback，`SSL Required = none`）；与 R2 `localhost:8080` 偏差待登记确认 | `https://staging.auth-dsbit.0668xgwl.com/realms/dsbit-business-api`（R2 表，`Q10c` 待 IQ-10/22 确认）；强制 HTTPS + 有效 TLS 证书 | `https://auth-dsbit.0668xgwl.com/realms/dsbit-business-api`（R2 表，同上待前置确认）；强制 HTTPS |
| API 目标地址 | 本地 RS（如本机 loopback；R2 写 `http://localhost:8000`） | `https://staging.api-dsbit.0668xgwl.com`（待 IQ-10/22） | `https://api-dsbit.0668xgwl.com`（待 IQ-10/22）；G0 `dsb.0668xgwl.com` 冻结不重用 |
| Token 缓存隔离 | 缓存 key 前缀必须包含环境标识 + `client_id` + `issuer` 哈希（例如 `oauth_tok:{env}:{sha256(issuer\|client_id)}`），防止同机切换环境变量后串用上一环境缓存的 Token | 独立缓存前缀/实例，不与本地或生产共享 | 独立生产缓存命名空间；**Token 绝不跨环境复用**（即便 `aud` 都是 `dsbit-business-api`，因 `iss` 与签名密钥不同，RS 也会拒绝，但 Client 若串缓存会导致间歇 401 难以排查） |
| 产品数据缓存隔离 | 产品缓存 key 加 `provider` 与环境前缀，防止 mock 数据与真实数据共用缓存键（见 WP-02 §6.3） | 独立缓存目录/前缀 | 独立生产缓存；**严禁任何 Mock 回退** |

---

## 9. 本工单特别要求执行核对

工单 WP-04 特别要求：“本阶段仅整理配置项、配置来源、责任方和验证方法，不填写真实 Secret，不请求或生成真实凭证，不连接 Keycloak，不执行 Token 获取或 JWT 实际验证。”

核对结果：
- 本文与配套 `AUTH_CONFIGURATION_RESOURCE_MATRIX.md` 中的所有参数均来自已签署的 Owner 决策文件、已读的公开契约/代码配置名或本地部署公开文档中的非秘密配置描述。
- **未**读取 `F:\DsBit-Keycloak\secrets\local-secrets.env` 或任何包含真实/本地凭证值的文件；**未**摘录任何 Secret、Token 或私钥。
- **未**发起任何到 Keycloak（包括本地 `127.0.0.1:8081`）或 Ds Bit API 的网络连接；**未**执行 Token 获取或 JWT 验签；**未**修改任何 Keycloak/站点配置。文中所有验证方法均标注为“后续获批阶段执行”。
