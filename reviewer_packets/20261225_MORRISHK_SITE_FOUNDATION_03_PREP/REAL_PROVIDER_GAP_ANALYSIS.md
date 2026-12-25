# WP-02 真实 Ds Bit Provider 接入差异分析（REAL_PROVIDER_GAP_ANALYSIS）

| 项 | 值 |
|---|---|
| 所属工单 | `WO-MORRISHK-SITE-FOUNDATION-03`（Owner 本人 2026-12-25 批准，方案 A，仅本地准备，暂不 push） |
| 固定基线 | `morrishk-site` `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`（`OWNER_ACCEPTED` / Reviewer `PASS_WITH_DISCLOSURE`） |
| 分析性质 | 差异分析与后续实施准备，**不假定 Ds Bit 已提供任何尚未确认的接口、字段、能力或行为**，不启动真实接入 |
| 状态边界 | `INTEGRATION_PREPARATION_DELIVERED`。不代表真实 Provider 实施授权或真实服务已连接 |

## 标签口径说明

严格按工单 WP-02 要求使用以下四类标签（每项子条目给一个**主标签**，并在必要时在同行注明关联次标签，便于 Reviewer 检索单一标签）：

| 标签 | 含义 |
|---|---|
| `MOCK_EXISTING` | `fd25ab5` 的 Mock/Service/缓存/安全框架中**已经存在**的代码、机制或行为契约，真实接入时应复用或保持 |
| `REAL_PROVIDER_REQUIRED` | Mock 中**不存在**（或仅有离线假实现/逻辑模拟），真实 Provider 实施时必须**新增代码/适配能力**才能工作的部分 |
| `CONTRACT_CONFIRMATION_REQUIRED` | 行为、字段、状态码、参数、超时/限流/游标等**取决于 Ds Bit 接口契约或外部技术事实**，当前契约缺失、未冻结或多份契约冲突，须 Ds Bit 侧书面确认（部分还需 Reviewer 核对） |
| `OWNER_DECISION_REQUIRED` | 涉及业务规则、安全/发布策略、架构方向、身份/回退/缓存新鲜度权衡或改变既有 Owner 决策的**业务/治理决策**，必须由 Owner 书面裁定 |

---

## 0. 前置结论：三方参照系与五个结构性鸿沟

本分析以 `fd25ab5` Mock 实现为起点，对照两个不同层级的 Ds Bit 契约体系（详见 `DSBIT_INTERFACE_CONTRACT_MATRIX.md`）：

- **契约体系 A（`CONTRACT_FROZEN`）**：`product.read` 最小单文档读取契约 v4（2026-12-12 Owner 冻结 r4）。单文档读取、8 个身份/文档元数据字段、防枚举 403(b)（资源不存在也返回 403 且无挑战头）、字符串 `error.code` 错误包。Ds Bit 本地分支代码路由为 `GET /product/read/{document_id}`。
- **契约体系 B（`CANDIDATE_NOT_FROZEN`）**：Business API 候选 v1（`API_CONTRACT_CANDIDATE_v1.md` + `openapi.candidate.v1.json` v1.5，2026-12-22）。Base path `/api/v1`，按 `product_business_key`（`MPN + Brand`）标识产品，含 `/products/search` 等 16 paths（13 `V1_REQUIRED` + 3 `V1_OPTIONAL`），整型 `code` 包、404/410 资源语义、`product.*.read` scope 系列，以及“同步入 Morrishk 本地库、公开页面不实时依赖 Ds Bit”的架构方向（候选设计 README §3.5）。**本工单严格将其作为分析输入，绝不提升为 Ds Bit 最终确认契约。**

在此之上存在五个必须先收敛的结构性鸿沟：

### 鸿沟 G1：单文档端口 vs 站点列表/搜索/首页能力，且 `DsBitProductProvider` 未接入生产链路
- `MOCK_EXISTING`：`ProductViewRepository`（`findPublicByMpn` + `searchPublic`）是 `ProductViewService` 的唯一数据源；`DsBitProductProvider` 只有 `readByDocumentId(string $documentId): array`，且生产代码零调用（`ProductServiceFactory` 固定返回 `DisabledDsBitProductProvider`）。
- 测试中的 `FakeProductViewRepository` 依赖 `FakeDsBitProductProvider::fixtureDocumentPairs()` **预先枚举全部 document_id** 并在构造时全量同步到内存 store——真实环境没有这个方法，上游也没有“列出全部 document_id”的 v4 接口。
- 若真实数据源只有 v4 `product.read`：站点 `/search`、`/home` 推荐区、目录列表、facets **没有上游数据来源**（`REAL_PROVIDER_REQUIRED` + `OWNER_DECISION_REQUIRED`）。
- 若未来采用候选 v1 `GET /products/search`：其返回列表项 `ProductRef` 的必需字段只有 `product_business_key`（可选 `mpn_norm`、`brand_norm`），并不直接返回站点 `toSummary()` 所需的 `slug/description/brand{id,name,slug}/package/stock/status/price/document_version`——还需要详情读取（产生 N+1 上游调用放大）或本地同步库聚合（`OWNER_DECISION_REQUIRED` + `CONTRACT_CONFIRMATION_REQUIRED`）。

### 鸿沟 G2：身份键与多文档规则冲突（`document_id` vs `MPN+Brand`，多文档剔除 vs 同一身份多来源）
- IQ-01（2026-11-17 书面裁定，已登记于 `DECISION_REGISTER.md` / `INTEGRATION_OPEN_QUESTIONS.md`，但**签署列仍为“待签署”、独立 Reviewer 验收 `PENDING`**）：废弃 `doc-id` 作为跨系统产品主键，采用 `MPN + Brand`（唯一键 `(mpn_norm, brand_norm)`），`product_business_key` 编码（候选 `pbk1_<sha256>`）与 `MpnNormalizer` 规则细节（候选 `MPN-NORM-v1`）仍属设计待定/`PROPOSED`；候选 v1 明确 `document_id` **不得**出现在产品路由。
- 而 v4 `product.read` 的输入恰好是 `document_id`，输出中的 `document_id` 仅是文档标识而非产品身份（`identity_status` + `uid/pbk1` 才表达产品身份）。
- **多文档规则直接冲突**：`fd25ab5` 的 `ProductLocator` 把“同一规范化 MPN 对应不同 `document_id`”一律视为歧义整组剔除（SYN-012 安全用例）；但 IQ-01 §2.1 明确规定：**“同一 `(mpn_norm, brand_norm)` 对应多个来源文档 → 文档可关联同一产品业务身份，但不得因此生成多个产品身份。”** 在真实数据中，同一产品的两份 datasheet/版本文档共享同一 `uid/pbk1` 但 `document_id` 不同，若照搬 `ProductLocator` 按 `document_id` 计数，会把合法产品全部误杀！
  - 标签：`OWNER_DECISION_REQUIRED`（关联 `CONTRACT_CONFIRMATION_REQUIRED`）。必须明确：多文档消歧应基于 `uid/pbk1`（或 `product_business_key`）而非 `document_id`，且详情版本选择/合并规则是什么。

