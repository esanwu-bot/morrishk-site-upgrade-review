# WP-A4 安全与错误契约收敛（WPA_SECURITY_AND_ERROR_CONTRACT）

| 项 | 值 |
|---|---|
| 所属工单 | `WO-MORRISHK-SITE-FOUNDATION-04`（WP-A） |
| 固定输入基线 | WO-03 提交 `c672dbe002a1a215cc0c7c1e12a4b75c47fc6ef2`（`REAL_AUTHENTICATION_INTEGRATION_PLAN.md` SHA-256 `48772d97101a062192d12ea3772c00fb2d1cc747e79214f5d4fd009e040a0ce7`；`CONTRACT_OPEN_QUESTIONS.md` SHA-256 `a908f017…`）；站点 `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9` |
| 本文件主责决策项 | `OD-WPA-10`、`OD-WPA-11`、`OD-WPA-13`、`OD-WPA-14`（完整签署块仅在本文件出现一次）；关联 `OD-WPA-09`（最小 Scope，签署块在 `WPA_PRODUCT_IDENTITY_DECISIONS.md`）、`OD-WPA-12`（撤回 SLA，签署块在 `WPA_CACHE_AND_REVOCATION_REQUIREMENTS.md`） |
| CQ 覆盖 | **CQ-11、CQ-12、CQ-14（按 Owner 默认安排补充纳入）、CQ-16、CQ-18、CQ-19、CQ-20** |
| 安全红线 | Client 不验签 JWT、不持私钥；RS 才负责 JWKS/验签；**500（含空体 500）/5xx 绝不触发 Token 刷新**；403(a) 绝不映射为 404 掩盖配置事故；上游故障绝不回退 Mock；生产回滚绝不回切 Mock 数据；本文零真实 Secret。 |

---

## 1. 三方角色与职责铁律（已签署决策基线复核）

| 角色 | 主体 | 核心职责（已签署 Owner 决策） | 明确禁止 |
|---|---|---|---|
| OAuth Client | Morrishk 后端（具体宿主代码库待 `OD-WPA-01`） | Client Credentials + **`client_secret_basic`**（RFC 6749 §2.3.1：严格按本节下方 `1.1` 的**四步顺序**编码后作为单个 HTTP `Authorization: Basic` 头发送，**严禁**分别 Base64 或把 secret 放 body/query）；显式 `scope`；单调时钟缓存 Token（`expires_in` 减提前量 leeway）+ 单飞获取；请求只发 `Authorization: Bearer` | 不本地验签 JWT、不持有签名私钥、不配 RS 的 JWKS 缓存参数；不在 URL query/body 业务请求中传 Token；不用 POST body 传 secret（除非 `client_secret_basic` 配置故障例外？——**不允许**，统一 `client_secret_basic`） |
| Authorization Server (AS) | 自托管 Keycloak（Q3a：三环境独立实例 + 独立认证 DB；Realm/audience `dsbit-business-api`） | OIDC Token Endpoint 签发 RS256 JWT（Q2a TTL=300s）；JWKS 公钥端点；Client Scope 管理与 Client 认证 | 不复用本地合成测试 Client `dsbit-local-synthetic-client` 冒充正式 `morrishk-*` Client |
| Resource Server (RS) | Ds Bit Business API / `product.read` 服务 | Q10d：RS256、RSA≥2048、`kid`、JWKS 缓存 60s/冷却 30s/deadline 3s/connect 2s/read 2s、`CLOCK_SKEW_SECONDS=0`、`iss` 与 `aud` 逐字匹配、`azp` 非空作 `client_id`、`scope` 空格分隔校验；v4 错误码/挑战头；D-15 最小 JSONL 审计 | 不接受 query/form Token；不返回未脱敏 Token/参数值入日志；依赖故障不得伪装成“客户端 Token 无效”诱导刷 Token |


### 1.1 `client_secret_basic` 精确编码与发送四步规程（F-03 修订：消除实现歧义）

依据 RFC 6749 §2.3.1 与 Appendix B，TokenProvider 构造客户端认证头时**必须严格按以下顺序**执行，不得跳步或调换顺序：

1. **分别编码两个原始值**：分别对原始 `client_id` 字符串和原始 `client_secret` 字符串严格按 **RFC 6749 Appendix B 的 HTML 4.01 `application/x-www-form-urlencoded` 表单编码规则**处理（先按 UTF-8 转为字节序列；**空格统一编码为 `+`**，不使用 `%20` 替代写法；其余需转义字节按 `%XX` 大写十六进制百分号编码，例如冒号 `:` 编码为 `%3A`；编码规则以 RFC 6749 Appendix B 为准，并用下方固定测试向量在 T2 核验解码一致）。**此时不要 Base64**。
2. **用冒号连接两个编码后的值**：将 `encoded_client_id` + 单个半角冒号 `:`（ASCII `0x3A`，本身不再编码）+ `encoded_secret` 拼接成一个字符串。必须先编码再拼接的原因：原始 `client_id` 或 `client_secret` 中若本身含有冒号 `:`，已在第 1 步被编码为 `%3A`，因此这里拼接用的裸冒号是唯一的分隔符，不会与值内字符混淆。
3. **对整个连接字符串做一次 Base64 编码**：对第 2 步得到的完整 ASCII 字符串的字节序列做**标准 Base64**（RFC 4648 §4，标准字母表 `+/`、保留 `=` padding；**不是** URL-safe Base64，更**不是**把 `client_id` 和 `client_secret` 各自分别 Base64 后再拼）。
4. **放入 HTTP Basic Authorization 头发送**：在发往 Token Endpoint 的 `POST` 请求中设置请求头 `Authorization: Basic <第3步结果>`（`Basic` 与 Base64 串之间恰好一个半角空格），请求头 `Content-Type: application/x-www-form-urlencoded`，请求体仅含 `grant_type=client_credentials` 与显式 `scope=...`（body 中**不再重复放** `client_id` / `client_secret`，绝不放 URL query）。

