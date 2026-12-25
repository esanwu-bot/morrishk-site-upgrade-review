# WP-03 Ds Bit 接口契约对照矩阵（DSBIT_INTERFACE_CONTRACT_MATRIX）

| 项 | 值 |
|---|---|
| 所属工单 | `WO-MORRISHK-SITE-FOUNDATION-03`（Owner 本人 2026-12-25 批准，方案 A，仅本地准备，暂不 push） |
| 站点固定基线 | `morrishk-site` `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`（`OWNER_ACCEPTED` / `PASS_WITH_DISCLOSURE`） |
| 审核仓库引用基线 | `origin/main` = `acab0473d64dd5a4e9eac621625e04de16924584`（下称 `ACAB`）；`review/20261212-p1-2-auth-contract-v4`（v4 冻结包）；对照 `c3b6935e9cdc6008326e132580a7df536711217d`（主检出既有分支） |
| 核心原则 | 严格区分 **已冻结契约**、**已签署 Owner 决策**、**未冻结候选契约**、**代码现状** 与 **待确认事项**；不混用体系 A 与体系 B 的字段、状态码或 scope |

---

## 0. 契约权威分级与引用来源（必读）

| 代号 | 契约/决策 | 状态与效力 | 精确来源 / 哈希 / 版本 | 关键披露与限制 |
|---|---|---|---|---|
| **A：`product.read` v4** | `product.read` 最小单文档读取契约 v4（v4-r4） | **`CONTRACT_FROZEN`**（Owner `2026-12-12 11:11` 冻结） | 审核分支 `review/20261212-p1-2-auth-contract-v4`：`reviewer_packets/20261212_P1-2_AUTH_AND_CONTRACT_v4/PRODUCT_READ_CONTRACT_DRAFT_v4_20261212.md` + `OWNER_DECISION_PRODUCT_READ_CONTRACT_v4_FREEZE_20261212.md`（冻结提交 `7d23704`；契约文件 SHA-256 `ac0750604f3efec51c7f4f8f9b908c3a3ad297f76a4809e0aa2ab9cf08199171`）；200 八字段继承 v3（`reviewer_packets/20261203_PRODUCT_READ_CONTRACT_DRAFT_v3/`） | ① Reviewer 定点复核到 **r3**（“无实质问题”+ 2 处文字建议），Owner 直接冻结包含这 2 处改动的 **r4**，Reviewer 未对 r4 做最终确认；② 冻结**不授权**认证代码实现（Q8 属独立授权范畴）、不授权 AS/凭证/存储/部署/Morrishk 实际调用；③ v4 正文规定响应结构、错误码与验收口径，路由 URL 以 Ds Bit 实现代码与 v3 契约为参照（见 §2 路径披露） |
| **A-code：Ds Bit RS 代码现状** | Ds Bit `icpdf-extractor` 仓库 `product.read` 实现 | **本地分支代码事实**（不等于已部署生产服务，也不等于契约冻结扩展） | 本地检出分支 `feat/product-read-wp04-functional-integration-20261224` @ `96ec641547880910ec3989c3f797d666291e0067`（工作树有 1 个既有测试文件修改 + 2 个未跟踪项，本工单只读未动）；路由 `@router.get("/product/read/{document_id}")` 在 `src/icpdf/api/handlers.py:560`，`app.py` `include_router(router)` 无 prefix | ① `origin/main` = `853a80d`（初始提交，**不含** product.read API 代码）；② WP-02/WP-03 代码已推远端分支 `origin/feat/product-read-wp02-20261224`（HEAD `27e7227`）；WP-04 提交 `96ec641` 目前仅在本地，**未推远端、未合并 main**；③ WP-03/WP-04 验证使用**临时生成的合成 RSA 密钥 + 本地临时 JWKS HTTP 服务 + 本机合成 PostgreSQL `icpdf_wp02_test`**，**没有与本地 Keycloak（`127.0.0.1:8081`）联验**；④ 分支非 `origin/main`，尚无已部署可用服务地址 |
| **B：Business API 候选 v1** | Ds Bit ↔ Morrishk Business API 候选契约 v1（v1.5） | **`CANDIDATE_NOT_FROZEN`**（仅供分析输入，**不得视为 Ds Bit 最终确认契约**） | `ACAB` 下 `12_dsbit_business_api_integration_design/`：`API_CONTRACT_CANDIDATE_v1.md`、`contract/openapi.candidate.v1.json`（SHA-256 `fdeec48ecf44439776e61245ca7b98fc94f7ce0d481a7c9aea639900f1e71023`）、`README.md`（v1.5，2026-12-22）、`INTEGRATION_OPEN_QUESTIONS.md`（v1.4） | OpenAPI 3.1 共 **16 paths / 16 operations**：**13 `V1_REQUIRED` + 3 `V1_OPTIONAL`**（`x-endpoint-status` 标记 `V1_OPTIONAL` 的 3 个为：`GET /taxonomies/{taxonomy_id}/changes`、`GET /categories/{category_id}/ancestors`、`GET /categories/{category_id}/products`）。候选 §8 OAuth（opaque Token、TTL 900s、skew 60s、RFC7009 撤销端点）与后续已签署的 Q4 JWT、Q2a 300s、Q3a Keycloak、K1 Option A 无撤销名单决策**冲突/已被取代**——冲突处以最新 Owner 签署决策为准 |
| **C：OAuth / Keycloak / JWT 已签署决策** | Q3a / Q10c / Q10d / Q1 / Q2a / Q2c / K1 / Q3b / IQ-11 / IQ-21 / OD-Q3A-02 等 | **Owner 已签署决定**（部分附前置条件或子项仍 OPEN，逐项注明） | ① `OWNER_DECISION_Q3A_Q10C_Q10D_20261224.md`（2026-12-24，Owner `wuxiaoxian` 签署；依据提案 R2 提交 `8918984`，Reviewer `PASS_WITH_DISCLOSURE`）；② `IQ_DEPENDENCY_EVIDENCE_AND_RESPONSIBILITY_REVIEW_20261224.md`；③ `ACAB` `INTEGRATION_OPEN_QUESTIONS.md` v1.4 / `DECISION_REGISTER.md` v1.3（2026-12-22 登记 IQ-11/IQ-12 子项/IQ-21）；④ `OWNER_DECISION_OD_Q3A_02_20261223.md`（2026-12-23 签署） | 详见 `REAL_AUTHENTICATION_INTEGRATION_PLAN.md`。`Q10c` 附前置条件（IQ-10、IQ-22 运维+安全书面确认后才最终生效）；`product.read` 整体状态仍为 **`NOT_READY`**，`WP-02 = NOT_AUTHORIZED` |
| **M：Morrishk 站点内部 API** | Morrishk `/api/v1` 前后端内部契约 | **已验收实现契约**（站点 ↔ Next.js 内部接口，不是 Ds Bit 上游契约） | `fd25ab5`：`docs/phase1/03-api-contract.yaml`、`config/api.php`、`controllers/api/v1/*` | 与上游 Ds Bit 契约是两层不同接口。特别注意 C-08 冲突：Morrishk 内部 API 与候选 Business API **都使用 `/api/v1` 命名**，绝不能因路径同前缀而混为一谈 |