### 鸿沟 G3：展示与商业字段（`MorrishkDisplayData`）在上游无权威来源
- v4 八字段**完全不含**：`slug`、`description`、`brand` 展示对象（`id/name/slug`）、`category`、`package`、`stock`（`status/label/icon/qty/lifecycle`）、`price`（`currency/from/tiers`）、展示 `status`（`active/inquiry_only/draft`）、`series`、`mount_type`、`rohs`、`params`、`documents` 展示列表、`docs_state`、`alternatives`、`image_url`。
- 候选 v1 `Product` 模型字段为：`product_business_key, identity_state, identity, technical, categories, documents, release, updated_at, data_version`——包含技术参数（`technical`）、文档引用（`documents`）与发布信息（`release`），但**依然没有**站点展示所需的库存数量/状态、价格阶梯、slug、品牌 slug/id、SEO description、`inquiry_only` 商业状态等字段；且候选 README §3.5 与 IQ-13 指向“这些数据在 Morrishk 新平台业务数据库 `pd_*` / Morrishk 本地侧”。
- 标签：`OWNER_DECISION_REQUIRED`（字段归属与真源）+ `CONTRACT_CONFIRMATION_REQUIRED`（上游 `technical/documents/release/identity` 具体映射到 `ProductView` 哪一字段、单位与空值规则）。

### 鸿沟 G4：资源不存在/撤回/权限的语义三方互斥
- v4：资源不存在或资源层拒绝一律 **403(b) `FORBIDDEN`**（body 与 403(a) 完全相同，**不带 `WWW-Authenticate`**，防枚举不返回 404）；无 410、无 404。
- 候选 v1：**404** `40401 PRODUCT_NOT_FOUND`、**403** `40302 PRODUCT_NOT_RELEASED`、**410** `41001 PRODUCT_RELEASE_REVOKED`（`degraded_allowed=false`：立即停止展示且不得读缓存）、**403** `40301 INSUFFICIENT_SCOPE`。
- Morrishk 当前对外：未找到/未公开/歧义一律 **404 `40401`**；任何 `ProviderException` 一律 **503 `50301`**（上游 403(a)/403(b) 在 Mock 中统一变成 `ProviderForbiddenException` → 503）。
- 标签：`CONTRACT_CONFIRMATION_REQUIRED`（上游最终采用哪套状态码/防枚举策略）+ `OWNER_DECISION_REQUIRED`（Morrishk 对外 404 vs 503 vs 410 策略、防枚举边界是否改变；以及 v4 的 403(a)/(b) 只能靠 `WWW-Authenticate` 区分——body 无区别，Client 必须解析挑战头）。

### 鸿沟 G5：架构方向冲突（本地同步库 vs 实时拉取）与 IQ-13 目标系统偏差
- 候选设计 README §3.5：公开详情页**不实时依赖** Ds Bit，页面只读本地库与缓存；通过同步游标（`updated_since` / `listChanges` 等）+ 撤回流同步入本地库。
- `fd25ab5` 站点：同步实时拉取模型（`Browser → Next.js → Yii2 → ProductViewService → Repository`），无数据库（`db` 组件未注册，`/health` `db=down`），60s 文件缓存。
- IQ-13（已登记、待签署/Reviewer `PENDING`）：对接目标仅为 Morrishk **新平台业务数据库**（`pd_*`），不是旧站数据库；而 `fd25ab5` 是在既有 Yii2 代码库上新增的独立无 DB `/api/v1` 入口。
- 标签：`OWNER_DECISION_REQUIRED`。必须明确：下一阶段真实 Provider 是运行在 `fd25ab5` 这套实时拉取 `/api/v1` 上，还是演进为“本地同步存储 + 读取仓储”模型；目标系统与 IQ-13 新平台的关系如何衔接。

---

## 1. 真实 HTTP 请求与响应处理

| 编号 | 差异项 | 基线现状（`fd25ab5`） | 真实 Provider 所需变化 / 待确认内容 | 标签 |
|---|---|---|---|---|
| 1.1 | HTTP 客户端实现与装配 | 生产代码 0 HTTP Client（静态扫描禁止 Guzzle/curl）；`DisabledDsBitProductProvider` 零属性；`DsBitProductProvider` 未接入 `ProductViewRepository` | 新增受控 HTTP Client 实现（如基于 Yii/Guzzle/curl 的专用适配器）并实现 `DsBitProductProvider` 或新的上游搜索端口；在 `ProductServiceFactory` 中显式设计依赖注入（HTTP Client、TokenProvider、配置、时钟），替换零 I/O 禁用实现，但必须保留配置层 fail-closed 开关 | `REAL_PROVIDER_REQUIRED` |
| 1.2 | Base URL、路径与参数编码 | 无出站 URL 构造；站点入参 MPN 支持 `+`、`/`（`SYNTH-SPECIAL+1/2`），由 Yii 路由解码一次 | Base URL 按环境配置且禁止硬编码；路径段必须正确 RFC 3986 百分号编码（防 MPN 含 `/` 截断路径）；禁止在 query/form 中携带 Token（v4 §2.6 明确返回 400 `INVALID_REQUEST`）；若调用候选 `/products/search`，参数名与 `mpn_match/release_state` 等需按确认契约序列化 | `REAL_PROVIDER_REQUIRED`<br>`CONTRACT_CONFIRMATION_REQUIRED` |
| 1.3 | 请求头构造 | 上游无调用；下游 `BaseApiController` 生成 `X-Request-Id` | 仅通过 `Authorization: Bearer <access_token>` 发送凭证（v4 唯一支持方式）；`Accept: application/json`；若透传请求关联头，需确认上游是否支持 `X-Request-Id`（v4 未约定；候选 v1 定义 `X-Request-Id` 8–64 字符 `A-Za-z0-9_-`，当前 `req_<16hex>` 长 20 字符合字符集但上游是否回显/接受未确认） | `REAL_PROVIDER_REQUIRED`<br>`CONTRACT_CONFIRMATION_REQUIRED` |
| 1.4 | 响应解析、大小限制与 TLS 校验 | `Mock` 中仅对固定字符串 `json_decode`；无字节流/Content-Type 检查 | 强制校验 HTTPS（非本机 loopback 禁止明文 HTTP，且关闭不安全的 SSL verify 绕过）；限制响应体最大字节数（防超大响应撑爆内存）；限制重定向（不跟随到非白名单主机，防 Bearer 泄露给第三方——Q10d 对 JWKS 明确“不跨主机重定向”，API Client 同理禁止跨主机转发 Authorization）；校验 Content-Type 与 JSON 顶层类型；区分空体响应（如 Ds Bit 实测的空体 500）与 JSON 错误体 | `REAL_PROVIDER_REQUIRED` |
| 1.5 | 传输层安全与防 SSRF/配置误指向 | `PRODUCT_DATA_PROVIDER` 非 mock 一律阻断 | 环境 URL 使用服务端配置白名单/固定映射（避免任意环境变量把 prod Client 指向恶意主机并携带 prod Token 外发）；凭证与目标环境绑定校验（IQ-21：非生产凭证严禁指向生产域名/数据） | `REAL_PROVIDER_REQUIRED` |