**纯合成编码示意（仅用于说明算法格式，不是任何环境的真实凭证）**：假设 `client_id = "cid:demo"`、`client_secret = "sec ret"`：
- 第 1 步结果：`cid%3Ademo` 与 `sec+ret`（`:` → `%3A`，空格 → `+`）；
- 第 2 步连接结果：`cid%3Ademo:sec+ret`；
- 第 3 步 Base64 结果：`Y2lkJTNBZGVtbzpzZWMrcmV0`；
- 第 4 步完整请求头值：`Authorization: Basic Y2lkJTNBZGVtbzpzZWMrcmV0`。
- **禁止写法反例**：分别 Base64 后拼接（如 `base64(cid) + ":" + base64(sec)`）将得到错误凭证；直接 `base64("cid:demo:sec ret")` 在值含 `:` 时会产生分隔歧义，均不符合本节规程。

**脱敏红线**：`Authorization: Basic ...` 完整值、`client_secret` 原文以及第 2 步未编码明文的连接串均属于敏感信息，禁止写入应用日志、`api-audit.jsonl`、异常 message/stack trace 上下文、APM tag 或任何 Git 文件；异常日志只记录 HTTP 状态码、`error` 类别（如 `invalid_client`）、`request_id` 与白名单脱敏字段。

> 已被取代的旧描述（不得采用）：候选 v1 §8 的 opaque Token、TTL 900s、skew 60s、RFC 7009 撤销端点、`POST /api/v1/oauth/token`（与 Keycloak 的关系待 `EC-DSB-11` 确认但 Client 标准配置应直连 Keycloak OIDC 端点）；早期简报 B-2 的 `270+30` skew 模型（Q10d 已签 skew=0）；Hydra v2.3 专属 Admin API/私钥清洗细节（`OD-Q3A-03`）不能直接套到 Keycloak Realm Keys（90 天轮换周期与保留窗口公式等治理原则可参照 `OD-Q3A-02`，需补 Keycloak 专属 Runbook）。

---

## 2. 上游精确响应契约对照（用于 Client 解析器与安全映射）

### 2.1 v4 冻结契约精确值（`CONTRACT_FROZEN`）

- 成功 **200**：**裸 JSON 对象**（无 `{code,data}` 外层包装），8 键：`uid, pbk1, brand, mpn, identity_status, document_id, document_version, normalizer_version`；`document_version` 键必须存在（值可 `null`）；无 `lifecycle_status`。
- 错误 body 统一结构：`{"error":{"code","message","correlation_id"}}`（`code` 为**字符串**、`message` 为固定常量、`correlation_id` 每请求生成）。

| HTTP | `error.code` | `message`（精确固定值） | `WWW-Authenticate` 响应头（精确值） | 触发条件与校验顺序 | `correlation_id` 位置 |
|---|---|---|---|---|---|
| **400** | `INVALID_REQUEST` | `The authentication request is malformed.` | `Bearer realm="dsbit-business-api", error="invalid_request", error_description="The authentication request is malformed."` | L1 之前检查：`Bearer` 后空/非 b64token 语法、多 Authorization/多凭证/多方式并传、query 或 form 传 token；不调 repository；不用于业务参数校验（422 不在契约内） | body `error.correlation_id` |
| **401** | `MISSING_CREDENTIALS` | `Authentication credentials are required.` | `Bearer realm="dsbit-business-api"`（**仅此状态无 `error` 参数**） | 无 `Authorization` 头且无 query/form token，或 `Authorization` 为非 Bearer 方案（如 Basic） | body `error.correlation_id` |
| **401** | `INVALID_TOKEN` | `The access token is invalid.` | `Bearer realm="dsbit-business-api", error="invalid_token", error_description="The access token is invalid."`（**含 `error` 参数**） | Bearer 语法合法但 Token 无效（无法识别/签名错/过期/撤销/aud/iss 不符/client 被禁用），不细分原因 | body `error.correlation_id` |
| **403 (a)** | `FORBIDDEN` | （v3 结构 `code="FORBIDDEN"`，具体 message 文案按 v4 引用 v3 规则；`WWW-Authenticate` 常量为精确值） | `Bearer realm="dsbit-business-api", error="insufficient_scope", error_description="The access token lacks the required scope.", scope="product.read"` | 已过 L1（Token 有效）但缺 `product.read` scope | body 内关联字段（以冻结原文结构为准，解析器按白名单容错提取） |
| **403 (b)** | `FORBIDDEN` | **与 403(a) body 完全相同** | **不带 `WWW-Authenticate` 头** | 已过 L1+L2 后在 L3 资源层拒绝：无权限、**资源不存在**、越权；防枚举不返回 404 | 同 403(a) |

- 判定顺序（v4）：query/form/格式问题 400 → 401 缺凭证 → 401 token 无效 → 403(a) 缺 scope → L3 403(b)。
- 挑战头约束：服务端固定常量、quoted-string、每参数最多一次、无 `error_uri`、无 CRLF/控制字符、每响应最多 1 个 `WWW-Authenticate`、单个 Bearer challenge。
- **Client 解析安全要求**：403(a) 与 403(b) body 相同，**必须且只能按“HTTP=403 且存在合法 `WWW-Authenticate` 头含 `error="insufficient_scope"` / `scope="product.read"`”区分 403(a)**；403(b) 必须确认**无 `WWW-Authenticate` 头**。Client 不得把 403 一概当成 scope 错误触发重新授权或告警风暴。

### 2.2 候选 v1 错误码（仅候选，未冻结，IQ-09 未定）

| HTTP | 候选整型 code / 标识 | 语义 | 与 v4 / 站点冲突 |
|---|---|---|---|
| 400 | `40001` `INVALID_ARGUMENT` | 参数非法（候选使用整型业务码包 `{code,message,meta?}`） | v4 用字符串 `error.code` 且业务参数 422 不在 v4；IQ-09 未定整型包形状 |
| 401 | `40101` / `40102` | 区分未认证与 Token 过期 | v4 `INVALID_TOKEN` **不区分过期与其他无效**；若上游返回 40101/40102 不可直接套用 v4 401 触发器（但两者属于“Token 无效/过期类 401”，均需按 401 白名单处理而非刷 500） |
| 403 | `40301` `INSUFFICIENT_SCOPE` | 缺 scope | 对应 v4 403(a) |
| 403 | `40302` `PRODUCT_NOT_RELEASED` | 未发布 | **可能泄露存在性**（区别于 404），与 v4 防枚举 403(b) 冲突 |
| 404 | `40401` `PRODUCT_NOT_FOUND` | 产品不存在 | v4 明确不返回 404 而用 403(b)；站点当前对外找不到也是 `40401`（注意站点内部 `40401` 与候选 `40401` 数字相同但命名空间不同） |
| 410 | `41001` `PRODUCT_RELEASE_REVOKED`（`meta.degraded_allowed=false`） | 已撤回，立即停止展示不读缓存 | v4 无 410；站点当前未实现 410 对外语义 |
| 422 | （参数校验） | 参数语义错误 | v4 明确不含 422 |
| 429 | `42901` `RATE_LIMITED` + `Retry-After` | 限流 | v4 未定义 429；IQ-12 配额未确认 |
| 5xx | 候选 500/503 或 A-code **500 空体** | 服务/依赖异常 | v4 不含 500 空体；`jwt_verifier.py` 注释明确 JWKS 冷却期“never emit a contract 401”，走内部错误路径，实测为 HTTP 500 空体 |

