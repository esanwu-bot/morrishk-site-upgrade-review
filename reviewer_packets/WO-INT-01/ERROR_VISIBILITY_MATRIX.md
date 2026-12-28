# ERROR_VISIBILITY_MATRIX — 错误码、资源可见性与信息泄露规则

| 字段 | 内容 |
|---|---|
| 依据 | `product.read` 契约 v4 冻结文本（commit `7d23704`）；Q1=B（认证失败 401 / 授权与资源层 403）；D-28（资源层统一 403）；当前 `src/icpdf/api/{auth,handlers,jwt_verifier}.py`（commit `a97fda18…`） |
| 文档性质 | 已实现的 v4 错误行为标 `VERIFIED`；对未决事项（JWKS/上游故障、429 等）的建议标 `PROPOSED` |

## 1. 统一错误响应结构（v4 契约，400/401/403）

```json
{"error":{"code":"<code>","message":"<fixed>","correlation_id":"<server-generated uuid>"}}
```

- 400/401/403 响应体均带 `correlation_id`（每请求独立生成，非调用方指定；与内部审计关联）。
- 200 不回传 `correlation_id`（D-15 A3，`VERIFIED`）。
- 500 当前为空体，不含 `error` 结构、不含 `correlation_id`；422 是 FastAPI 默认校验响应，**不在 v4 契约**，也不在首期审计范围（D-15 A9，设计口径）。
- 对外错误码是封闭集合：`INVALID_REQUEST`（400）、`MISSING_CREDENTIALS`（401）、`INVALID_TOKEN`（401）、`FORBIDDEN`（403）。**不得新增** `INTERNAL_ERROR` 等对外 code，不得把内部错误伪装成 401/403。

## 2. 场景 × 状态码 × 挑战头 × 信息暴露矩阵