---

## 2. 请求超时、连接失败和服务端异常

| 编号 | 差异项 | 基线现状（`fd25ab5`） | 真实 Provider 所需变化 / 待确认内容 | 标签 |
|---|---|---|---|---|
| 2.1 | 连接超时与单次读取超时分离 | Mock `simulateBoundedTimeout` 用逻辑 `consume(2000)` 模拟单次读取超时；未区分 TCP connect 与 TTFB/读取 | 在 HTTP Client 中显式设置 `connect_timeout` 与 `timeout`（或 cURL `CONNECTTIMEOUT_MS`/`TIMEOUT_MS`），且单次总超时受外层 `ProviderCallBudget` 剩余预算约束；处理 DNS 解析失败、连接拒绝、连接重置、TLS 握手失败并转换为脱敏 `ProviderTimeoutException` 或上游不可用类别（不暴露 IP/内部主机名给浏览器） | `REAL_PROVIDER_REQUIRED` |
| 2.2 | 5000ms 总预算的真实执行 | `ProviderCallBudget` 已存在（5000ms），测试验证了 500+200+2000×2=4700ms 数学模型，但真实 HTTP 调用未接入预算循环 | 每次发起 HTTP 尝试前检查 `canStart($opTimeoutMs, $backoffMs)`；把单调时钟（`hrtime(true)`，避免 NTP 校时导致 `microtime` 跳变）剩余预算注入 HTTP Client 超时参数；确保总预算与 `ProductViewService::REFRESH_WAIT_TIMEOUT_MS=5000`（等待者超时）协调——若 leader 上游预算为 5000ms，等待者会在 leader 写入缓存前就先 500ms 边界超时，需调整预算配比（例如上游总预算 + Token 获取时间 < 5000ms 等待窗口，或上调等待窗口） | `REAL_PROVIDER_REQUIRED`<br>`OWNER_DECISION_REQUIRED` |
| 2.3 | 上游 5xx 与空体 500 | Mock 无 5xx 场景（故障全映射为 503 `50301`） | v4 契约**不包含 500 空体**；但 Ds Bit 本地分支 `product.read` WP-03/WP-04 实际在 DB 不可用、JWKS 不可用、跨表歧义、成功审计写入失败时返回**空体 HTTP 500**（文档明确“JWKS 不可用的 HTTP 500 空响应外部形态仍属 Owner 未决项”）。因此真实 Client **必须**健壮处理空体/非 JSON 500 与 502/503/504，映射为上游不可用 `ProviderException`（不崩溃为未捕获 `JsonException`/TypeError），并决定是否重试 | `REAL_PROVIDER_REQUIRED`<br>`CONTRACT_CONFIRMATION_REQUIRED` |
| 2.4 | Token 获取失败对业务请求的影响 | Mock `SYN-007/008` 直接在上游读取处抛异常；`ProviderSafetyAndBudgetTest` 只模拟了 fake Token 500ms 计时 | Token 获取（Client Credentials 调 AS）失败（网络超时、5xx、RFC 6749 §5.2 `invalid_client`/`invalid_scope` JSON 错误）应与业务 API 401 区分；`invalid_client`（凭证错误/被禁用）不可重试或极有限重试，应立即 fail-closed 并告警（日志只记类别，不记 secret）；Token 端点超时计入共享预算 | `REAL_PROVIDER_REQUIRED` |

---

## 3. 状态码及业务错误码映射

### 3.1 三方错误码对照总表

| 场景 | v4 `product.read`（`CONTRACT_FROZEN`） | Business API 候选 v1（`CANDIDATE_NOT_FROZEN`） | Morrishk 当前 `fd25ab5` 对外/内部处理 |
|---|---|---|---|
| 请求/认证格式错误 | **400** `error.code="INVALID_REQUEST"`，`message="The authentication request is malformed."`，`WWW-Authenticate: Bearer realm="dsbit-business-api", error="invalid_request", error_description="The authentication request is malformed."`（仅限 Bearer 语法错、多/冲突 Authorization、query/form 传 token；**不用于业务参数校验**） | **400** 外层 `{code:40001, ...}` `INVALID_ARGUMENT`（含业务参数校验）；OAuth 端点错误按 RFC 6749 §5.2（`OAuthError`） | 入参非法 **400** `code=40001`（`data.fields` 只含字段名/原因） |
| 未携带凭证 / 非 Bearer | **401** `MISSING_CREDENTIALS`，`message="Authentication credentials are required."`，挑战头 `Bearer realm="dsbit-business-api"`（无 `error`） | **401** `40101`（候选文档口径） | 站点自身无入站认证（公开 API）；Mock 模拟上游 401 抛 `ProviderAuthException` → 对外 **503 `50301`** |
| Token 值无效/过期/签名错/aud/iss 不符/client 禁用 | **401** `INVALID_TOKEN`，`message="The access token is invalid."`（所有值无效原因不细分），挑战头 `Bearer realm="dsbit-business-api", error="invalid_token", error_description="The access token is invalid."` | **401** `40101` / `40102 TOKEN_EXPIRED`（候选整型码，与 v4 不细分策略不同） | `ProviderAuthException` → 对外 **503 `50301`**（日志 `correlation_id` 关联上游 `correlation_id`） |
| Scope 不足（403(a)） | **403** `FORBIDDEN`，挑战头含 `error="insufficient_scope", error_description="The access token lacks the required scope.", scope="product.read"` | **403** `40301 INSUFFICIENT_SCOPE` | `MockProductViewRepository` 将 403(a)/(b) 合并抛 `ProviderForbiddenException` → 对外 **503 `50301`** |
| 资源层拒绝 / 资源不存在 | **403(b)** `FORBIDDEN`，body 与 403(a) **完全相同**，**不带 `WWW-Authenticate`**，防枚举**不返回 404** | 资源不存在 **404** `40401 PRODUCT_NOT_FOUND`；未发布 **403** `40302 PRODUCT_NOT_RELEASED` | `findPublicByMpn` 返回 `null` → 统一 **404 `40401`**（不区分未公开/歧义/不存在） |
| 发布撤回 | v4 无（无 `lifecycle_status`） | **410** `41001 PRODUCT_RELEASE_REVOKED`，`meta.degraded_allowed=false`（立即停止展示，不得读缓存） | 无对应分支（`ProductErrorMapper` 未实现 410；详情 60s 缓存不会立即失效） |
| 限流 | v4 未定义 429 | **429** `42901 RATE_LIMITED` + `Retry-After`（配额 `PROPOSED`，IQ-12 限流配额仍 `OPEN`） | 无专门 429 处理；所有 `ProviderException` → 503 `50301` |
| 服务端/JWKS/DB 内部故障 | 契约不含 500 空体；Ds Bit 分支实测返回**空体 500** | **500** / **503**（候选列出 500/503 状态码，具体包格式受 IQ-09 约束） | 对外统一 **503 `50301`**（或未知异常 500 `50001`） |