---

## 3. Client 侧处理状态机（安全不变量，先于 Owner 对外映射独立成立）

无论 `OD-WPA-10` 最终选什么对外 HTTP 码，以下 **Morrishk Client → 上游内部处理** 规则属于安全底线：

| 上游响应 / 异常 | Token 缓存动作 | 是否重试业务请求 | 内部异常归类（建议） | 监控与审计要点 |
|---|---|---|---|---|
| Token 端点 `200` | 校验 `token_type=Bearer`、`expires_in` 合理（如 ≤300s 或按配置容差核对 Q2a 300s）、按单调时钟 `now + expires_in - leeway` 缓存；单飞合并并发获取 | — | — | 记录 Token 元数据（获取时间/有效期/scope 字符串），**绝不记录 access_token/refresh_token/client_secret 原文**（证据只存 SHA-256 前 12 位摘要与白名单 claims） |
| Token 端点 `401 invalid_client` | 不缓存坏 Token；**0 立即自动重试**（防止错误 secret 或轮换空窗触发 Keycloak 暴力破解防护锁死 Client） | 否 | `ProviderAuthException`（原因 `invalid_client`） | **高优告警**；提示检查 Secret 是否轮换/配错 |
| Token 端点 `400 invalid_scope` | 不缓存 | 否 | `ProviderConfigException` / `ProviderAuthException`（`invalid_scope`） | 告警：请求 scope 在 Realm 不存在或未分配给 Client（对应 CQ-18） |
| 业务 `401 MISSING_CREDENTIALS`（401 且挑战头仅 `realm` 无 `error`） | 不盲目清 Token；先怀疑**中间代理剥离了 `Authorization` 头**或代码未附 Bearer | 默认不重放（若是代码漏带头属 bug；清缓存重取无法修复代理剥头） | `ProviderAuthException`（`missing_credentials`） | 告警“疑似代理剥 Authorization 头”；抓请求链路配置而非打爆 AS |
| 业务 `401 INVALID_TOKEN`（401 且挑战头含 `error="invalid_token"`；若候选体系则经确认的 Token 无效类 401） | 清除当前缓存 Token，单飞重新获取 **1 次**新 Token | 在总预算内重放业务请求 **1 次**；**二次 401 立即终止** | 首次归 `token_expired_or_invalid`；二次失败 `ProviderAuthException` | 若短时间大面积出现且非个别过期，怀疑 RS `iss`/时钟/`skew=0` 或 JWKS 配置漂移，触发熔断防刷新风暴 |
| 业务 `403(a)`（403 + `insufficient_scope` 挑战头） | **不清 Token、不重新获取**（重取 Token 也不会有新 scope） | 不重试 | `ProviderForbiddenException`（内部细分 `insufficient_scope`） | 高优告警“Client Scope 配置不足”，与资源不存在严格区分 |
| 业务 `403(b)`（403 且**无** `WWW-Authenticate`） | 不变 | 不重试 | 按 `OD-WPA-10` 映射为“不可见/不存在资源类”或上游策略拒绝 | 记 `correlation_id`（若有）；不得打“权限事故”告警淹没真实 403(a) |
| 业务 `404`（若上游契约允许，如候选） | 不变 | 不重试 | 资源不存在类别（按 `OD-WPA-10` 处理） | 正常业务可观测指标 |
| 业务 `410` / `degraded_allowed=false`（若上游契约含） | 不变 | 不重试 | **已撤回信号** → 触发本地立即失效（见 `WPA_CACHE_AND_REVOCATION_REQUIREMENTS.md`） | 高优审计事件（下架时效 SLA 核对） |
| 业务 `429` | 不变（**不刷 Token**） | 仅当 `Retry-After` 存在且在剩余 `ProviderCallBudget` 内允许等待时最多重试 1 次；否则快速失败 | `ProviderRateLimitException`（可归入 `ProviderTimeoutException`/专门限流类，映射对外 503 或 429 由 `OD-WPA-10` 定） | 记录限流维度与 `Retry-After`；严禁无 `Retry-After` 盲重试加剧拥塞 |
| 业务 `500`（**含空体 500**）、`502/503/504`、JWKS/DB/审计依赖故障 | **绝不刷 Token** | 仅幂等 GET 在剩余预算内做有界退避重试（见 `OD-WPA-11`），非幂等或超预算不重试 | `ProviderProtocolException` 或 `ProviderTimeoutException`/`ProviderUpstreamException`（内部 `error_category` 区分，不把空体解析崩溃当 500 异常抛出未捕获错） | **解析器必须对空 body、非 JSON body、超大 body（如限制 1MB）安全处理**，记录 status/字节数/`correlation_id`（若有），不抛未捕获 JSON 解析栈泄露给客户端 |
| 连接超时、读超时、DNS/TLS 失败、慢滴漏（slow-drip） | 不变（连接都没到 RS 鉴权层） | 受单调时钟 `ProviderCallBudget` 硬约束；**连接超时 + 读超时 + 重试退避总和 ≤ 调用总预算** | `ProviderTimeoutException` | 慢滴漏须用“总 deadline”而非单次 socket read 超时兜底 |
| 非白名单重定向（`30x` 跨域/跨主机/`http` 降级） | 不变 | **禁止自动跟随跨主机或降级重定向**（防 Bearer Token 外泄）；同源白名单内亦建议不重定向 | `ProviderProtocolException` | 安全事件告警 |

---

## 4. 决策简报 OD-WPA-10：上游状态到 Morrishk 对外响应映射与防枚举策略