| # | 场景 | HTTP | `error.code` | 固定 `error.message` | `WWW-Authenticate` | 是否可含 `correlation_id` | 资源存在性关联/备注 | 标签 |
|---|---:|---|---|---|---|---|---|---|
| 1 | 无任何认证凭证（无 Authorization 且 query/form 无 token） | 401 | `MISSING_CREDENTIALS` | `Authentication credentials are required.` | `Bearer realm="dsbit-business-api"`（不带 error） | 是 | 不因资源存在与否变化 | `VERIFIED` |
| 2 | 单个 Authorization 头但 scheme 非 Bearer（如 `Basic ...`；含无空格 `BearerTOKEN` 被视作非 Bearer scheme） | 401 | `MISSING_CREDENTIALS` | 同上 | 同上 | 是 | 同上 | `VERIFIED` |
| 3 | 认证请求格式错误：重复 Authorization、Bearer 语法错误、query/form 携带 token 或混用、表单体非法 UTF-8 等 | 400 | `INVALID_REQUEST` | `The authentication request is malformed.` | `Bearer realm="dsbit-business-api", error="invalid_request", error_description="The authentication request is malformed."` | 是 | 请求形状分类先于 L1/L3；不依赖资源 | `VERIFIED` |
| 4 | Token 签名错误（RSA 验签失败） | 401 | `INVALID_TOKEN` | `The access token is invalid.` | `Bearer realm="dsbit-business-api", error="invalid_token", error_description="The access token is invalid."` | 是 | 不依赖资源；不泄露失败原因 | `VERIFIED` |
| 5 | Token 过期（`exp <= now`）或 `exp-iat > 300s` 等时间声明无效 | 401 | `INVALID_TOKEN` | 同上 | 同上 | 是 | 同上；全部 token 无效原因走同一映射分支 | `VERIFIED` |
| 6 | Issuer 不匹配（`iss != 配置 issuer`） | 401 | `INVALID_TOKEN` | 同上 | 同上 | 是 | 同上；不回显期望 issuer 或 token 内容 | `VERIFIED` |
| 7 | Audience 不匹配（`aud` 既非精确字符串也不为含该值的字符串 list） | 401 | `INVALID_TOKEN` | 同上 | 同上 | 是 | 同上 | `VERIFIED` |
| 8 | `nbf` 未来时间、`iat` 未来、`azp` 缺失/非法、`kid` 缺失、未知 key 或不可用公钥；`scope` 声明类型非法 | 401 | `INVALID_TOKEN` | 同上 | 同上 | 是 | 同上 | `VERIFIED` |
| 9 | 已认证 Token 但缺少所需 scope（含 `scope` 缺失、空字符串或只有其他 scope） | 403(a) | `FORBIDDEN` | `The caller is not authorized to access this resource.` | `Bearer realm="dsbit-business-api", error="insufficient_scope", error_description="The access token lacks the required scope.", scope="product.read"` | 是 | L2 在 repository 之前；不查资源、不依赖资源是否存在；无通配/降级 | `VERIFIED` |
| 10 | 资源不存在（repository `ProductNotFoundError`） | 403(b) | `FORBIDDEN` | `The caller is not authorized to access this resource.` | **无** | 是 | 按 D-28 统一 403；不返回 404、不说明“不存在” | `VERIFIED` |
| 11 | 资源存在但调用方不可见 / 越权访问（同一单租户阶段暂无独立资源 ACL，按 D-28 统一处理） | 403(b) | `FORBIDDEN` | 同上 | **无** | 是 | 与 #10 使用同一响应构造，防枚举；不得因可见性不同泄露存在性 | `VERIFIED`（D-28 语义）；细粒度可见性策略 `NOT_IMPLEMENTED`（D-24/D-34 未定） |
| 12 | 上游服务不可用：JWKS 获取/刷新失败或协议/网络异常 | 500 | 无（空体，非契约定义） | 无 | 无 | 无 | 当前实现抛 `JwksUnavailableError` 进入内部错误边界；不降级 401、不回退过期缓存、不返回内部异常；**外部状态码/体按 Q10d 仍待 Owner 另行决定** | 实现 `VERIFIED`；外部语义 `OPEN` |
| 13 | 上游超时：JWKS 3s deadline 超时；数据库连接超时（`connect_timeout=5`） | 500 | 无（空体） | 无 | 无 | 无 | 当前无 504/503 映射；超时归入内部异常边界；未来是否改 503/504 需契约决策 | 实现 `VERIFIED`；未来策略 `PROPOSED` |
| 14 | 内部数据异常：同一 `document_id` 命中 >1 行（`ProductReadAmbiguityError`）、输出边界模型校验失败、SQL/仓储异常、未注入依赖、分类器内部异常 | 500 | 无（空体） | 无 | 无 | 无 | 不返回任意选行/半成品/内部 SQL/堆栈/路径；不把内部异常映射成 403/404 | `VERIFIED` |
| 15 | 成功读取 | 200 | — | — | — | 否 | 8 字段严格契约响应；无内部路径/Evidence/Token | `VERIFIED` |
| 16 | 未匹配路由/方法错误 | 框架默认（通常 404/405） | — | — | — | — | 不属 `product.read` v4 业务契约，不作为资源不存在语义；不得把它算作 D-28 403 路径 | `VERIFIED`（FastAPI 行为，未单独跑测）；对外文档边界 `PROPOSED` |

## 3. 404 / 429 / 5xx 使用边界

### 3.1 404 边界

- **当前 `product.read` 业务路径禁用 404**：资源不存在/不可见均按 D-28 返回 403(b)，不区分 404/403，目的是防枚举。
- 404 仅在以下未决/非契约情形可能由框架产生，不应被调用方当作“资源不存在”业务码：未匹配路径、错误方法等（框架层）。
- 若未来新接口需要 404（例如非 D-28 适用范围的新资源），必须另行 Owner 决策并修订契约；本工单不授权改变 D-28。
- D-28 原文适用范围：Morrishk 调用 `product.read`/`evidence.read` 时无权限、不存在、越权统一 403，不依赖 D-24/D-34，是单租户阶段简化，不代表 Business API 全局错误策略最终确定（`VERIFIED`：`OWNER_DECISION_D28_20261201.md`）。

### 3.2 429 边界

- 当前实现**没有**限流/配额，不返回 429（`VERIFIED`）。
- 若未来在 D-INT-11 下启用限流，推荐返回 `429 Too Many Requests` + `Retry-After` + 通用、不泄露细节的错误体；但当前 v4 冻结契约没有 429/该错误码，**任何 429 对外行为须先走正式契约变更**，不得实现期私自增加。
- 429 不得被误用为认证失败（401）或权限不足（403）的替代。