### 3.2 差异与实施要求

| 编号 | 差异项 | 真实 Provider 所需变化 / 风险 | 标签 |
|---|---|---|---|
| 3.2.1 | 字符串 `error.code` 包 vs 整型 `code` 包解析 | `REAL_PROVIDER_REQUIRED`：实现两套（或按最终选定一套）严格错误包解析器，校验字段类型，解析失败归入 `ProviderProtocolException` 而非透传上游文本；**禁止**把上游 `message` 原样写入对外响应或普通日志（仅提取固定白名单 `error.code` 和 `correlation_id` 做受控内部映射） | `REAL_PROVIDER_REQUIRED` |
| 3.2.2 | v4 403(a) 与 403(b) 仅靠 `WWW-Authenticate` 区分 | body 完全相同（都是 `FORBIDDEN`），当前 Mock 的 `ProviderForbiddenException` 把二者合并。真实 Client 若沿用 `ProviderForbiddenException` 单一类别，将无法区分“Morrishk 自己 Client scope 配错（403(a)，配置/运维事故，需高优告警）”与“资源不存在/资源层拒绝（403(b)，正常业务防枚举）”。若把 403(b) 也映射成 503，详情页对不存在的真实 `document_id` 会显示“服务暂不可用”而非 404；若映射成 404，又需 Owner 确认是否破坏 v4 防枚举边界 | `CONTRACT_CONFIRMATION_REQUIRED`<br>`OWNER_DECISION_REQUIRED`<br>`REAL_PROVIDER_REQUIRED` |
| 3.2.3 | 401 后的 Client 动作（刷新 Token 重试一次 vs 直接失败） | 401 `INVALID_TOKEN` 可能因签名密钥轮换（本地 JWKS 缓存未过期）、`iss`/`aud` 配置错、或 Client 被禁用。若 Client 缓存的 Token 未到期却收到 401，是否清除缓存重新向 AS 取 Token 并重放**一次**业务请求需定义（必须防“401→取 Token→401”无限循环，且重放仍占用 5000ms 预算） | `CONTRACT_CONFIRMATION_REQUIRED`<br>`OWNER_DECISION_REQUIRED`<br>`REAL_PROVIDER_REQUIRED` |
| 3.2.4 | 410 撤回与 429 限流支持 | 若最终采用候选 v1，必须新增：410 `PRODUCT_RELEASE_REVOKED` 时**立即清除对应缓存/本地记录且本请求不得读缓存返回旧数据**（当前 `ProductCache::invalidateDocument` 无调用方，且只按 documentId 索引，候选按 `product_business_key` 索引）；429 时解析 `Retry-After` 头并限流退避 | `OWNER_DECISION_REQUIRED`<br>`CONTRACT_CONFIRMATION_REQUIRED`<br>`REAL_PROVIDER_REQUIRED` |
| 3.2.5 | 上游 `correlation_id` 与站点 `request_id` 关联 | `MOCK_EXISTING` 已具备日志字段 `request_id` + `correlation_id` 同行记录；`REAL_PROVIDER_REQUIRED`：从上游 `error.correlation_id`（v4）或响应头（若提供）提取真实 `correlation_id` 填入 `ProviderException`（Mock 目前是写死的 `corr-synth-*` 字符串），确保不把它泄露到浏览器 | `MOCK_EXISTING`<br>`REAL_PROVIDER_REQUIRED` |

---

## 4. 数据字段、类型、空值和枚举映射