- **决策编号**：`OD-WPA-10`
- **关联 CQ**：CQ-11（`P0`）、关联 CQ-14（429 对外码）
- **当前状态**：`OWNER_SIGNED`（2026-12-26，Option E1：按建议的状态码映射方向处理，并确保不泄露不必要的内部资源信息；见下方签署块记录）
- **配套外部确认**：`EC-DSB-08`（RS 最终防枚举与状态码行为）、`EC-DSB-02`（若用候选整型错误包）、`EC-DSB-09`（依赖故障响应格式）

### 背景冲突
当前 `ProviderErrorMapper` 把一切 `ProviderException`（timeout/auth/forbidden/protocol/config）对外统一映射为 **HTTP 503 `code=50301` `Service temporarily unavailable`**；`MockProductViewRepository` 已把上游 403(a) 与 403(b) 合并成 `ProviderForbiddenException` → 503。站点“型号不存在”在正常链路返回 **404 `40401`**。
若真实上游是 v4 403(b)（不存在也返回 403(b)）：映射成 503 会让正常查不到的型号显示“服务不可用”（伤害 SEO 与用户体验）；映射成 404 则把上游 403(b) 转成对外 404（在站点层面是否违背防枚举初衷需 Owner/Reviewer 判断——v4 上游防枚举是为了不泄露 RS 内部分发权限与存在性，而 Morrishk 公开站本身定位是公开已发布产品，对公众返回 404 通常合理，但**必须由 Owner 与 Reviewer 书面确认**）。

### 建议映射表（供 Owner 裁定，含两套上游情形）

| 上游实际响应（须先按 §2.1 精确区分） | 选项 E1（推荐方向：区分“不存在”与“故障/配置事故”） | 选项 E2（保守沿用当前统一 503） | 是否写业务缓存 / 缓存行为 |
|---|---|---|---|
| 200 且通过身份/发布准入 | 200 `{code:0, message:'ok', data, request_id, meta?, data_source}` | 同左 | 缓存成功公开结果（按新隔离 key） |
| 详情 MPN 未命中上游结果（搜索返回空列表中的精确定位无结果，或本地映射无此型号） | **404 `40401`**（与站点现有不存在语义一致） | 404 `40401` | **不缓存 `null` 详情**（或仅缓存极短负向 TTL 且与正向隔离——默认不缓存 null 保持现状） |
| v4 403(b)（无 `WWW-Authenticate`，资源不存在/不可见） | **建议映射对外 404 `40401`**（公众已发布商品视角“不存在或不可公开查看”；不泄露 RS 内部权限差异）；或按 Owner 意见选 503 | 503 `50301`（缺点：不存在型号显示服务故障） | **绝不写入正向公开缓存**；若之前有该商品正向缓存且本次为实时回源校验返回 403(b)，须触发对应缓存失效（与撤回规则联动） |
| 候选 404 `40401`（若选候选且上游确认返 404） | 404 `40401` | 404 `40401` | 同上 |
| 候选 403 `40302`（未发布）或 410 `41001`（撤回） | 对外统一 **404 `40401`**（对外防枚举不区分“存在但未发布”和“不存在”）或 410（若 Owner 要公开区分撤回），由下方勾选 | 503 `50301`（故障掩盖型，不推荐用于正常未发布） | 410 / 撤回信号触发立即清除本地该商品详情、列表、首页缓存（`degraded_allowed=false` 不读旧缓存） |
| 401 `MISSING_CREDENTIALS`（代理剥头/代码漏带） | **503 `50301`** + 高优告警 | 503 `50301` | 不缓存 |
| 401 `INVALID_TOKEN` 重试 1 次后仍 401 | **503 `50301`** + 告警 | 503 `50301` | 不缓存 |
| **403(a) `insufficient_scope`（Client scope 配错）** | **必须 503 `50301`**（绝不映射 404）+ **专属高优告警**（`error_category` 区分 `insufficient_scope`） | 503 `50301` | 不缓存 |
| 400 `INVALID_REQUEST`（注意：这代表我方请求头格式不合规或代理多塞 Authorization） | **503 `50301`**（属我方客户端/网关集成缺陷，不能让用户背 400）+ 告警；若是用户搜索参数本身非法，由 Controller 入参校验在调上游前返回 400 `40001` | 503 `50301`（上游侧）；用户参数非法仍 400 `40001` | 不缓存 |
| 429 限流 | **503 `50301`**（当前站点 `ProviderErrorMapper` 对 `ProviderException` 统一 503；若希望透传 429 给前端退避可选 429，但需改对外契约）或 429 + `Retry-After`（由下方勾选） | 503 `50301` | 不缓存 |
| 5xx / 空体 500 / 超时 / 网络异常 | **503 `50301`**（绝不回退 Mock，绝不伪装空列表或 404） | 503 `50301` | 不缓存；触发熔断/短路保护（见缓存撤回文档） |

- 对外响应头继续保持：`X-Request-Id`（`req_<16hex>`）、`Cache-Control: no-store`（业务层自管缓存，浏览器/CDN 不私自缓存未授权结果）、`X-Content-Type-Options: nosniff`；上游 `WWW-Authenticate` 挑战头与上游 `correlation_id` **不透传给公网客户端**（上游 `correlation_id` 记入内部 9 字段白名单日志用于双方对账）。

### Owner 签署块

```text
Decision ID: OD-WPA-10
Decision: [x] Option E1（区分不存在 404 与故障/配置事故 503，403(a) 强制 503+专属告警）
          [ ] Option E2（沿用当前上游异常统一 503）   [ ] 按下方逐项自定义
逐项确认：
1. v4 403(b)（不存在/不可见）→ 对外：[x] 404 / 40401   [ ] 503 / 50301
2. 候选 40302（未发布）/ 410（撤回）（若适用）→ 对外：[x] 统一 404 / 40401（对外防枚举）   [ ] 410   [ ] 503
3. 上游 429 → 对外：[x] 503 / 50301   [ ] 429 + Retry-After（需同步更新站点 OpenAPI）
4. 403(a)、401 重试后仍失败、空体 500/5xx、超时 → 对外 503 / 50301，且绝不回退 Mock、403(a) 绝不映射 404：
   [x] 确认
补充约束（Owner 裁定“确保不泄露不必要的内部资源信息”）：对外错误响应不得包含上游内部资源信息（上游 `WWW-Authenticate` 挑战头、上游 `correlation_id`、内部异常/堆栈等均不透传公网；详见 §4 对外响应头约束与 §3 日志白名单）
Owner Signature / 明确指令引用：Owner 2026-12-26 会话裁定原文（A 节第 6 条）：“OD-WPA-10：接受 E1。按建议的状态码映射方向处理，并确保不泄露不必要的内部资源信息。”
Date: 2026-12-26
```