---

## 1. 全局约定对照（身份、认证、Scope、包络、关联 ID）

| 维度 | A：`product.read` v4（冻结） | B：Business API 候选 v1（`CANDIDATE_NOT_FROZEN`） | M：Morrishk 当前 `/api/v1`（`fd25ab5`） | 一致性结论 / 标签 |
|---|---|---|---|---|
| 接口层级与用途 | Ds Bit 内部/跨系统最小能力：按 `document_id` 读取单文档身份与文档元数据快照（面向 Resource Server 校验后的受信读取） | 跨系统 Business API 候选：产品搜索、按 `product_business_key` 读产品详情/状态/版本/证据、技术分类体系读取 | Morrishk 前端/Next.js 读取站点公开产品摘要、详情、首页与提交本地合成询盘 | 三者面向不同层，**不可互相替代而不做适配**。`CONTRACT_CONFIRMATION_REQUIRED` / `OWNER_DECISION_REQUIRED` |
| Base path / 路由挂载 | Ds Bit 代码路由为 `GET /product/read/{document_id}`（`include_router` 无 `/api/v1` 前缀）；v4 冻结文本未变更路径。外部网关/反代最终暴露前缀未冻结 | `/api/v1`（如 `GET /api/v1/products/search` 的完整路径取决于 Base URL 拼接约定；IQ-10 RQ-09 指出 `dsb.<domain>/api/v1` 与 `dev-dsbit`/`staging-dsbit`/`dsbit.<domain>` 两套命名冲突未解，且 G0 `dsb.0668xgwl.com` 当前 vhost **没有** `/api/v1` 路由） | `/api/v1`（`config/api.php` `baseUrl='/api/v1'` + 5 条相对规则） | `CONTRACT_CONFIRMATION_REQUIRED`：上游对外完整 URL（协议+域名+前缀+路径）必须由 Ds Bit 确认；IQ-10 未完整确认 |
| 跨系统产品身份 | 文档输入 `document_id`；产品身份维度由 `uid`、`pbk1` 与 `identity_status` 表达；契约 v3/v4 明确 `document_id` 仅文档标识 | 跨系统身份为 `MPN + Brand`（IQ-01），路由键 `product_business_key`；**明确禁止 `document_id` 出现在产品路由**。`ProductBusinessKey` 具体编码（候选 `pbk1_<sha256>`、`MPN-NORM-v1`）仍 `PROPOSED` | 详情 URL 与定位按 **MPN 字符串**（`models/<mpn>`，`ProductLocator` 按 `strtoupper(trim)` 匹配），内部缓存标签用 `documentId` | **直接冲突**：IQ-01 废弃 `doc-id` 跨系统主键 vs v4 以 `document_id` 为路径键；`ProductLocator` 按 `document_id` 判歧义 vs IQ-01 多文档归同一身份。`OWNER_DECISION_REQUIRED` |
| 分类体系 | 不涉及分类 | IQ-02：技术参数分类归 Ds Bit（`taxonomy_id` / `category_id`），业务导航分类归 Morrishk，**ID 不共享**；PM 真实种子未提交（IQ-02 后续 / B7）；IQ-03/04/05 分类规则 `OPEN` | `category` 过滤使用 `display->category['slug']`（Morrishk 导航 slug，如 `analog-ics`） | 参数语义不同：站点 `category=analog-ics` 不能直接传给候选 `category_id`。`CONTRACT_CONFIRMATION_REQUIRED` |
| 入站认证方式 | 仅 `Authorization: Bearer <b64token>`；拒绝 query/form token、非 Bearer、多 Authorization 头（详见 §2 错误表） | 同样规划 OAuth2 Bearer（`openapi` security scheme `oauth2` clientCredentials），但候选 §8 文字描述 opaque Token（与已决 JWT 冲突） | 无入站认证（公开站点 API，不启用 Session/CSRF/Cookie） | 凭证放在 Header Bearer 是一致的；Token 格式以 **JWT（Q4/Q3a/Q10d）** 为准，候选 §8 opaque 描述作废（`OWNER_DECIDED` 优先） |
| AS / Client Credentials 端点 | v4 明确不含 AS 契约（§3.5） | `POST /oauth/token`（候选路径）；认证 `client_secret_basic`（Q1/Q3a 约束）；返回 `TokenResponse`（`access_token, token_type, expires_in, scope` 必填） | 无 Token 端点调用 | Token 端点真实路径：Keycloak 标准路径为 `{issuer}/protocol/openid-connect/token`（Q3a 自托管 Keycloak 决定），候选 `/oauth/token` 是 Business API 候选自定义路径还是反代别名未确认 → `CONTRACT_CONFIRMATION_REQUIRED`；AS 错误格式 RFC 6749 §5.2（Q3b，`OAuthError` 枚举 `invalid_request/invalid_client/invalid_scope/unsupported_grant_type`） |
| Access Token 参数 | RS 校验 aud=`dsbit-business-api`、realm=`dsbit-business-api`（v4 §2.4）；签发参数由上游决策定 | 候选 §8 写 TTL 900s、skew 60s（**过时/被取代**） | 无 JWT 处理 | 以 Owner 签署为准：JWT RS256、TTL **300s**（Q2a；本地 Keycloak 实测配置为 **270s** 存在偏差）、`CLOCK_SKEW_SECONDS = 0`（Q10d）、无 refresh token / 无撤销名单 K1 Option A（Q2c，已签发 JWT 靠 exp 自然过期）、`client_secret_basic`（Q3a）。**Client（Morrishk）不验签 JWT，只持有并发送 Bearer；验签是 Ds Bit RS 职责** |
| Scope 命名 | **`product.read`**（只读单文档）；`product.read` 与 `evidence.read` 互相独立（G5）。挑战头中 `scope="product.read"` | **`product.read`**（`/products/search` 与 `/products/{key}` 也用 `product.read`）但同时要求 `product.publish.read`（`/status`）、`product.version.read`（`/versions`、`/taxonomies/{id}/version`、`changes`）、`product.evidence.read`（`/evidence`）、`product.category.read`（`/categories/*`、`/taxonomies*`） | 无 scope 概念 | **命名不一致**：本地 Keycloak `dsbit-business-api` realm 实测配置的 Optional scope 只有 **`product.read`** 与 **`evidence.read`** 两个；**没有** `product.evidence.read` / `product.publish.read` / `product.version.read` / `product.category.read`！若 Client 按候选请求 `product.evidence.read` 等 scope，Keycloak 会报 `invalid_scope` 或签出不含该 scope 的 token 导致 403(a)。`CONTRACT_CONFIRMATION_REQUIRED`（Ds Bit 最终 RS 校验的 scope 全集与 Keycloak client scope 配置对齐） |
| 成功包络 | **直接返回 8 字段对象本身**（无 `{code,data}` 外层包装，字段见 §2.2） | 候选外层 `{code, message, data, request_id, meta}`（`code=0` 成功；分页 meta 含游标信息；IQ-09 错误包形状仍 `OPEN`） | `{code:0, message:'ok', data, request_id, meta?, data_source?}` | 外层包络完全不同！若把 v4 响应当候选 `{data:...}` 解析会全部失败。`REAL_PROVIDER_REQUIRED` 按选定契约写专用解析 |
| 错误包络 | `{"error":{"code":"<STRING_CODE>","message":"<固定常量>","correlation_id":"<每请求生成>"}}`（`code` 为字符串） | 整型 `code` 外层错误包（如 `40001`），候选 `ErrorMeta` 含 `error_key, retryable, degraded_allowed`（`field`/`missing` 可选）；`OAuthError` 又是 RFC 6749 `{"error":"invalid_client",...}` | `{code:<INT>, message, data:null|{fields}, request_id}`（整型 code） | 三种错误 JSON 结构互不兼容。IQ-09（候选错误包最终形状）在 `DECISION_REGISTER.md` 仍为**空白 `OPEN`** |
| 资源不存在语义 | **403(b) `FORBIDDEN`**（防枚举，不返回 404；与 403(a) body 相同，区别仅在无 `WWW-Authenticate`） | **404** `40401 PRODUCT_NOT_FOUND`（另有 403 `40302 PRODUCT_NOT_RELEASED`、410 `41001 PRODUCT_RELEASE_REVOKED`） | **404** `code=40401`（不区分不存在/未确认/歧义/draft） | **直接冲突**：403(b) vs 404。`CONTRACT_CONFIRMATION_REQUIRED` + `OWNER_DECISION_REQUIRED` |
| Correlation ID / 请求 ID | 响应体 `error.correlation_id`（每请求生成）；v4 未定义请求携带 `X-Request-Id` 的契约 | `X-Request-Id` 头（请求/响应，8–64 字符 `A-Za-z0-9_-`）+ 包内 `request_id` | 响应头 `X-Request-Id`（`req_<16hex>`）+ 包内 `request_id`；服务端日志关联上游 `correlation_id` | `CONTRACT_CONFIRMATION_REQUIRED`：v4 RS 是否读取调用方 `X-Request-Id` 作为 `correlation_id` 还是始终自生成，未在 v4 写明（Ds Bit `handlers.py` 需实测确认，本工单不连接服务） |
| 超时 / 限流 / 不可用 | v4 未规定客户端超时值、未定义 429/503 响应结构；Ds Bit 代码实测在 JWKS/DB/审计故障返回**空体 500** | 建议限流值均 `PROPOSED`；`42901 RATE_LIMITED` + `Retry-After`；列出 500/503 响应；IQ-12 限流配额与环境区分仍 `OPEN` | 上游异常统一映射 503 `50301`；预算参考 5000ms / 业务模拟 2×2000ms+200ms | `CONTRACT_CONFIRMATION_REQUIRED`：Ds Bit 正式 429 配额、`Retry-After` 单位（秒/HTTP-date）、JWKS 故障对外状态码（Q10d 明确“未确认”，不能断言一定是 500 空体） |