### 3.3 5xx 边界

- 当前服务端内部错误/上游故障统一进入**空体 500** fail-closed 边界，不返回细节。
- 当前没有 502/503/504 对外映射（`VERIFIED`）。
- 推荐：在 Owner 对 JWKS/上游故障外部语义作出决定前，保持非契约空体 500；不要擅自改为 401（会把基础设施故障伪装成 Token 失效）、不要改为 200/Mock 回退；若未来引入 503/504，须明确契约状态、`WWW-Authenticate` 不带认证挑战、错误体不泄露内部信息，并单独评审冻结。
- 任何内部错误不得包含：内部 SQL、文件路径、Token 内容、密钥、异常堆栈、资源存在性说明、数据库表名、内部标识。

## 4. 403(a) 与 403(b) 的区分（仅通过挑战头/层内语义）

| 维度 | 403(a) Scope 不足 | 403(b) D-28 资源层拒绝 |
|---|---|---|
| 状态码/体 code/message | 403 / `FORBIDDEN` / `The caller is not authorized to access this resource.` | 相同 |
| `WWW-Authenticate` | **有** `insufficient_scope` 挑战头，`scope="product.read"` | **无** |
| 触发层 | L2 授权（不查 repository） | L3 资源（已通过 L1/L2 后） |
| 资源不存在 vs 存在但不可见 | 与资源无关 | 统一同一响应，不区分 |
| 审计中的 `caller_client_id` | 可信（Token 已验证） | 可信（Token 已验证） |
| 允许调用方推断什么 | 可知道 Token 缺 scope（可重新申请含 scope 的 Token，但仍可能无资源权限） | 不得推断资源存在与否；可能是资源不存在、不可见或传输/配置其它授权拒绝 |

> 安全不变量：400/401/403(a) 的响应不得随资源是否存在而变化；L2 失败时 repository 不得被调用（需以测试/审计证明）。D-28 与 RFC 6750/RFC 7231 的差异：RFC 通常以 401 表示无效 Token、以 404/403 按策略区分资源不存在/无权限；本项目按 Q1=B 与 D-28 采用定制化 403 资源层策略，适用范围仅授权/资源层，认证失败不在 D-28 内；实现不得擅自“修正”为 404 或改变挑战头。

## 5. 信息泄露禁止清单

所有对外响应（含错误响应、headers、OpenAPI 文档如暴露）一律不得包含：

- 内部 SQL、SQLSTATE、表名、schema 名、连接串、数据库用户名/密码；
- 服务器/存储绝对路径、内部文件名、对象存储 key、bucket 名；
- Authorization 头、Access Token/JWT 任何片段、`client_secret`、签名私钥、JWKS 内部管理信息；
- 异常堆栈、异常消息原文、内部模块/行号；
- 完整 Evidence、原始文本、解析内容、内部审查备注、Candidate/Artifact 内部状态；
- 资源是否存在/是否存在的细微差异（状态码、消息、挑战头、时间差侧信道）；
- 调用方自报的 `client_id` 被当作可信身份回显或用于授权。

## 6. Owner 需要决定的事项（与错误/可见性相关）

| 决策点 | 推荐 | 备注 |
|---|---|---|
| 是否确认 v4 错误矩阵为正式基线 | 确认 | 当前实现与冻结 v4 一致（源码核对） |
| D-28 403(b) 是否继续适用于 `product.read` 资源层 | 继续 | 不在本包扩大或缩小 |
| JWKS/上游故障外部 HTTP 状态码与响应体 | 在另行决定前维持空体 500 fail-closed；正式决定建议在契约变更中明确（可继续 500 或新增 503；不推荐 401） | Q10d 明确仍 OPEN |
| 是否允许 429 限流响应 | 当前不实现；若 D-INT-11 启用需先契约变更（建议含 `Retry-After`） | 见 D-INT-11 |
| 500 是否仍为空体非契约响应 | 推荐维持；如要纳入正式契约须独立变更评审 | 当前实现 `VERIFIED` |