> 记录方式：按 `WPA_DECISION_AND_BLOCKER_REGISTER.md` §1 规则 2，由执行方在 Owner 通过会话明确裁定后记录于新提交（父提交 `2abe413cd00d88f335bde74a5703d2597c3c0d1a` 不改写）；本记录为 Owner 会话指令引用，不是 Owner 手写签名。逐项确认按 §4 建议映射表 E1 列（对应评估材料 §1.6 建议）勾选，其中 429 对外取 503/`50301`（不改对外契约）。`EC-DSB-08` 未取得，`CQ-11` 仍 `UNMET`（`O` 具备、缺 `E`）。

---

## 5. 决策简报 OD-WPA-11：上游依赖故障（JWKS/DB/审计、空体 500）与重试/熔断策略

- **决策编号**：`OD-WPA-11`
- **关联 CQ**：CQ-12（原优先级 `P1`，联调 T2/T4 前必闭合；其中 Client 解析与预算安全原则需在编码前定）
- **当前状态**：`OWNER_SIGNED`（2026-12-26，原则接受所提依赖故障处理方向；5000ms 预算、最多一次重试及熔断参数先作为设计约束，须结合端到端耗时与故障放大风险验证后再冻结；见下方签署块记录）
- **配套外部确认**：`EC-DSB-09`（Ds Bit 确认/对齐故障响应格式与 `Retry-After`）

### 背景
- Q10d 明确 JWKS/验签依赖故障的对外 HTTP 状态与响应体**未确认**；v4 冻结文本不含 500 空体；`20261224 决策` 不能断言其为 500 空体。
- A-code 实测在 JWKS 缓存冷却期不可用、DB 不可用、同 `document_id` 跨表冲突、成功审计写入失败时均返回 **HTTP 500 空响应体**。

### 双层收敛（Client 自身防御 + 推动上游契约明确）

| 层面 | 方案内容 | Owner 需裁定项 |
|---|---|---|
| **Client 自身防御（无论上游选哪种格式都必须实现）** | 1. 空体 500 与非契约 JSON 解析容错：先判 HTTP status 与 Content-Type/长度，再决定是否解析 JSON；空体/非 JSON 不抛未处理异常。<br>2. 5xx 一律不刷 Token（见 §3）。<br>3. 幂等 GET 重试预算：建议总预算（含 Token 获取）控制在站点 `ProviderCallBudget` 5000ms 内——例如 Token 获取预算上限 + 首次业务 + 最多 1 次短退避重试，**任何重试前检查单调时钟剩余预算 ≥ 单次最小超时阈值（如 500ms）**，否则立即放弃重试返回 503。<br>4. 熔断/短路：对上游连续 5xx/超时设置短暂熔断窗口（如连续 N 次失败打开 10～30s），熔断期间快速失败 50301（**只短路故障，不返回 Mock、不缓存假业务数据**）。 | 总预算 5000ms 的分解配额、最大重试次数（建议 ≤1 次业务重试）、熔断阈值与窗口秒数 |
| **上游契约对齐方向（建议提请 Ds Bit / Owner 裁定）** | 建议将 JWKS/DB/审计依赖故障正式规范为 **503 + 结构化错误包（含 `error.code` 如 `SERVICE_UNAVAILABLE`/`UPSTREAM_DEPENDENCY_ERROR`、`correlation_id`）+ 可选 `Retry-After`**，区别于“Token 无效 401”；若暂时维持 500 空体，也须书面确认其为正式行为并保证 Client 容错。 | Owner 是否正式向 Ds Bit 提出契约补充/变更要求（`EC-DSB-09`） |

### Owner 签署块

```text
Decision ID: OD-WPA-11
1. 上游故障契约方向：[x] 建议 Ds Bit 统一改为 503 + 契约错误包（含 correlation_id），过渡期 Client 兼容 500 空体
                     [ ] 接受上游维持 500 空体但 Client 必须安全容错（须 Ds Bit 书面确认）
   附加约束：过渡兼容行为不得成为长期不明确的契约（仍须 `EC-DSB-09` 取得 Ds Bit 书面确认）
2. 预算内重试与熔断参数确认（以下参数本次先作为设计约束，须结合端到端耗时与故障放大风险验证后再冻结）：
   单次业务连接超时 ____ ms / 读超时（受总 deadline 约束）____ ms；总业务预算上限 5000 ms（设计约束，含 Token 开销分配；须结合端到端耗时验证后冻结）
   幂等 GET 最大额外重试次数：[ ] 0 次（仅首试）  [x] 1 次（带指数退避且受剩余预算约束）
   熔断器参数：连续失败阈值与熔断打开秒数先作为设计约束，具体数值须结合端到端耗时与故障放大风险验证后再冻结（熔断期间 fail-closed 50301，不返回 Mock/旧缓存除非 OD-WPA-02/12 明确允许）
   与单飞等待者窗口（当前 5000ms）的匹配规则：须与单飞等待者窗口匹配并在验证中确认（本次未冻结具体数值）
Owner Signature / 明确指令引用：Owner 2026-12-26 会话裁定原文（A 节第 7 条）：“OD-WPA-11：原则接受所提依赖故障处理方向。5000ms 预算、最多一次重试及熔断参数先作为设计约束，须结合端到端耗时和故障放大风险验证后再冻结；过渡兼容行为不得成为长期不明确的契约。”
Date: 2026-12-26
```

> 记录方式：按 `WPA_DECISION_AND_BLOCKER_REGISTER.md` §1 规则 2，由执行方在 Owner 通过会话明确裁定后记录于新提交（父提交 `2abe413cd00d88f335bde74a5703d2597c3c0d1a` 不改写）；本记录为 Owner 会话指令引用，不是 Owner 手写签名。该裁定为原则接受，参数数值尚未冻结；`EC-DSB-09` 未取得，`CQ-12` 仍 `OPEN`（P1，最晚 T2/T4 前闭合）。

---

## 6. Scope、Token Endpoint、Issuer/JWKS URL 与限流/关联 ID 收敛（CQ-18、CQ-19、CQ-14、CQ-16）

### 6.1 Scope 精确对照表（当前证据 vs 待确认）