---

## 2. 体系 A 详表：`product.read` v4（`CONTRACT_FROZEN`）逐项契约矩阵

### 2.1 接口与请求规范

| 项目 | v4 冻结契约规定 | 代码现状佐证（`A-code`） | 待确认 / 风险 |
|---|---|---|---|
| 接口名称 | `product.read`（最小单文档读取） | FastAPI `read_product(document_id: str, request: Request)` | 用途单一：按文档标识读身份元数据，不是产品搜索/详情展示接口 |
| 方法 | `GET`（v3/v4 只读语义；代码 `@router.get`） | `@router.get("/product/read/{document_id}")` | 无写方法 |
| 路径 | v4 未改写路由路径；代码路由为 `/product/read/{document_id}`（无 `/api/v1` 前缀） | `app.py` 中 `app.include_router(router)` 未传 `prefix` | `CONTRACT_CONFIRMATION_REQUIRED`：外部网关/反向代理是否把该路由挂在 `/api/v1` 或域名前缀下、与 G0 `dsb.0668xgwl.com` 现有路由的关系（IQ-10 RQ-09 / C-06 / C-08） |
| 路径参数 | `document_id`（string，非空；仅作文档标识） | `document_id: str` 路径参数 | 路径参数需 URL 编码；长度上限/允许字符集 v4 正文未单列（`handlers.py` L1 参数校验细节以 Ds Bit 代码为准，未在本工单连接实测） |
| 查询参数 | 业务上仅允许路径标识；v4 §2.6 明确 URI query 中携带 Token（如 `access_token=`）返回 400 `INVALID_REQUEST`。Ds Bit `handlers.py` 注释声明 allow-listed 请求参数名为 `["document_id"]`（审计用 `request_parameter_names` 固定 `["document_id"]`） | `_AUDIT_REQUEST_PARAMETER_NAMES = ("document_id",)` | `CONTRACT_CONFIRMATION_REQUIRED`：额外无关 query 参数是忽略还是拒绝（由 RS 实现决定，未在 v4 冻结正文规定） |
| 请求头 | `Authorization: Bearer <token>` 唯一支持方式；`realm="dsbit-business-api"`；所需 scope=`product.read` | `_authenticate` → `TokenVerifier` → `_require_product_read_scope` | 禁止把 client_secret 当 Bearer 发；禁止重定向把 Authorization 带到其他主机 |
| 身份信息 | `aud = dsbit-business-api`；token `scope` 含 `product.read`；校验通过后调用方身份取 `azp`（Q10d 与 Ds Bit `jwt_verifier.py` 均取 `azp`） | `jwt_verifier.py` 要求 `azp` 非空 string，`VerifiedCaller(client_id=azp, scopes=...)` | 与本地 Keycloak audience mapper `dsbit-audience` 输出 `aud=dsbit-business-api` 匹配 |