| 编号 | 差异项 | 基线现状（`fd25ab5`） | 差异与真实 Provider 要求 | 标签 |
|---|---|---|---|---|
| 4.1 | v4 身份八字段解析 | `DsBitIdentitySnapshot::fromV4Array` 已严格实现 8 必填键、`lifecycle_status/lifecycle` 拒绝、`brand_status`/`mpn_status` 枚举、`uid/pbk1` 类型与双确认组合校验（`MOCK_EXISTING`） | 若上游确认为 v4，该解析器可直接复用；但**当上游实际返回非 v4 结构（如候选 v1 的 `Identity` 对象）时不适用**，需按最终冻结契约写适配层 | `MOCK_EXISTING` |
| 4.2 | 身份状态模型差异（双维度 vs 单枚举） | v4 双维度：`brand_status ∈ {CONFIRMED, PENDING_BRAND}`，`mpn_status ∈ {CONFIRMED, PENDING}`；`DsBitIdentitySnapshot` 注释明确“不合并成一个枚举” | 候选 v1 `IdentityState` 是**单枚举** `{CONFIRMED, PENDING_BRAND, PENDING_CONFLICT, INVALID}`（无独立 `PENDING` MPN 值），且候选 `Identity` 字段为 `mpn_raw/mpn_norm/brand_raw/brand_norm/normalizer_version`（+可选 `identity_scope`/`product_type`），**没有 `uid`/`pbk1` 属性**（`product_business_key` 在顶层）。两者身份模型根本不同！映射时必须明确哪个是权威身份源 | `CONTRACT_CONFIRMATION_REQUIRED`<br>`OWNER_DECISION_REQUIRED` |
| 4.3 | 发布/生命周期字段缺失与冲突 | v4 无 `lifecycle_status`，`DsBitIdentitySnapshot` 主动拒绝 `lifecycle_status` 键；`SyntheticPublicationPolicy` 依赖 `display.status`（`active/inquiry_only/draft`）且要求 `synthetic=true` | 真实接入**不能**使用 `SyntheticPublicationPolicy`（它要求 `synthetic=true`，真实数据会被全部拦截）；同时也不能简单去掉它导致 draft/未发布数据直接公开。候选 v1 同时存在 `VisibleState`（`DRAFT/IN_REVIEW/RELEASED/WITHDRAWN`）、`release_state` 查询枚举（`RELEASED/REVOKED/PENDING`）与 `/status` `gates`/`visible_state`（B6 命名空间不一致）——真实发布策略（什么状态对公众可见、`PRODUCT_NOT_RELEASED` 如何处理、是否需实时 `/status` 校验）未冻结 | `OWNER_DECISION_REQUIRED`<br>`CONTRACT_CONFIRMATION_REQUIRED`<br>`REAL_PROVIDER_REQUIRED` |
| 4.4 | `MorrishkDisplayData` 字段来源与类型严格性 | `MorrishkDisplayData` 接收 PHP 数组并大量使用 `(string)`/`(array)`/`(float)` 强转（如脏数据对象/数组转字符串会告警或变 `"Array"`），依赖调用方预过滤；字段全部来自 `MockFixtures` | 真实 JSON 解码后的数据必须做**严格类型校验**（禁止 PHP 弱类型隐式强转把 `true`/数组/对象变成字符串），明确 null 默认规则；确定 `slug/description/brand{id,name,slug}/category/package/stock/price/status/series/mount_type/rohs/params/documents/docs_state/alternatives/image_url` 各自的权威来源（Morrishk 本地库 vs Ds Bit `technical`/`documents`）与单位/币种/时区规则 | `REAL_PROVIDER_REQUIRED`<br>`CONTRACT_CONFIRMATION_REQUIRED`<br>`OWNER_DECISION_REQUIRED` |
| 4.5 | MPN 规范化规则不一致 | `ProductLocator::normalizeMpn` 仅 `strtoupper(trim($mpn))` | IQ-01 要求统一、版本化的 `MpnNormalizer`（首尾/内部空白、大小写、连接符、Unicode 归一、空值/冲突处理、原始 MPN 保留），`MPN-NORM-v1` 仍 `PROPOSED`。若上游按 `mpn_norm` 去重而本地按 `strtoupper(trim)` 定位（例如连接符 `-` 或内部空格差异），会出现详情查不到或误配。`ProductMapper` 中“身份 MPN 与 display MPN 规范化值必须相等”的检查也需与新规则对齐 | `CONTRACT_CONFIRMATION_REQUIRED`<br>`OWNER_DECISION_REQUIRED`<br>`REAL_PROVIDER_REQUIRED` |
| 4.6 | `product_business_key` 与 `uid/pbk1` 关系 | `DsBitIdentitySnapshot` 同时存 `uid` 与 `pbk1`；`IdentityAdmissibilityPolicy` 要求双确认时二者非空 | 候选 v1 使用 `product_business_key`（`ProductBusinessKey` schema），而 v4 有 `uid` 和 `pbk1` 两个独立字段；三者是否等价、`pbk1` 是否就是 `product_business_key`、`uid` 生命周期是什么，均无已冻结映射说明 | `CONTRACT_CONFIRMATION_REQUIRED` |

---

## 5. 分页、查询条件和数据量限制

| 编号 | 差异项 | 基线现状（`fd25ab5`） | 差异与真实 Provider 要求 | 标签 |
|---|---|---|---|---|
| 5.1 | 搜索输入参数不匹配 | 站点 `search` 接收 `q`（MPN 子串/前缀/精确本地匹配）、`brand`（slug 多值）、`category`（slug 多值）、`package`（多值）、`stock`（4 枚举）、`price_min/max`、`sort`（5 枚举）、`limit`（默认 20，1–50）、`cursor`（`synth:N`） | 候选 v1 `GET /products/search` 参数为：`mpn`、`brand`（字符串）、`mpn_match`（`exact` 默认 / `loose`）、`identity_state`、`updated_since`、`release_state`（默认 `RELEASED`）、`taxonomy_id`、`category_id`、`include_unreleased`（默认 `false`）、`limit`（默认 50，最大 200）、`cursor`、`If-None-Match` 头。差异：①候选**没有自由词 `q`**，只有 `mpn` + `mpn_match`（且 `mpn_match=loose` 与 IQ-20“是否开放 MPN 模糊查找”OPEN 直接相关，前缀匹配是否有保证未说明）；②无 `package`、`stock`、`price_min/max`、`sort` 参数；③`category_id`/`taxonomy_id` 是 Ds Bit 技术分类 ID，而 Morrishk 的 `category` 是业务导航 slug（IQ-02 严禁共享 ID）；④站点 `limit` 最大 50 vs 候选最大 200 | `CONTRACT_CONFIRMATION_REQUIRED`<br>`OWNER_DECISION_REQUIRED`<br>`REAL_PROVIDER_REQUIRED` |
| 5.2 | 游标分页格式与语义 | 站点入站强制校验 `cursor` 必须匹配 `/^synth:\d+$/`（`SearchController` 与 `ProjectionBackedProductRepository` 双重校验）；输出 `cursor.next` 也是 `synth:<offset>` | 若上游返回不透明字符串游标（Base64 等，可能含 `+`/`/`/`=` 或 `-`/`_`），站点 Controller **会直接 400 拒绝**！必须改为接受上游不透明游标（限制长度与字符白名单防注入）或本地维护游标映射表；同时上游游标翻页时 `total_estimate`、`facets` 是否每页返回、翻页间数据变动一致性未定义 | `REAL_PROVIDER_REQUIRED`<br>`CONTRACT_CONFIRMATION_REQUIRED` |
| 5.3 | Facets（分面聚合）来源 | Mock 在全部匹配项内存中计算 `brand/category/package/stock` 计数；`/search` 响应 `data.facets` 被前端使用 | v4 无 facets；候选 `/products/search` 文档/响应是否提供 `facets` 未在参数中体现（需查其 `ProductListEnvelope` 内部 `meta`/`data` 约定并确认）。若无上游 facets，实时拉取模式下无法在不拉全量数据的情况下算出准确分面计数 | `CONTRACT_CONFIRMATION_REQUIRED`<br>`OWNER_DECISION_REQUIRED` |
| 5.4 | 数据量限制与全量枚举 | Mock 全量数据仅 10 条记录；`home` 调 `searchPublic(['limit'=>20])` 取前 20；`FakeProductViewRepository` 构造时同步拉全量 | 真实目录数据量大：若在 PHP 请求内为展示一页而循环调用 `readByDocumentId` 拉数百/数千文档，会远超 5000ms 预算并打挂 Ds Bit RS。若走本地同步投影库，需设计增量同步调度（IQ-14 同步任务调度位置 `OPEN`）、同步游标（`updated_since`）与批量大小上限 | `OWNER_DECISION_REQUIRED`<br>`CONTRACT_CONFIRMATION_REQUIRED`<br>`REAL_PROVIDER_REQUIRED` |
| 5.5 | 首页与分类页上游来源 | 首页推荐用 `searchPublic`，分类列表硬编码 4 个 id/slug；OpenAPI 中 `/categories/{slug}` 未实现 | 候选分类接口按 `taxonomy_id`（`GET /taxonomies/{taxonomy_id}/categories` 等，`product.category.read` scope）组织；PM 真实分类种子未提交（IQ-02 后续 B7），IQ-03（`category_code` 生成）、IQ-04（多主分类）、IQ-05（分类合并/停用保留期与 410）、IQ-16（`categories/{id}/products` 是否必要，且该端点在候选 OpenAPI 中即为 `V1_OPTIONAL`）均 `OPEN` | `CONTRACT_CONFIRMATION_REQUIRED`<br>`OWNER_DECISION_REQUIRED` |