| 端点/能力 | RS 校验 scope（v4 冻结） | RS 校验 scope（候选 v1 标注） | 本地 Keycloak Realm `abae218` 已配置 | 收敛结论与确认项 |
|---|---|---|---|---|
| `/product/read/{document_id}` 及公开产品读取 | `product.read` | `product.read`（`search`、`/products/{key}`） | Optional `product.read`（Default 仅 `service_account`，Full Scope Allowed=false） | `product.read` 无争议，但正式 Client 必须显式请求且 RS 实际校验代码逐字确认（`EC-DSB-10`） |
| 证据读取 | `evidence.read`（与 `product.read` 独立，WO-03 引用） | `product.evidence.read`（`/evidence`） | Optional `evidence.read` | **命名冲突**：`evidence.read` vs `product.evidence.read`，需 `EC-DSB-10` 确认哪个是准；前台默认不申请（`OD-WPA-09`） |
| 分类接口 | v4 未涉及 | `product.category.read` | **未配置** | 若站点保留分类接口且选候选分类端点，Realm 需新建该 Client Scope 并分配；确认由 `EC-DSB-10` + `EC-OPS-04` 负责 |
| 版本/变更 | 未涉及 | `product.version.read` | **未配置** | 前台默认不申请 |
| 未发布状态读取 | 未涉及 | `product.publish.read` | **未配置** | 前台最小权限**不授予**（`OD-WPA-09`） |
| 若 Client 请求了 Realm 不存在的 scope | — | — | Keycloak 行为：返回 `invalid_scope`（Token 端点 400）或裁剪 | 测试与配置核对必须以实际 Realm 导出/书面配置为准（后续授权环境阶段验证） |

### 6.2 Token Endpoint、Issuer 与 JWKS URL 环境确认（CQ-19、CQ-20）

- **Token Endpoint（CQ-19，原 P1，实施 TokenProvider 前必闭合）**：
  - 已签署方向（Q3a + Q1/Q3b + RFC 6749）：Keycloak OIDC 标准 `{issuer}/protocol/openid-connect/token`，`client_secret_basic`；获取方式建议**静态配置完整 URL 并与 issuer 配对自检**（比每次运行时拉 discovery 少一个故障点；若用 discovery `.well-known/openid-configuration` 也需缓存与 issuer 严格校验，防 SSRF）。
  - 待书面确认（`EC-DSB-11` + `EC-OPS-01`）：Ds Bit 确认**不存在强制经过 `/api/v1/oauth/token` 代理的要求**（若 Ds Bit 确有代理网关需求，须说明与 Keycloak 端点关系），以及 Morrishk 服务器出口防火墙同时放通 **AS 域名** 与 **API 域名**。
- **JWKS URL 责任边界**：JWKS URL 由 **Ds Bit RS** 使用（从 `ICPDF_PRODUCT_READ_ISSUER` 派生并校验 issuer 一致），Morrishk Client **不需要也不应配置 RS 的 JWKS 缓存参数**；WP-A 只需在文档层面把 RS 的 `iss`/JWKS 配置责任方与 `EC-DSB-10`/`EC-OPS-05` 对齐。

### 6.3 限流与防失败风暴（CQ-14 补充纳入，原 P1）

- **上游配额现状**：IQ-12 仅 Q2a（TTL 300s）、Q2c（≤TTL 自然过期）子项已登记，**限流配额与是否按环境区分仍 `OPEN`**；候选 42901/`Retry-After` 均为 `PROPOSED`；v4 未定义 429；Ds Bit RS 代码是否含限流中间件**未确认**（`EC-DSB-09` 顺带确认实现现状，`EC-OPS-02` 确认配额）。
- **Client 侧防风暴要求（本地安全设计原则，可先行确认）**：
  1. Token 端点请求单飞合并 + 失败退避（`invalid_client` **0 立即重试**，防 Keycloak 暴力破解锁定）；
  2. 业务请求在总预算内最多 1 次重试（或 0 次，见 `OD-WPA-11`）；
  3. 熔断器短路连续失败（`OD-WPA-11`），熔断与业务数据缓存分开存储，不把 503 写进商品缓存；
  4. 修复单飞“leader 失败释放锁 → 排队等待者依次抢锁串行重打上游”放大问题（WO-03 RK-06）：在缓存单飞锁内记录**最近一次上游失败的短时退避时间戳（非业务数据，独立失败标记 key，如 2～5s）**，后续等待者接管时发现处于失败退避窗口则直接 fail-fast 50301，而不是每人再串行打一次慢超时上游。

### 6.4 `X-Request-Id` 与 `correlation_id` 跨系统规则（CQ-16，原 P2，建议联调前闭合）

| 项 | 当前已知事实 | 收敛规则建议（待 `EC-DSB-08` / `EC-OPS-03` 确认） |
|---|---|---|
| Morrishk 对外 `request_id` / `X-Request-Id` | 站点生成 `req_<16hex>`（长 20，字符均在 `A-Za-z0-9_-` 内，符合候选 8–64 长度与字符集约束）；响应头 `X-Request-Id`、body `request_id` | 继续由 Morrishk 入口生成，贯穿内部日志 `request_id` 字段；响应头保持输出 |
| 向上游传递 `X-Request-Id` | v4 未规定是否接受调用方传入；候选定义 `X-Request-Id`（8–64 `A-Za-z0-9_-`） | 若 `EC-DSB-08` 确认上游接受并记录 `X-Request-Id` 请求头，则发送我方 `request_id`；否则不假设上游回显，采用**双 ID 日志桥接** |
| 上游 `correlation_id` | v4 错误体 `error.correlation_id` 每请求生成；RS D-15 JSONL 审计记录 `correlation_id`（不记 Token/secret/`document_id` 参数值，只记参数名 `["document_id"]`） | Morrishk 解析错误体时提取 `correlation_id`（校验长度 ≤128、字符集白名单防日志注入），写入内部 9 字段白名单日志的 `correlation_id` 列（成功响应若无 correlation_id 则记空或上游响应头值） |
| 9 字段日志白名单保持 | `time, route, status, duration_ms, provider, cache_status, request_id, correlation_id, error_category` | 不增列 Token、Secret、`document_id`、完整 URL query、MPN 原始参数值（除非 Owner 批准变更日志规范）；排障时用 `request_id` ↔ `correlation_id` 双键在两侧日志关联 |
| 非生产审计日志查询 | RS `ICPDF_PRODUCT_READ_AUDIT_LOG` 路径与归属由 Ds Bit 配置；当前成功写审计失败会返回空体 500 | `EC-OPS-03` 确认非生产审计文件位置、保留期、Morrishk 排障人员的申请查询渠道与响应时限（本工单不读取任何日志文件） |