### 2.2 200 成功响应 8 字段（继承 v3，v4 不变）

**外层结构**：裸 JSON 对象（直接为下列 8 个键的对象，**无** `code/data` 包裹）。键集合固定，不得夹带 `lifecycle_status` 或 `pending_reasons`/`evidence_ref` 等内部字段（`ProductMapper`/`DsBitIdentitySnapshot` 会拒绝 `lifecycle_status`，Ds Bit WP-04 文档亦确认不泄露内部字段）。

| 字段 | 类型 | 键必填 | 允许 `null` | 枚举 / 约束 | 说明与空值语义 | 站点映射现状 |
|---|---|---|---|---|---|---|
| `uid` | string \| null | 是 | 是 | 双 `CONFIRMED` 时非空；否则为 `null` | 产品身份标识（与 `pbk1` 组合合法性受 `IdentityAdmissibilityPolicy` 约束） | `DsBitIdentitySnapshot::$uid`（不输出到公开 `toSummary/toDetail`） |
| `pbk1` | string \| null | 是 | 是 | 双 `CONFIRMED` 时非空；否则为 `null` | 产品业务键候选形态；与候选 v1 `product_business_key` 的关系未书面确认 | `DsBitIdentitySnapshot::$pbk1`（不输出公开） |
| `brand` | string | 是 | **否** | 非空/字符串（代码校验 `is_string`） | 品牌文本 | `brandText`；展示用品牌名来自 `MorrishkDisplayData`，二者未做相等校验（仅校验 MPN 相等） |
| `mpn` | string | 是 | **否** | string 且 `!== ''` | MPN 原文/文本（`normalizer_version` 指示规范化规则） | `mpnText`，且必须与 `display->mpn` 的 `strtoupper(trim)` 一致 |
| `identity_status` | object | 是 | **否** | 见下方 2 个子键 | 两个独立身份维度，不合并为单枚举 | `brandStatus` / `mpnStatus` |
| └ `identity_status.brand_status` | string | 是（在 `identity_status` 内） | 否 | `CONFIRMED` \| `PENDING_BRAND` | 品牌确认状态；未知枚举抛 `ProviderProtocolException` | 直接映射 |
| └ `identity_status.mpn_status` | string | 是（在 `identity_status` 内） | 否 | `CONFIRMED` \| `PENDING` | MPN 确认状态（注意值是 `PENDING`，不是候选的 `PENDING_CONFLICT`/`INVALID`） | 直接映射 |
| `document_id` | string | 是 | 否 | 非空 string | 文档处理标识，**非产品身份**，不得对外公开 | 存于 `DsBitIdentitySnapshot`（内部用、缓存 tag），不进公开输出与日志 |
| `document_version` | string \| null | **是（键必须存在）** | 是 | string 或 null；无依据时为 `null` | 文档版本；站点 `toSummary`/`toDetail` 始终保留该键（AC-09） | 已正确映射到公开 `document_version`（注意 v4 的 `document_version` 是身份快照字段，站点详情页 `<dd>` 与 summary 均来自 `$this->identity->documentVersion`——`ProductView` 确实取 identity 的值） |
| `normalizer_version` | string | 是 | 否（类型 string） | 规范化规则版本标识 | 指示 `mpn`/`brand` 所用规范化版本（与 IQ-01 `MpnNormalizer` 衔接） | 存于快照，不输出到公开 summary |