---

## 6. 缓存策略及数据新鲜度

| 编号 | 差异项 | 基线现状（`fd25ab5`） | 差异与真实 Provider 要求 | 标签 |
|---|---|---|---|---|
| 6.1 | 60s TTL 与新鲜度 SLA | `ProductViewService::CACHE_TTL_SECONDS = 60`；只缓存成功公开结果；TTL 到期物理删除，无 stale-if-error | 实时拉取模式下 60s 意味着价格/库存/撤回最长滞后 60s；若采用候选设计“页面只读本地库与缓存”，则新鲜度取决于同步周期与撤回流延迟，而非 60s TTL。缓存 TTL 应由业务对陈旧数据容忍度决定 | `OWNER_DECISION_REQUIRED` |
| 6.2 | 撤回立即失效与主动失效缺失 | `invalidateDocument` 无生产调用点；`detail` 缓存 tags 用 `documentId`，而定位入口按 `mpn`；`null`（未找到）不缓存 | ①候选 410 `degraded_allowed=false` 要求**立即停止展示且不得读缓存**，仅靠 60s TTL 不合规，必须有撤回事件订阅/轮询撤回流或每次实时校验机制；②撤回事件携带的键（`document_id` vs `product_business_key` vs `mpn_norm`）必须与缓存键/失效标签匹配（当前按 `documentId` 标签失效，但 search 缓存 tags 为 `[]` 无法按文档失效）；③“未找到 `null` 不缓存”在恶意扫描大量不存在 MPN 时会穿透缓存直击上游（缓存穿透风险，且上游若 403(b) 不计入缓存会导致单飞反复打上游） | `OWNER_DECISION_REQUIRED`<br>`CONTRACT_CONFIRMATION_REQUIRED`<br>`REAL_PROVIDER_REQUIRED` |
| 6.3 | 缓存隔离与回退污染 | `providerBlocked=true` 时使用 `NullProductCache` 完全旁路缓存；正常 mock 模式使用 `runtime/cache/api-product` 与 `product-locks` | 若未来同一代码库支持 mock 与真实模式切换，缓存键未包含 `provider` 命名空间前缀（仅 `search:`/`model:`/`home:`）！虽然切换 provider 时 R4 目前用 `providerBlocked` 阻断了非 mock，但若后续放行真实 Provider 且复用同一 `FileCache` 目录，**切换配置或回滚时可能读到旧的 Mock 缓存**（把合成数据当真实数据展示，违反 IQ-02/AC-21 精神）。必须在 key 中加入数据源与环境命名空间，并在切换时清理/隔离缓存目录 | `REAL_PROVIDER_REQUIRED`<br>`OWNER_DECISION_REQUIRED` |
| 6.4 | 单机锁与多实例部署 | `FileProductCache` 持有式 `flock` 仅在本机同一文件系统内互斥；`FileCache` 存本地 `runtime/` | 生产若多 PHP-FPM 服务器/多容器副本，单飞锁只在单机内有效，多副本会同时打上游；进程挂起时其他实例不会等它的 flock。需要共享缓存/分布式锁或上游并发限流预算控制（若保持单机部署则记录该假设） | `OWNER_DECISION_REQUIRED`<br>`REAL_PROVIDER_REQUIRED` |
| 6.5 | 上游 ETag / `304` 支持 | 无 ETag 处理 | 候选 v1 多个 GET 端点支持 `If-None-Match` 并返回 `304`；若利用 304 降低带宽，需设计“收到 304 时复用本地已存内容（含未过期确认）”逻辑，与“过期物理删除/无 stale-if-error”规则协调 | `CONTRACT_CONFIRMATION_REQUIRED`<br>`OWNER_DECISION_REQUIRED` |

---

## 7. 重试策略、幂等性及重复请求处理