---

## 7. 决策简报 OD-WPA-13：本地 Keycloak 开发参数偏差处置

- **决策编号**：`OD-WPA-13`
- **关联 CQ**：CQ-20（`P0`）中的本地开发偏差子项；WO-03 `O-8①`
- **当前状态**：`OWNER_SIGNED`（2026-12-26，Option L1：本地 Keycloak 地址、TTL 自适应、文档纠正及三方逐字一致按建议处理；仅确定本地环境规划；见下方签署块记录）
- **边界**：本简报只处理**本机开发环境（loopback）**的偏差登记；staging/prod 域名与 IQ-10/IQ-22 必须由 `EC-OPS-05` 书面确认，不能用本地偏差覆盖线上 Q10c。

### 偏差精确对照

| 参数 | 已签署决策 / R2 表 | 本地实例实际（`DsBit-Keycloak-Local` @ `abae218`） | 影响 |
|---|---|---|---|
| Issuer host 与端口 | R2 本地：`http://localhost:8080/realms/dsbit-business-api` | **`http://127.0.0.1:8081/realms/dsbit-business-api`**（8080 被 `phpstudy_pro` php 占用；Keycloak `--hostname=http://127.0.0.1:8081`，`SSL Required=none` 仅回环） | Q10d `iss` 逐字匹配：Client 配的 `issuer`、RS 的 `ICPDF_PRODUCT_READ_ISSUER` 必须与 Token 里的 `iss` **逐字等于 `http://127.0.0.1:8081/realms/dsbit-business-api`**；用 `localhost:8081` 请求 Token 得到的 `iss` 仍是 `127.0.0.1:8081`，若 Client 配置写 `localhost:8081` 并拿它比对会出错 |
| Access Token Lifespan | Q2a 签署 **300s** | 实测 **270s**（源自早期简报 B-2 方案 `270+30=300`） | 270s < 300s，单看 Token 自身 `exp-iat` 不会超 300s 上限，但与 Q2a“TTL=300s”字面不一致；Client leeway 计算应以实际响应 `expires_in` 为准而非写死 300 |
| Clock skew 表述 | Q10d 签署 `CLOCK_SKEW_SECONDS = 0` | 本地部署文档写 `skew=30s`（RS 代码 `jwt_verifier.py` 实际是 `0.0`） | 文档表述误导；**NTP 时钟同步是硬前提**（主机时钟偏差 >0 即可能 401，建议运维监控偏差 >1s 预警、>5s 严重告警） |
| Client 身份与认证方式 | Q3a：`client_secret_basic`；规划 `morrishk-local` 等正式 Client | 本地现有测试 Client 为 `dsbit-local-synthetic-client`（Optional `product.read`/`evidence.read`，curl 示例用 POST body `client_id`/`client_secret`） | 测试 Client 与正式 Client 配置不同；正式联调 Client 须配 `client_secret_basic`、Service Accounts、Full Scope Allowed=false |
| 本地 Keycloak 交付验收状态 | 需独立 Reviewer 复核与 Owner 验收 | `abae218` 仅实施方自测 14 PASS（前一轮 `6721ff7` Reviewer 曾 `CHANGES_REQUIRED` KCF-01～04），**未完成对 `abae218` 的 Reviewer 复测与 Owner 验收** | 属后续 WP-B 门禁，WP-A 如实披露 |
| I-1 域名误称 | 未签署 I-1 候选（`auth-dev.dsbit.0668xgwl.com`） | 本地文档称其为“Q10c 已决 dev Issuer” | 必须纠正文档引用，禁止当已签值使用 |

### 备选选项

- **Option L1（登记偏差保留）**：书面批准本地开发专用 Issuer 为 `http://127.0.0.1:8081/realms/dsbit-business-api`、TTL 允许 270s（或写明 270s 为本地登记偏差，要求 Client 按 `expires_in` 自适应）；明确要求后续更正本地文档中的 `skew=30s` 与 I-1 已决误称；本机 RS 与 Client 三方配置统一按 8081/`127.0.0.1` 逐字配置。
- **Option L2（调整本地实例对齐 R2）**：要求后续本地环境调整将 Issuer 改回 `localhost:8080`（需先解决 8080 被 phpstudy 占用问题）且 TTL 调回 300s。调整动作属环境变更，需另行授权且在 WP-B 执行。

### Owner 签署块

```text
Decision ID: OD-WPA-13
Decision: [x] Option L1（批准本地登记偏差：Issuer http://127.0.0.1:8081/realms/dsbit-business-api；TTL 270s 偏差允许，Client 按 expires_in 自适应；纠正文档 skew=30s 与 I-1 误称）
          [ ] Option L2（要求本地后续调回 R2 localhost:8080 + TTL 300s，另单授权执行）
三方逐字一致确认要求（Client issuer、Keycloak --hostname、RS ICPDF_PRODUCT_READ_ISSUER 必须逐字相同）：
  [x] 确认执行；NTP 时钟同步与偏差监控纳入 WP-B 前置检查
裁定边界（Owner 原文）：“本决定仅确定本地环境规划，不代表已完成服务配置或部署。”
Owner Signature / 明确指令引用：Owner 2026-12-26 会话裁定原文（A 节第 9 条）：“OD-WPA-13：接受 L1。本地 Keycloak 地址、TTL 自适应、文档纠正及三方逐字一致按建议处理。本决定仅确定本地环境规划，不代表已完成服务配置或部署。”
Date: 2026-12-26
```

> 记录方式：按 `WPA_DECISION_AND_BLOCKER_REGISTER.md` §1 规则 2，由执行方在 Owner 通过会话明确裁定后记录于新提交（父提交 `2abe413cd00d88f335bde74a5703d2597c3c0d1a` 不改写）；本记录为 Owner 会话指令引用，不是 Owner 手写签名。该裁定仅确定本地环境规划，不代表已完成服务配置或部署，不覆盖线上 Q10c；`EC-DSB-03`/`EC-OPS-01` 未取得（`EC-OPS-05` 仅在最终环境拓扑触发 Q10c/公网/共享拓扑时必要），`CQ-20` 仍 `UNMET`（`O` 具备、缺 `E`）。