**身份组合不变量**（v3 第三/四节 + `IdentityAdmissibilityPolicy` 实现一致）：
- `brand_status=CONFIRMED` 且 `mpn_status=CONFIRMED` ⇔ `uid !== null && uid !== '' && pbk1 !== null && pbk1 !== ''`；
- 任一维度非 `CONFIRMED` ⇔ `uid === null && pbk1 === null`；
- 违反组合属于非法响应/身份拒绝（`IdentityRejectedException` 或协议拒绝），不得公开。

### 2.3 错误响应、`WWW-Authenticate` 与校验顺序（v4 精确定义）

**通用错误体**（400/401/403 均为同一最小结构，body 仅 3 个字段）：

```json
{
  "error": {
    "code": "<见下表固定字符串>",
    "message": "<见下表固定常量>",
    "correlation_id": "<每请求生成的关联 ID>"
  }
}
```

| 场景 | HTTP | `error.code` | `error.message`（固定常量） | `WWW-Authenticate` 响应头（精确值） | 是否触达 Repository |
|---|---:|---|---|---|---|
| 请求无 Authorization 且未通过 query/form 传 token；或 `Authorization` 为非 Bearer（如 Basic） | **401** | `MISSING_CREDENTIALS` | `"Authentication credentials are required."` | `Bearer realm="dsbit-business-api"`（**不带** `error`/`error_description`） | 否（L1 前/中拦截） |
| Bearer 凭证语法正确（RFC 6750 §2.1）但 Token 值无效：**无法识别、签名错、过期、已撤销、audience/issuer 不符、对应 client 被禁用**（CC-2=B，所有原因不细分，对外响应按 AC-2 比较口径完全相同） | **401** | `INVALID_TOKEN` | `"The access token is invalid."` | `Bearer realm="dsbit-business-api", error="invalid_token", error_description="The access token is invalid."` | 否（L1 拦截） |
| 认证请求格式错误：① `Bearer` 后无 token / 只有空白 / token 含非 `b64token` 字符；② 多个 `Authorization` 头或一个请求多个 Bearer；③ 多种方式同时传 token（如头+query）；④ 仅用 URI query 传 token；⑤ 仅用 `application/x-www-form-urlencoded` body 传 token | **400** | `INVALID_REQUEST` | `"The authentication request is malformed."` | `Bearer realm="dsbit-business-api", error="invalid_request", error_description="The authentication request is malformed."` | 否（L1 **之前**的请求格式检查） |
| 403(a)：已通过 L1 认证，但 token 缺少 `product.read` scope | **403** | `FORBIDDEN` | v3 固定 `FORBIDDEN` message（与 403(b) body **无区别**） | `Bearer realm="dsbit-business-api", error="insufficient_scope", error_description="The access token lacks the required scope.", scope="product.read"` | 否（L2 拦截） |
| 403(b)：已通过 L1 认证与 L2 `product.read` scope 后，在 L3 资源层被拒绝（D-28：无权限、**资源不存在**、越权访问） | **403** | `FORBIDDEN` | 与 403(a) body **完全相同** | **不带 `WWW-Authenticate` 头** | 是（L3 资源层；但响应不区分不存在与资源拒绝） |

**顺序与防枚举细则**：
- 判定顺序：**先检查 query/form token 与多凭证/格式问题（→400），再看是否有可用 Bearer 认证信息（无 → 401 `MISSING_CREDENTIALS`），再做 Token 值校验（无效 → 401 `INVALID_TOKEN`），再做 L2 scope（缺 → 403(a)），最后 L3 资源查询/资源层判断（拒绝或不存在 → 403(b)）**。
- 401/403(a) 的 body 与响应时序不得随目标资源是否存在而变化；挑战头中 `realm/error/error_description/scope` 全部为服务端固定常量（禁止拼接输入）、quoted-string、参数最多一次、无 `error_uri`、无 CRLF/控制字符、每响应最多 1 个 `WWW-Authenticate` 头。
- `500 空体`、`422`、`404` **均不在 v4 契约内**（422 若出现属框架默认业务参数行为，不是 v4 契约响应）。
- **与 Ds Bit 代码现状的核对披露**：
  - `A-code`（`jwt_verifier.py` / `handlers.py`）实现了上述 RS256 验签、401/403/400 映射与空体 500 内部错误路径；WP-03 文档列出 16 个 HTTP 场景测试（含缺少 Authorization、Bearer 格式错、JWT 格式错、错误签名、过期、iss/aud 不符、缺 scope、未知 kid、记录不存在 403 等）。
  - **但 `jwt_verifier.py` 第 55 行附近注释明确**：“JWKS cache unavailable during refresh cooldown — fail closed, never fall back to an expired cache and never emit a contract 401”（Q10d §4.3 待决项）；WP-03/WP-04 文档披露 JWKS 不可用、DB 故障、跨表歧义、成功审计写入失败时返回**空体 500**（外部形态仍属 Owner 未决项）。
  - 因此：Morrishk 真实 Client 不能只按 v4 的 400/401/403 写 `switch`，必须处理 **HTTP 500 空体**（及其他非契约响应）→ 归为上游不可用而非伪造业务结论；同时 Q10d 关于 JWKS/验签依赖故障对外状态码/响应体尚未获 Owner 最终确认。

---

## 3. 体系 B 详表：Business API 候选 v1（`CANDIDATE_NOT_FROZEN`，仅分析输入）

### 3.1 16 个端点完整清单（直接从 `ACAB` `contract/openapi.candidate.v1.json` 只读提取核对）

Base path：`/api/v1`。除 `POST /oauth/token` 外均要求 OAuth2 Bearer scope（下表“Security scopes”为 OpenAPI `security` 原值）。路径参数 `product_business_key` / `taxonomy_id` / `category_id` 均为必填路径参数。