| 编号 | 差异项 | 基线现状（`fd25ab5`） | 差异与真实 Provider 要求 | 标签 |
|---|---|---|---|---|
| 7.1 | 哪些错误可重试未由真实契约确认 | `Mock` 超时模拟 2 次（2000ms×2 + 200ms 退避，共享 5000ms）；`ProviderSafetyAndBudgetTest` 注释记录 400/401/403/非法 JSON/身份/配置错误不重试；`ProviderException::isRetryable` 存在但 `ProductViewService` 本身不执行重试循环 | 重试循环目前**未在 Service 或 Client 中实现**（Mock 是在 `simulateBoundedTimeout` 内自己跑 `for` 循环模拟耗时）。真实 Client 需要把重试放在哪一层（HTTP Client 内 vs Repository 内）固定下来，避免双层重试叠加（2×2=4 次上游请求击穿 5000ms 预算） | `REAL_PROVIDER_REQUIRED` |
| 7.2 | 重试触发条件与退避抖动 | Mock 固定 200ms 退避、无随机抖动 | 需明确对哪些错误重试：连接超时/读取超时（仅安全幂等 GET）可有限重试；DNS 不存在/连接拒绝通常不宜盲重；HTTP 5xx 是否重试需与上游幂等/过载保护协调；401/400/403（无论 a/b）/410/参数错误**不得自动重试**（401 仅可在“强制刷新一次 Token”策略获批后重放一次，见 3.2.3）；429 按 `Retry-After` 退避且不得超过请求剩余预算。并发多请求同时超时重试需加随机抖动防重试风暴（thundering herd） | `CONTRACT_CONFIRMATION_REQUIRED`<br>`OWNER_DECISION_REQUIRED`<br>`REAL_PROVIDER_REQUIRED` |
| 7.3 | 只读 GET 幂等性 | 产品读取均为 `GET`（v4 `GET /product/read/{document_id}`、候选搜索/详情 GET） | 只读 GET 天然幂等（不产生上游写副作用），因此超时后有限重试在安全上可行；但**询盘 `POST /inquiries` 当前是纯本地 Mock**（不写真实 CRM/DB/邮件，SYN-013），若未来询盘也要推送到真实系统则属于另一独立接口与授权范围，绝不可因本次产品 Provider 接入顺带把询盘 POST 指向外部（注：询盘未来若需外发不在本工单与产品 Provider 范围内，须另立工单授权。） | `MOCK_EXISTING` |
| 7.4 | 重复请求合并与去重 | 缓存命中直接返回；未命中靠单飞锁合并同 key 并发；leader 失败不写缓存释放锁后，等待者会抢锁自行重试（最坏 N 个等待者依次串行重试失败上游！） | R4 `refreshSingleFlight` 逻辑：若 leader 因上游超时失败释放锁且未写缓存，排队等待者 acquire 到锁后会**一个接一个地各自调用上游重试**直到各自 5000ms 等待超时或全部串行失败（“失败惊群/串行重试放大”）。真实上游故障时 N 个并发请求可能造成 N 次串行上游调用（每个最长 4.7s）！需要负向熔断/失败共享（短时间缓存失败标记或 circuit breaker 半开探测），但改动失败语义需评审 | `REAL_PROVIDER_REQUIRED`<br>`OWNER_DECISION_REQUIRED` |

---

## 8. 日志、Correlation ID 和敏感数据脱敏

| 编号 | 差异项 | 基线现状（`fd25ab5`） | 差异与真实 Provider 要求 | 标签 |
|---|---|---|---|---|
| 8.1 | 日志白名单与关联字段 | `ProviderErrorMapper::logContext` 固定 9 键：`time, route, status, duration_ms, provider, cache_status, request_id, correlation_id, error_category`；`ApiLogger` 写 JSONL；浏览器只收 `request_id` | 结构可直接复用（`MOCK_EXISTING`）。真实 Client 需确保：①`correlation_id` 填上游返回的 `error.correlation_id`（长度/格式校验防日志注入，非预期格式则丢弃或截断为白名单字符），无上游值时记 `null` 而非把本地异常 message 填入；②增加上游耗时/HTTP 状态码类别时需经安全评审扩展白名单（不能直接把原始 `url`/`host` 拼进 `route` 字段） | `MOCK_EXISTING`<br>`REAL_PROVIDER_REQUIRED` |
| 8.2 | 异常消息中的秘密泄露面 | 当前 `logContext` 不记 `getMessage()`，公开错误也不回显 `getMessage()`；但 Yii 全局兜底或 PHP `error_log` 可能记录未捕获异常 message/stack | 真实 HTTP Client 的底层异常（Guzzle/cURL 异常）**默认 message 包含完整请求 URL**（可能带查询参数 `mpn`/`q` 或错误拼入的凭证）甚至响应片段，如果封装 `ProviderException` 时把 `$prev->getMessage()` 或 response body 拼进自己的 message，一旦其他调试/运维代码打印堆栈就会泄露上游内部信息或 secret。必须：①只抛固定脱敏 message（如 `'Upstream request timed out'`），原始异常链在日志系统确认安全前不直接落盘，或自定义脱敏 stack 处理；②响应体片段绝不写入异常 message | `REAL_PROVIDER_REQUIRED` |
| 8.3 | Token / Client Secret / 私钥脱敏 | 本轮无凭证（AC-18）；IQ-21 规定 `client_secret` 不入 Git/文档/提交历史 | 凭证只从受控环境/Secret 管理器读取（详见 WP-04）；HTTP Client 不得开启会 dump 请求头（含 `Authorization`）的 debug 日志到普通应用日志；测试断言需覆盖“日志与响应中不出现 Bearer token 片段、client_secret、JWKS 私钥参数” | `REAL_PROVIDER_REQUIRED`<br>`OWNER_DECISION_REQUIRED` |
| 8.4 | D-15 审计与 `correlation_id` 边界 | v4 规范 §3.4：认证/授权失败具体原因只有在 D-15 审计实现并获授权后才写入受控内部审计；`correlation_id` 本身不是审计；P1-3 D-15 审计在生产未部署完成 | Ds Bit RS 侧已有本地最小 JSONL D-15 实现（记录 `request_parameter_names: ["document_id"]`、不记参数值），且**成功路径审计写入失败会导致返回空体 500**。Morrishk Client 侧日志不等同于 Ds Bit 审计，两者保留期与访问控制需区分；不能假定每次上游失败都能从 Ds Bit 审计查到原因（D-15 写入失败本身会使请求失败） | `CONTRACT_CONFIRMATION_REQUIRED` |

---

## 9. 失败时是否允许回退 Mock，以及生产禁止意外回退的控制