---

## 8. 决策简报 OD-WPA-14：凭证保管/轮换维护窗口与生产回滚禁 Mock 原则

- **决策编号**：`OD-WPA-14`
- **关联事项**：WO-03 `O-9`；IQ-11 剩余子项（轮换周期/双活窗口/执行方式/审计/保管 `OPEN`）；IQ-12 剩余子项；IQ-21 非生产凭证三限制；WO-03 §7 风险 RK-08
- **当前状态**：`OWNER_SIGNED`（2026-12-26，接受建议的凭证轮换与回滚原则；具体执行步骤、恢复能力和非生产限制须在相应环境设计中明确并验证；回滚不得使用 Mock；见下方签署块记录）
- **重要声明**：本简报仅确定**原则与安全红线**，不申请、不读取、不生成任何 Secret；具体 Secret 值绝不写入文档。

### 关键实证约束：Keycloak `client_secret` 无并存窗口风险
本地 KC-09 实测：Keycloak 标准 Secret 轮换后，**旧 Secret 立即 `401 invalid_client`，新 Secret `200`**——**没有旧 Secret 双活并存窗口**。而 K1 Option A / Q2c 只保证已签发 JWT 在 `exp`（≤300s）内继续被 RS 认可，**不保证**旧 Secret 还能去 Token 端点换新 Token！

这意味着：
- 若多实例同时用旧 Secret 在缓存 Token 过期后去换 Token，在 Secret 轮换瞬间会集体 `invalid_client`；一旦处理不当触发重试风暴，还会触发 Keycloak **暴力破解防护**（本 Realm 已开启），将 Client 进一步锁死。
- 必须事先确定凭证存储与轮换执行规程（Keycloak 是否配置多 Secret/双活扩展能力需在 T3-07 实测，不得在未实测前假定支持）。

### 决策原则要点与选项

| 子项 | 推荐原则（供 Owner 签署确认） | 备选 |
|---|---|---|
| Morrishk 侧 `client_secret` 存储介质 | 生产优先使用受控 Secret 管理系统（如 Vault/云 Secret Manager 或受限权限的运行环境变量/挂载 Secret 文件，具体选型由 Owner 勾选）；文件权限最小化（仅运行账户可读）、**绝不入 Git/镜像层/日志/文档/提交历史**、备份与访问审计受控；禁止写入 `config/api.php` 硬编码明文提交 | 需 Owner 明确生产环境采用哪一种介质 |
| Secret 轮换维护窗口与流程 | 因无并存窗口（以实测为准）：① 选择业务低峰维护窗口；② 提前告警并确认监控在位；③ 采用“先更新 Morrishk 侧 Secret 安全存储引用 → 原子重启/热加载生效 → 在 T3 验证新 Token 获取成功 → 确认旧 Token 自然过期 ≤300s”顺序（具体先改 AS 还是先改 Client 顺序须结合平台热加载能力在 Runbook 定死）；④ `invalid_client` 立即暂停自动重试并告警，严禁高频重试触发锁定；⑤ 轮换失败回滚步骤明确（恢复旧 Secret 需先在 Keycloak 端确认是否可回设，否则直接切入新值并验证） | 若 T3-07 实测 Keycloak 多 Secret/双 Secret 扩展可用，则改为双活滚动轮换并缩短窗口（需后续环境测试证据支撑） |
| 非生产凭证三限制（IQ-21 已定原则重申） | 仅限非生产域名与合成/非生产数据；Secret 不入 Git/文档/提交历史；测试完成后撤销或禁用临时凭证 | 不因本地是 loopback 就放松 |
| 生产回滚原则 | **生产回滚只允许：① 回滚应用代码到上一稳定发布版本；或 ② 切换至明确的维护/服务暂不可用状态（fail-closed 503 友好维护页/503 包）。严禁把生产配置切回 `PRODUCT_DATA_PROVIDER=mock` 或任何回退到 Mock 假数据展示的“回滚”方式。** | 无例外 |

### Owner 签署块

```text
Decision ID: OD-WPA-14
1. 生产 Secret 存储介质选型： [ ] Vault / 专用密钥管理服务   [ ] 环境变量注入（受控 CI/CD Secret）   [ ] 受限 ACL 挂载 Secret 文件   [ ] 其他：______
   （本次裁定未选定具体存储介质，待相应环境设计中明确并验证）
   非生产本地 Secret 存放：继续仅限受保护本地 Secret 文件（不读取、不入文档、不共享给其他工作线） [ ] 确认（非生产限制须在相应环境设计中明确并验证，本次未单独确认）
2. 轮换窗口与防锁定原则确认（无并存窗口假设 + 单飞/暂停重试 invalid_client + 原子热加载 + 回滚步骤）：
   默认轮换维护窗口（建议值，Owner 确认或修改）：本次未指定（待相应环境设计中明确并验证）
   [x] 批准上述轮换安全原则（原则接受；具体执行步骤与恢复能力须在相应环境设计中明确并验证，具体 Runbook 在 WP-B/WP-F 编写并实测）
3. 非生产凭证三限制遵守：[ ] 确认（须在相应环境设计中明确并验证；本次未单独确认）
4. 生产回滚红线确认：只允许“回滚代码版本”或“切至维护不可用状态”，严禁回滚到 Mock 数据展示 [x] 确认（Owner 裁定“回滚不得使用 Mock”）
Owner Signature / 明确指令引用：Owner 2026-12-26 会话裁定原文（A 节第 10 条）：“OD-WPA-14：接受建议的凭证轮换与回滚原则。具体执行步骤、恢复能力和非生产限制须在相应环境设计中明确并验证；回滚不得使用 Mock。”
Date: 2026-12-26
```

> 记录方式：按 `WPA_DECISION_AND_BLOCKER_REGISTER.md` §1 规则 2，由执行方在 Owner 通过会话明确裁定后记录于新提交（父提交 `2abe413cd00d88f335bde74a5703d2597c3c0d1a` 不改写）；本记录为 Owner 会话指令引用，不是 Owner 手写签名。该裁定仅确定原则与红线，不申请、不读取、不生成任何 Secret，不代表已完成环境配置或验证；`EC-OPS-04` 未取得，相关具体步骤与恢复能力待环境设计明确。