| # | 方法 + 路径（相对 `/api/v1`） | operationId | 层级 | Scope（候选值） | 查询 / 特殊头参数（默认 / 枚举） | 响应状态码（候选 OpenAPI 声明） |
|---|---|---|---|---|---|---|
| 1 | `POST /oauth/token` | `issueToken` | `V1_REQUIRED` | 无（HTTP Basic `client_secret_basic` 约束） | 无 query（body 为 grant_type 等表单，细节以 OAuth 契约为准） | 200, 400, 401, 429, 500 |
| 2 | `GET /products/search` | `searchProducts` | `V1_REQUIRED` | `product.read` | `mpn` (string), `brand` (string), `mpn_match` (`exact`默认/`loose`), `identity_state` (`CONFIRMED/PENDING_BRAND/PENDING_CONFLICT/INVALID`), `updated_since` (string), `release_state` (`RELEASED`默认/`REVOKED`/`PENDING`), `taxonomy_id`, `category_id`, `include_unreleased` (bool，默认 `false`), `limit` (int，默认 50，最大 200), `cursor` (string)；Header `If-None-Match` | 200, **304**, 400, 401, 403, **422**, 429, 500, **503** |
| 3 | `GET /products/{product_business_key}` | `getProduct` | `V1_REQUIRED` | `product.read` | Header `If-None-Match` | 200, **304**, 400, 401, 403, **404**, **410**, 429, 500, 503 |
| 4 | `GET /products/{product_business_key}/status` | `getProductStatus` | `V1_REQUIRED` | `product.publish.read` | Header `If-None-Match` | 200, 304, 401, 403, 404, 429, 500 |
| 5 | `GET /products/{product_business_key}/versions` | `listProductVersions` | `V1_REQUIRED` | `product.version.read` | `limit` (默认 50，最大 200), `cursor` | 200, 400, 401, 403, 404, 410, 429, 500 |
| 6 | `GET /products/{product_business_key}/evidence` | `listProductEvidence` | `V1_REQUIRED` | `product.evidence.read` | `limit` (默认 50，最大 200), `cursor` | 200, 400, 401, 403, 404, 410, 429, 500 |
| 7 | `GET /products/{product_business_key}/categories` | `getProductCategories` | `V1_REQUIRED` | `product.category.read` | `internal_only` (bool，默认 `false`)；Header `If-None-Match`。扩展说明 `x-special-gate`：未发布产品→403 `PRODUCT_NOT_RELEASED`；`internal_only=true` 无 `product.publish.read`→403 `INSUFFICIENT_SCOPE` | 200, 304, 401, 403, 404, 410, 429, 500 |
| 8 | `GET /taxonomies` | `listTaxonomies` | `V1_REQUIRED` | `product.category.read` | `limit` (默认 50，最大 200), `cursor`, `status` (`PUBLISHED`/`DEPRECATED`) | 200, 400, 401, 403, 429, 500 |
| 9 | `GET /taxonomies/{taxonomy_id}` | `getTaxonomy` | `V1_REQUIRED` | `product.category.read` | Header `If-None-Match` | 200, 304, 401, 403, 404, 410, 429, 500 |
| 10 | `GET /taxonomies/{taxonomy_id}/version` | `getTaxonomyVersion` | `V1_REQUIRED` | `product.version.read` | Header `If-None-Match` | 200, 304, 401, 403, 404, 429, 500 |
| 11 | `GET /taxonomies/{taxonomy_id}/categories` | `listCategories` | `V1_REQUIRED` | `product.category.read` | `mode` (`flat`默认/`tree`), `updated_since`, `status` (`PUBLISHED`/`DEPRECATED`), `limit` (默认 50 最大 200), `cursor`；Header `If-None-Match`（注意声明了 **413**） | 200, 304, 400, 401, 403, 404, **413**, 429, 500 |
| 12 | `GET /taxonomies/{taxonomy_id}/changes` | `listTaxonomyChanges` | **`V1_OPTIONAL`** | `product.version.read` | `since_version` (int), `limit`, `cursor` | 200, 400, 401, 403, 404, 429, 500 |
| 13 | `GET /categories/{category_id}` | `getCategory` | `V1_REQUIRED` | `product.category.read` | Header `If-None-Match` | 200, 304, 401, 403, 404, 410, 429, 500 |
| 14 | `GET /categories/{category_id}/children` | `listCategoryChildren` | `V1_REQUIRED` | `product.category.read` | `limit`, `cursor` | 200, 400, 401, 403, 404, 410, 429, 500 |
| 15 | `GET /categories/{category_id}/ancestors` | `listCategoryAncestors` | **`V1_OPTIONAL`** | `product.category.read` | 无（路径参数外） | 200, 401, 403, 404, 410, 429, 500 |
| 16 | `GET /categories/{category_id}/products` | `listCategoryProducts` | **`V1_OPTIONAL`** | `product.category.read` | `limit`, `cursor` | 200, 400, 401, 403, 404, 410, 429, 500 |

**核对要点（防止候选稿被误读为已定契约）**：
- 3 个 `V1_OPTIONAL` 中，`GET /categories/{category_id}/products` 正对应 `INTEGRATION_OPEN_QUESTIONS.md` 里仍为 **`OPEN`** 的 **IQ-16（是否需要 `categories/{id}/products`，目标 Phase 1 `NON_BLOCKING`）**。在 IQ-16 裁定前不能把它当必备接口。
- `/products/search` 在 OpenAPI 中声明了 **422** 与 **503**，而 v4 明确 422 不在契约内——再次证明两套体系错误模型独立，不可混用。
- 候选代码实现状态：`icpdf-extractor` `src/` 下检索不到 `/products/search`、`product_business_key` 或 `/products` 路由——**候选 v1 的 16 个端点目前在 Ds Bit 本地代码中均无对应实现**（Ds Bit 代码只实现了 `/product/read/{document_id}`）。`CONTRACT_CONFIRMATION_REQUIRED` + WP-06 标 `MISSING`/`NOT_AUTHORIZED`。