| 编号 | 差异项 | 基线现状（`fd25ab5`） | 差异与真实 Provider 要求 | 标签 |
|---|---|---|---|---|
| 9.1 | 禁止失败回退 Mock 的原则 | `ProductViewService::assertProviderUsable`：`providerBlocked` 或 `configuredProvider !== 'mock'` 立即抛 `ProviderConfigException`（在缓存读取前）；`MockProductViewRepository` 故障不返回缓存/部分数据；前端 `API_MODE=real` 不回退内置 Mock（E2E `dsbit` 2/2 与 timeout 8/8 验证） | 这一安全原则必须**完整保留**到真实实现：真实上游超时/401/403/5xx/协议错误一律返回脱敏 503 错误页/错误态，绝不展示 Mock 产品或内置 Mock 兜底 | `MOCK_EXISTING` |
| 9.2 | 配置选择与真实装配 fail-closed | `PRODUCT_DATA_PROVIDER`（`mock`/其他）与 `DSBIT_PRODUCT_READ_ENABLED`（bool）；目前任何非 `'mock'` 值（包括 `'dsbit'`）都走 `providerBlocked` 分支 | 未来实施时需将装配改为**显式枚举白名单**（如 `'mock'` → `MockProductViewRepository`；`'dsbit_product_read'`（或经批准的标识）→ 仅在 `dsbitReadEnabledFlag === true` **且**环境允许列表匹配时构造真实 Repository/Provider；其余一切未知字符串、`'dsbit'` 未开 flag、flag 开但配置缺失均 fail-closed 503 并在启动/健康检查暴露配置错误类别）。注意 OpenAPI `03-api-contract.yaml` 中 `data_source.provider` 枚举为 `[mock, dsbit_product_read]`，而环境变量当前用 `'mock'`/`'dsbit'`——命名不一致需统一并在文档明确 | `REAL_PROVIDER_REQUIRED`<br>`OWNER_DECISION_REQUIRED` |
| 9.3 | 环境隔离防误连生产 | 当前未连接任何外部主机；IQ-21 允许非生产凭证（政策方向）但附三限制：仅非生产域名/非生产数据、secret 不入 Git/文档/提交历史、测试后撤销 | 真实 Client 配置必须做“环境指纹交叉校验”：例如本地/预发环境的 Client ID 命名（规划 `morrishk-local`/`morrishk-staging` vs `morrishk-prod`）、Issuer 域名、API 域名三者必须属于同一环境组；检测到本地配置指向生产 Issuer/API 且使用非生产标记配置（或反之）时拒绝启动/拒绝发请求。生产环境部署包不得包含 `MockFixtures` 可被误加载的入口或 `MOCK_SCENARIO` 分支 | `REAL_PROVIDER_REQUIRED`<br>`OWNER_DECISION_REQUIRED` |
| 9.4 | 缓存层的跨源回退污染 | 当前 mock 与 dsbit 共用 `@runtime/cache/api-product` 目录（dsbit 模式因 `NullProductCache` 不读） | 同 6.3：真实模式必须使用独立缓存前缀/目录，绝不能因为真实上游超时去读取同 key 的旧 mock 缓存项（“缓存静默回退”比代码显式回退更隐蔽） | `REAL_PROVIDER_REQUIRED` |

---

## 10. 标签统计与核心阻断项小结（供 Reviewer 与 Summary 交叉引用）

本文件按上述 9 大领域拆解了 40+ 个具体子项，全部标注了工单要求的四类标签。汇总最关键、必须在申请真实接入实施授权前闭合的事项：

1. `OWNER_DECISION_REQUIRED`（最高优先）：
   - 架构与数据流方向：实时拉取（`fd25ab5` 模型）还是同步入本地库（候选 README §3.5 + IQ-13 `pd_*`）？目标系统是 `fd25ab5` Yii2 `/api/v1` 还是新平台？
   - 上游接口选型：`product.read` v4（单文档 8 字段）能否满足站点搜索/详情？若不能，是否/何时采用 Business API 候选 v1 的 `/products/search`、`/products/{product_business_key}`（当前 `CANDIDATE_NOT_FROZEN`）？
   - 展示/商业字段（价格、库存、slug、图片、导航分类）真源与发布公开策略（替代 `SyntheticPublicationPolicy` 的真实规则）。
   - 多文档规则：IQ-01“同一 `(mpn_norm, brand_norm)` 多文档归同一产品身份”与现有 `ProductLocator` 按 `document_id` 剔除规则的冲突裁决；`MpnNormalizer` 与 `product_business_key`/`pbk1` 规则确认。
   - 错误对外语义（v4 403(b) 防枚举 vs 站点 404；上游故障 503 vs 410 撤回立即下架与缓存清除策略；回退 Mock 的永久禁令重申）。
2. `CONTRACT_CONFIRMATION_REQUIRED`（Ds Bit 侧必须书面回答）：
   - 最终对外暴露的 Base URL、路径前缀（v4 代码路由 `/product/read/{document_id}` 无 `/api/v1` 前缀；候选 `/api/v1`）、部署版本与端点可用性（Ds Bit `origin/main` 为 `853a80d` 初始提交，product.read 代码在特性分支且 WP-04 `96ec641` 尚未推远端，候选 `/api/v1/products/*` 端点未见实现）。
   - 最终错误包（v4 字符串 `error` vs 候选整型 `code`；IQ-09 仍 `OPEN`）、403(b)/404 防枚举、JWKS 故障空体 500 是否保留、429 限流配额与 `Retry-After`（IQ-12 限流部分仍 `OPEN`）。
   - 搜索参数（无 `q`、仅 `mpn`/`mpn_match`；IQ-20 模糊查找 OPEN）、游标格式与稳定性、facets 是否提供、撤回传播时效与事件键。
   - OAuth scope 命名不一致：v4 / 本地 Keycloak 用 `product.read`（及独立的 `evidence.read`），候选 v1 用 `product.publish.read`、`product.version.read`、`product.evidence.read`、`product.category.read` 等——必须收敛为 Ds Bit RS 实际校验的 scope 字符串。
3. `REAL_PROVIDER_REQUIRED`（需新工单授权后编码，本工单禁止执行）：
   - 真实 HTTP Client（连接/总超时、单调时钟预算循环、响应大小限制、禁止跨主机重定向、Bearer 头注入、空体/非契约响应防御）。
   - TokenProvider（Client Credentials、`client_secret_basic`、按 `expires_in` 减提前量缓存、单飞获取 Token、401 单次受控刷新重放策略）。
   - 参数/游标/缓存命名空间/真实发布策略/多文档规则适配与错误码映射适配器；脱敏与日志注入防护；熔断与失败放大防护。
4. `MOCK_EXISTING`（可继承的安全基础）：
   - `DsBitIdentitySnapshot` v4 八字段严格校验与 `IdentityAdmissibilityPolicy` 双确认不变量；`ProviderException` 分类体系与 `ProviderErrorMapper` 对外 503/404/400 脱敏包；9 字段白名单日志与 `request_id`/`correlation_id` 分离；`ProductCache` 持有式单飞锁框架（需多实例扩展评估）与缓存命名空间改造点；`providerBlocked`/`NullProductCache` fail-closed 禁用保护思想。