### 3.2 候选响应模型与站点字段映射差距

| 候选 Schema | 已核对 `required` / 属性（来自 `openapi.candidate.v1.json`） | 与站点 `ProductView` 字段差距 |
|---|---|---|
| `Product`（`GET /products/{product_business_key}` 的 data 候选模型） | `required`: `product_business_key, identity_state, identity, technical, categories, documents, release, updated_at, data_version` | 有技术参数 `technical`、文档引用 `documents`、发布 `release`；但**没有** `slug`、`price`、`stock`（qty/status）、品牌 `slug/id`、SEO `description`、`image_url`、`status(active/inquiry_only/draft)` |
| `ProductRef`（`GET /products/search` 列表元素候选模型） | `required`: `product_business_key`；属性：`product_business_key, mpn_norm, brand_norm` | 列表项只有键与规范化名称——站点搜索卡片所需的标题描述、品牌展示名/slug、封装、库存、价格、图片、slug **全部缺失**，若实时拉取必须再逐条请求详情（N+1 放大）或改由本地库提供 |
| `Identity` | `required`: `mpn_raw, mpn_norm, brand_raw, brand_norm, normalizer_version`；可选枚举 `identity_scope` (`DEVICE/BOARD/ONBOARD_DEVICE/UNKNOWN`)、`product_type` (`IC/BOARD/MODULE/UNKNOWN`) | 无 `uid`/`pbk1` 字段；`identity_state` 是顶层单枚举（`CONFIRMED/PENDING_BRAND/PENDING_CONFLICT/INVALID`），与 v4 双维度枚举不兼容 |
| `IdentityState` / `VisibleState` | `IdentityState`: `CONFIRMED / PENDING_BRAND / PENDING_CONFLICT / INVALID`；`VisibleState`: `DRAFT / IN_REVIEW / RELEASED / WITHDRAWN` | 与查询参数 `release_state` 枚举 `RELEASED/REVOKED/PENDING` 又不同（`WITHDRAWN` vs `REVOKED` vs `PENDING`）——候选内部即存在**状态命名空间不一致（B6）**；`ProductStatus` 模型为 `{product_business_key, gates{state:...}, visible_state, updated_at}`（`Gate` 枚举与三命名空间映射需确认） |
| `TokenResponse` / `OAuthError` | `TokenResponse` required：`access_token, token_type, expires_in, scope`；`OAuthError` required：`error`（枚举 `invalid_request/invalid_client/invalid_scope/unsupported_grant_type`） | `TokenResponse` 形状与 Keycloak 标准响应兼容（Keycloak 另返回 `token_type=Bearer`，无 refresh_token 取决于 client 配置）；`OAuthError` 与 Q3b（RFC 6749 §5.2）一致，但候选 §8 的 opaque/900s/900s TTL/RFC7009 撤销端点描述与现行 Q4/Q2a/Q3a/K1 决策冲突（以 Owner 已签署决策为准） |
| `ErrorEnvelope` / `ErrorMeta` | `ErrorMeta` required：`error_key, retryable, degraded_allowed`（可选 `field, missing`）；外层 `{code,message,data,request_id,meta}` | `IQ-09`（错误响应包最终形状）在 `ACAB` `DECISION_REGISTER.md` §2 与 §2.5 中仍为**空白行 `OPEN`**，故候选包络尚未获最终裁定 |

### 3.3 候选整型错误码表（`API_CONTRACT_CANDIDATE_v1.md` 口径，`CANDIDATE_NOT_FROZEN`）

| HTTP | 候选 `code` | `error_key` / 名称 | 含义与特殊约束 | 与 v4 / Morrishk 当前处理冲突 |
|---:|---:|---|---|---|
| 400 | `40001` | `INVALID_ARGUMENT` | 请求参数不合法 | 与 v4 `400 INVALID_REQUEST`（仅认证格式错误，字符串 code）用途不同；与 Morrishk 自身 400 `40001` 数值碰巧相同但层级不同 |
| 401 | `40101` / `40102` | `INVALID_TOKEN` / `TOKEN_EXPIRED` | 候选区分了 token 过期（40102） | v4 `INVALID_TOKEN` **明确不区分过期与其他无效原因**（CC-2=B） |
| 403 | `40301` | `INSUFFICIENT_SCOPE` | scope 不足 | v4 用字符串 `"FORBIDDEN"` + 挑战头 `insufficient_scope` 表达（无整型 40301） |
| 403 | `40302` | `PRODUCT_NOT_RELEASED` | 产品存在但未发布 | v4 把资源层拒绝/不存在统一归入 403(b) `FORBIDDEN` 防枚举；若 40302 暴露“产品存在但未发布”，**防枚举语义比 v4 弱**（泄露存在性），需安全与 Owner 确认 |
| 404 | `40401` | `PRODUCT_NOT_FOUND` | 产品不存在 | 与 v4 “不存在返回 403(b)、不返回 404”直接冲突 |
| 410 | `41001` | `PRODUCT_RELEASE_REVOKED` | 发布被撤回；`meta.degraded_allowed=false`：**必须立即停止展示且不得读取缓存** | Morrishk 当前无 410 处理、60s 缓存不会立即清除；v4 无此码 |
| 429 | `42901` | `RATE_LIMITED` | 限流，携带 `Retry-After`；配额建议值均为 `PROPOSED`（IQ-12 限流部分 OPEN） | v4 未定义 429；Morrishk 当前无 429 分支 |

---

## 4. 接口契约 → Morrishk 站点能力映射总矩阵（差距一目了然）

| Morrishk 站点现有能力（`fd25ab5`） | 若只用体系 A（`product.read` v4）能否支撑 | 若用体系 B（Business API 候选 v1）能否支撑 | 结论与决策需求 |
|---|---|---|---|
| 详情 `GET /api/v1/models/{mpn}`（按 MPN 定位唯一产品，返回 slug/desc/brand/package/stock/price/status/doc_version + detail 字段） | **不能直接支撑**：①v4 入参是 `document_id`，站点手里只有 `mpn`，缺少“MPN → document_id”的解析接口；②v4 无 display/price/stock/slug 字段；③多文档同产品规则与 `ProductLocator` 冲突 | **部分支撑（需组合+本地数据）**：候选详情路径键是 `product_business_key`（站点需先有 `mpn → product_business_key` 解析或按 `mpn` 精确 search）；`Product` 有 `identity/technical/documents/release`，但仍缺价格/库存/站点 slug 等展示字段（需 Morrishk 本地库补齐） | `OWNER_DECISION_REQUIRED`（MPN 详情定位模型 + 展示数据真源）；`CONTRACT_CONFIRMATION_REQUIRED`（键编码与 search 参数） |
| 搜索 `GET /api/v1/search`（`q` 前缀/子串匹配 + brand/category/package/stock/price 过滤 + 排序 + facets + `synth:` 游标） | **不能支撑**：v4 只有单文档读取，无搜索、无分页、无 facets | **部分支撑但参数缺口大**：候选 `/products/search` 有 `mpn`+`mpn_match(exact/loose)`、`brand`、`taxonomy_id/category_id`、`release_state`、游标与 `limit≤200`；但无 `q` 自由前缀语义保证（IQ-20 模糊查找 OPEN）、无 package/stock/price/sort 参数，`ProductRef` 列表元素不含卡片展示字段，facets 未确认 | `OWNER_DECISION_REQUIRED`（实时搜索 vs 本地库检索；过滤/排序/facets 取舍）+ `CONTRACT_CONFIRMATION_REQUIRED`（游标、IQ-20、facets、返回字段） |
| 首页 `GET /api/v1/home`（推荐型号 + 分类导航 + banner/entry） | **不能支撑**推荐列表 | `/products/search`（`release_state=RELEASED`）可给 `product_business_key` 列表但非完整卡片；分类需走 `/taxonomies` + `/taxonomies/{id}/categories`（`product.category.read` scope），且 IQ-02 PM 种子未交、IQ-03 等 OPEN | `OWNER_DECISION_REQUIRED` + `CONTRACT_CONFIRMATION_REQUIRED` |
| 型号联想 `/suggest`、批量 `/models`、分类详情 `/categories/{slug}` | v4 均无对应能力 | 候选无专门 `/suggest`；批量 `/models` 在候选 16 paths 中也**没有**批量 POST/GET 端点；分类详情可用 `/categories/{category_id}`（但键是 `category_id` 非站点 `slug`） | 属站点内部 OpenAPI 尚未实现项；是否纳入本期真实接入范围须 `OWNER_DECISION_REQUIRED`（避免范围蔓延） |
| 询盘 `POST /api/v1/inquiries`（本地合成幂等） | 无关（v4 只读产品） | 候选 16 paths 中**无询盘/Lead 提交端点** | 本期保持本地 Mock 不动（`MOCK_EXISTING`），不在真实 Provider 工单范围内；若未来外发须单独工单与授权 |

---

## 5. 契约不可混用清单（实施红线）

1. **禁止把 v4 的 200 裸八字段 JSON 与候选 v1 的 `{code,message,data,...}` 包络混写解析器**：两者 `code` 类型不同（v4 无外层 `code`、错误用字符串 `error.code`；候选用整型 `code`）。必须由最终选定的上游契约版本决定唯一解析器，并对未知字段做白名单处理（`DsBitIdentitySnapshot` 拒绝 `lifecycle_status` 的严格策略可复用于 v4 轨道）。
2. **禁止把候选 §8 的 opaque / TTL 900s / skew 60s / RFC7009 撤销端点当作有效认证要求**：与 Owner 已签署的 JWT（Q4）、TTL 300s（Q2a）、Keycloak（Q3a）、`CLOCK_SKEW_SECONDS = 0`（Q10d）、无撤销名单自然过期（K1 Option A）冲突，应以最新 Owner 签署决策为准。
3. **禁止把 v4 的 scope `product.read` 与候选的 `product.publish.read`/`product.version.read`/`product.evidence.read`/`product.category.read` 混同**：当前本地 Keycloak realm 只配置了 `product.read` 与 `evidence.read` 两个 scope；申请额外 scope 前必须先由 Ds Bit 确认最终 scope 表并在 AS 侧创建对应 client scopes。
4. **禁止假设资源不存在一定返回 404（或一定返回 403）**：v4 返回 403(b) 防枚举，候选返回 404，Morrishk 自身对前端返回 404。在 Ds Bit 书面确认最终上游契约前，HTTP Client 不得硬编码其中一种为唯一事实。
5. **禁止把 `document_id` 暴露到 Morrishk 浏览器 URL、JSON、JSON-LD、sitemap 或日志**（`fd25ab5` 安全不变量），同时也不得假定可以用 `document_id` 作为候选 Business API 的产品路由键（IQ-01 明确禁止）。
6. **禁止引用旧 IQ 状态当作最新结论**：`INTEGRATION_OPEN_QUESTIONS.md` 在 `origin/main`（`ACAB`，v1.4，2026-12-22）与主检出 `c3b6935`（blob `6df7064…` vs `e633f2c…`）内容不同；且 2026-12-22 文档中的 `Q3a = D（暂缓）`、`Q10c = OPEN`、`Q10d = OPEN` 已被 **2026-12-24** 的 `OWNER_DECISION_Q3A_Q10C_Q10D_20261224.md` 取代（Q3a 已定为自托管 Keycloak，Q10d 已定 JWT RS256 验签参数，Q10c 附前置条件已定域名表）。引用 IQ 状态时必须同时标注文件版本、来源提交与日期。

详细未决问题、责任方与所需书面证据见 `CONTRACT_OPEN_QUESTIONS.md`。
